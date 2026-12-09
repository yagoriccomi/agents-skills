"""Retenções de PIS/COFINS sofridas × deduzidas × saldo, pela EFD-Contribuições (família RET_CONTRIB).

Uso:  python -I retencoes_efd.py "<pasta do cliente>" [--saida <arquivo.json>] [--top 15]

Só lê. Usa a última transmissão de cada competência (retificadora vence a original). Sem `--saida`, só imprime.
Por mês e por tributo:
  retido nas notas      A100 de saída válida, campos VL_PIS_RET e VL_COFINS_RET
  retido informado      F600, VL_RET_PIS e VL_RET_COFINS
  deduzido              M200/M600, VL_RET_NC + VL_RET_CUM
  devido e a recolher   M200/M600, contribuição antes das retenções e valor a recolher
  controle do saldo     1300/1700 (retenção apurada, deduzida, pedida em restituição/compensação e saldo)

O resultado é INDÍCIO QUANTIFICADO, não o valor da oportunidade. Antes de registrar o achado, cruze com a
contabilidade (a mesma retenção está no razão? o cliente pagou o valor líquido?), com as fontes pagadoras (DIRF,
Reinf, informes, despachos decisórios) e com os PER/DCOMP (o que já foi pedido), e classifique as fontes pela base
legal da retenção. Ver `references/investigacao.md`.
"""
from __future__ import annotations
import argparse
import collections
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from iss_base import COD_SIT_NAO_VALIDOS, efd_validas, impressao_digital, num

TRIBUTOS = ('pis', 'cofins')
CAMPOS = ('retido_notas', 'retido_f600', 'deduzido', 'devido', 'a_recolher')


def _zero():
    return {t: dict.fromkeys(CAMPOS, 0.0) for t in TRIBUTOS}


def ler_efd(caminho):
    """Devolve (mês, controle, fontes): valores do mês por tributo, linhas de 1300/1700 e retenção por participante."""
    mes, controle, nomes, cnpjs = _zero(), {t: [] for t in TRIBUTOS}, {}, {}
    por_part = collections.defaultdict(lambda: [0.0, 0])
    with open(caminho, encoding='latin-1') as f:
        for linha in f:
            p = linha.rstrip('\n').split('|')
            if len(p) < 3:
                continue
            reg = p[1]
            if reg == '0150' and len(p) > 5:
                nomes[p[2]], cnpjs[p[2]] = p[3], p[5]
            elif reg == 'A100' and len(p) > 20 and p[2] == '1' and p[5] not in COD_SIT_NAO_VALIDOS:
                rp, rc = num(p[19]), num(p[20])
                mes['pis']['retido_notas'] += rp
                mes['cofins']['retido_notas'] += rc
                if rp or rc:
                    por_part[p[4]][0] += rp + rc
                    por_part[p[4]][1] += 1
            elif reg == 'F600' and len(p) > 10:
                mes['pis']['retido_f600'] += num(p[9])
                mes['cofins']['retido_f600'] += num(p[10])
            elif reg in ('M200', 'M600') and len(p) > 13:
                t = 'pis' if reg == 'M200' else 'cofins'
                mes[t]['deduzido'] += num(p[6]) + num(p[10])
                mes[t]['devido'] += num(p[5]) + num(p[9])
                mes[t]['a_recolher'] += num(p[13])
            elif reg in ('1300', '1700') and len(p) > 8:
                controle['pis' if reg == '1300' else 'cofins'].append(
                    {'periodo_retencao': p[3], 'apurado': num(p[4]), 'deduzido': num(p[5]), 'restituicao': num(p[6]),
                     'compensacao': num(p[7]), 'saldo': num(p[8])})
    fontes = {cod: {'nome': nomes.get(cod, cod), 'cnpj': cnpjs.get(cod, ''), 'retido': v[0], 'notas': v[1]} for cod, v in por_part.items()}
    return mes, controle, fontes


def avaliar(raiz, top=15):
    arquivos = efd_validas(raiz)
    if not arquivos:
        return {'efd': {'competencias': 0}, 'sinais': ['Nenhuma EFD-Contribuições encontrada: a família RET_CONTRIB não pôde ser medida por aqui.'],
                'meses': [], 'totais': {}, 'fontes': [], 'controle_da_empresa': {}}
    meses, fontes, ultimo_controle = [], {}, None
    for comp, caminho in arquivos.items():
        m, controle, f = ler_efd(caminho)
        meses.append({'comp': f'{comp[:4]}-{comp[4:]}', **m,
                      'saldo_controle': round(sum(l['saldo'] for t in TRIBUTOS for l in controle[t]), 2)})
        if any(controle.values()):
            ultimo_controle = (comp, controle)
        for dados in f.values():
            chave = dados['cnpj'][:8] or dados['nome']
            alvo = fontes.setdefault(chave, {'cnpj_raiz': dados['cnpj'][:8], 'nome': dados['nome'], 'retido': 0.0, 'notas': 0})
            alvo['retido'] += dados['retido']
            alvo['notas'] += dados['notas']

    totais, sinais = {}, []
    for t in TRIBUTOS:
        soma = {c: round(sum(m[t][c] for m in meses), 2) for c in CAMPOS}
        base = 'retido_notas' if soma['retido_notas'] >= soma['retido_f600'] else 'retido_f600'
        real = sim = absorvivel = excesso = sem_debito = 0.0
        for m in meses:
            v = m[t]
            delta = v[base] - v['deduzido']
            real += delta                    # saldo como a escrituração o mostra
            if real < -0.005:                # deduziu mais do que a escrituração mostra como retido até aqui
                excesso += -real
                real = 0.0
            if v[base] > 0 and v['devido'] <= 0.005:
                sem_debito += v[base]
            sim = max(0.0, sim + delta)      # simulação aritmética: o saldo absorveria o que ficou a recolher
            uso = min(sim, v['a_recolher'])
            absorvivel += uso
            sim -= uso
        soma.update(base=base, nao_deduzido=round(real, 2), retido_em_mes_sem_debito=round(sem_debito, 2),
                    absorvivel_no_a_recolher=round(absorvivel, 2), sobra_apos_simulacao=round(sim, 2),
                    deduzido_acima_do_retido=round(excesso, 2))
        totais[t] = soma
    totais['ambos'] = {c: round(totais['pis'][c] + totais['cofins'][c], 2) for c in totais['pis'] if c != 'base'}

    controle_emp = {}
    if ultimo_controle:
        comp, controle = ultimo_controle
        controle_emp = {'competencia': f'{comp[:4]}-{comp[4:]}',
                        **{t: {c: round(sum(l[c] for l in controle[t]), 2) for c in ('apurado', 'deduzido', 'restituicao', 'compensacao', 'saldo')}
                           for t in TRIBUTOS}}

    amb = totais['ambos']
    if amb['retido_notas'] == 0 and amb['retido_f600'] == 0:
        sinais.append('Sem retenção de PIS/COFINS na EFD-Contribuições (A100 e F600 zerados). Confirme na contabilidade e na DIRF antes de '
                      'dar a família como sem achado: a retenção pode existir e não estar escriturada.')
    else:
        maior, menor = max(amb['retido_notas'], amb['retido_f600']), min(amb['retido_notas'], amb['retido_f600'])
        if maior and (maior - menor) / maior > 0.05:
            sinais.append(f'A100 ({amb["retido_notas"]:,.2f}) e F600 ({amb["retido_f600"]:,.2f}) divergem em mais de 5%: descubra a causa '
                          '(emissão × recebimento, retenção não informada) cruzando por fonte pagadora e pelo razão.')
        if amb['nao_deduzido'] > 0:
            sinais.append(f'Retenção não deduzida na apuração: {amb["nao_deduzido"]:,.2f} '
                          f'({amb["retido_em_mes_sem_debito"]:,.2f} em meses sem contribuição devida).')
            sinais.append(f'Simulação aritmética: o saldo cobriria {amb["absorvivel_no_a_recolher"]:,.2f} do que ficou a recolher nos meses '
                          f'seguintes e ainda sobrariam {amb["sobra_apos_simulacao"]:,.2f}. Como cada mês foi quitado (DARF ou compensação e em '
                          'que situação) define o que volta: conferir antes de valorar.')
        if amb['deduzido_acima_do_retido'] > 0:
            sinais.append(f'Deduções acima do retido escriturado até o mês: {amb["deduzido_acima_do_retido"]:,.2f}. Há retenção de período '
                          'anterior à janela, ou retenção deduzida sem lastro na escrituração.')
        if controle_emp:
            saldo_emp = controle_emp['pis']['saldo'] + controle_emp['cofins']['saldo']
            pedidos = sum(controle_emp[t][c] for t in TRIBUTOS for c in ('restituicao', 'compensacao'))
            sinais.append(f'Controle da própria empresa (1300/1700 de {controle_emp["competencia"]}): saldo {saldo_emp:,.2f}; '
                          f'já pedido em restituição ou compensação {pedidos:,.2f}.')
        else:
            sinais.append('A empresa não preenche o controle de retenções (1300/1700): o saldo não está sendo transportado na escrituração.')
        # Saldo que existia no controle e sumiu sem dedução nem pedido: quebra de transporte (o crédito continua existindo).
        pico = max(meses, key=lambda m: m['saldo_controle'])
        if pico['saldo_controle'] > 0 and meses[-1]['saldo_controle'] < 0.5 * pico['saldo_controle']:
            sinais.append(f"O controle da própria empresa chegou a {pico['saldo_controle']:,.2f} de saldo em {pico['comp']} e está em "
                          f"{meses[-1]['saldo_controle']:,.2f} no último mês: confira, mês a mês, se o saldo foi usado ou só deixou de ser transportado.")

    lista = sorted(fontes.values(), key=lambda x: -x['retido'])
    for x in lista:
        x['retido'] = round(x['retido'], 2)
    for m in meses:
        for t in TRIBUTOS:
            m[t] = {c: round(v, 2) for c, v in m[t].items()}
    pico_controle = max(meses, key=lambda m: m['saldo_controle'])
    return {'gerado_em': datetime.now().isoformat(timespec='seconds'),
            'efd': {'competencias': len(arquivos), 'de': min(arquivos), 'ate': max(arquivos), 'impressao_digital': impressao_digital(arquivos)},
            'totais': totais, 'controle_da_empresa': controle_emp,
            'maior_saldo_no_controle': {'competencia': pico_controle['comp'], 'saldo': pico_controle['saldo_controle']}, 'sinais': sinais, 'fontes_pagadoras': len(lista), 'fontes': lista[:top],
            'meses': meses,
            'leitura': 'Indício quantificado. O valor da oportunidade depende do cruzamento com a contabilidade, as fontes pagadoras e os PER/DCOMP.'}


def imprimir(r):
    if not r['efd'].get('competencias'):
        print(r['sinais'][0])
        return
    print(f"EFD-Contribuições: {r['efd']['competencias']} competências, de {r['efd']['de']} a {r['efd']['ate']}")
    print(f"{'ano':6}{'retido notas':>16}{'retido F600':>16}{'deduzido':>16}{'devido':>16}{'a recolher':>16}")
    anos = collections.defaultdict(lambda: dict.fromkeys(CAMPOS, 0.0))
    for m in r['meses']:
        for t in TRIBUTOS:
            for c in CAMPOS:
                anos[m['comp'][:4]][c] += m[t][c]
    for ano, v in sorted(anos.items()):
        print(f"{ano:6}" + ''.join(f"{v[c]:>16,.2f}" for c in CAMPOS))
    a = r['totais']['ambos']
    print(f"{'total':6}" + ''.join(f"{a[c]:>16,.2f}" for c in CAMPOS))
    print()
    for s in r['sinais']:
        print('- ' + s)
    if r['fontes']:
        print(f"\nMaiores fontes pagadoras ({len(r['fontes'])} de {r['fontes_pagadoras']}):")
        for x in r['fontes']:
            print(f"  {x['cnpj_raiz'] or '--------':8}  {x['retido']:>16,.2f}  {x['notas']:>6} nota(s)  {x['nome'][:60]}")
    print('\n' + r['leitura'])


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pasta')
    ap.add_argument('--saida', help='grava o resultado completo (por mês e por fonte) neste arquivo JSON')
    ap.add_argument('--top', type=int, default=15)
    args = ap.parse_args()
    resultado = avaliar(args.pasta, args.top)
    imprimir(resultado)
    if args.saida:
        destino = Path(args.saida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'\nGravado: {destino}')
