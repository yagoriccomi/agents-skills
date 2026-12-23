"""Carteira do painel final [PF] gerada pela própria skill ao terminar um diagnóstico (contrato em carteira_painel.py e
references/carteira-painel.md).

Uso:  python -I carteira_automatica.py "<pacote da versão>"          (grava <cliente>/2. Diagnóstico/carteira.json)
      python -I carteira_automatica.py "<pacote>" --destino "<arquivo>"

Um cartão por achado não cancelado; uma parcela por competência (as parcelas fecham no valor do achado ao centavo, com a
diferença de arredondamento na maior); achado sem valor vira uma parcela "a apurar" com o dado que destrava. A cadeia de
cada parcela (origem -> quitação -> providência -> efeito -> evidência) vem do próprio registro: apresentação do achado,
carteira econômica (via, como realizar, classificação) e triagem de monetização (monetizacao.py). Frente sem perspectiva
de uso vai em monitoramento com a condição de retomada. Nada aqui recalcula tributo nem promove estimada a confirmada.

A carteira só é gravada como `carteira.json` quando não existe outra feita à mão: se a pasta já tem uma carteira sem a
marca `gerada_automaticamente`, grava `carteira_automatica.json` ao lado e avisa, para não apagar uma revisão manual.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import carteira_painel as C   # noqa: E402
import monetizacao             # noqa: E402

CENT = Decimal('0.01')
PASTA_DIAG = '2. Diagnóstico'
SAIDA_PADRAO = PASTA_DIAG + '/Entregas revisadas'
PRIMEIRA_TELA = [
    {'chave': 'confirmado', 'rotulo': 'Confirmado', 'medida': 'confirmado', 'nota': 'só valor aprovado tecnicamente'},
    {'chave': 'comprovada', 'rotulo': 'Com monetização comprovada', 'medida': 'demonstrado',
     'nota': 'via e capacidade provadas para este cliente'},
    {'chave': 'estimado', 'rotulo': 'Estimado', 'medida': 'estimado', 'nota': 'fora do total confirmado; não se soma a ele'},
    {'chave': 'monitoramento', 'rotulo': 'Em monitoramento', 'medida': 'monitoramento', 'nota': 'sem uso demonstrado hoje: prazo não demonstrado'},
    {'chave': 'a_apurar', 'rotulo': 'A apurar', 'medida': 'a_apurar', 'nota': 'sem valor até a conferência indicada no cartão'},
]


def _d(v):
    return Decimal(str(v)).quantize(CENT, rounding=ROUND_HALF_UP)


def _rel(arquivo, raiz):
    try:
        return Path(arquivo).resolve().relative_to(Path(raiz).resolve()).as_posix()
    except (ValueError, OSError):
        return str(arquivo)


def _mes(c):
    return f'{c[5:]}/{c[:4]}' if re.fullmatch(r'\d{4}-\d{2}', str(c or '')) else str(c or '')


def valores_por_competencia(pacote, reg, a):
    """{AAAA-MM: valor} das linhas da base do achado, fechando no valor do achado; None se a base não permitir."""
    import pandas as pd
    calc = a.get('calculo') or {}
    try:
        df = pd.read_excel(Path(pacote) / a['base'], sheet_name='Base')
        col = reg['consultas'][a['consulta']]['coluna_periodo']
        comp = pd.to_datetime(df[col], errors='coerce').dt.strftime('%Y-%m')
        num = lambda c: pd.to_numeric(df[c], errors='coerce').fillna(0)
        if 'valor_coluna' in calc:
            v = num(calc['valor_coluna'])
        elif 'base_coluna' in calc:
            v = num(calc['base_coluna']) * (calc['aliquota_pis'] + calc['aliquota_cofins'])
        elif 'pis_coluna' in calc and 'cofins_coluna' in calc:
            v = num(calc['pis_coluna']) + num(calc['cofins_coluna'])
        else:
            return None
    except Exception as erro:                  # noqa: BLE001 — sem base legível: uma parcela só, com as competências do registro
        print(f'[AVISO] {a["id"]}: base sem repartição por competência ({erro}); uma parcela só', file=sys.stderr)
        return None
    if comp.isna().any():
        return None
    brutos = {}
    for c, x in zip(comp, v):
        brutos[c] = brutos.get(c, Decimal(0)) + Decimal(str(x))
    if not brutos or set(brutos) - set(a.get('competencias') or brutos):
        return None
    vals = {c: x.quantize(CENT, rounding=ROUND_HALF_UP) for c, x in brutos.items()}
    dif = _d(a['valor']) - sum(vals.values())
    if abs(dif) > Decimal('0.01') * max(len(vals), 1) + CENT:
        return None                            # a base não reproduz o valor do registro: não reparte
    if dif:
        maior = max(vals, key=lambda c: vals[c])
        vals[maior] += dif
    return {c: float(x) for c, x in sorted(vals.items())}


def titulo_de(a, e=None):
    """Título do cartão: o da apresentação, o da carteira econômica ou, em recorte antigo sem apresentação, a consulta e
    o começo da descrição do cálculo (nunca só o ID)."""
    ap = a.get('apresentacao') or {}
    t = ap.get('titulo') or (e or {}).get('titulo')
    if t and t != a['id']:
        return t
    # nome da consulta pelo arquivo de origem ("NNN - CLIENTE - Descrição.xlsx"), sem o nome do cliente; a descrição do
    # cálculo não serve de título (traz expressões como "a recuperar", que a conferência do e-mail barra em estimativa)
    partes = Path(str((a.get('fonte') or {}).get('arquivo') or '')).stem.split(' - ')
    nome = ' - '.join(partes[2:]) if len(partes) > 2 else ''
    return f"{nome[:90]} (consulta {a.get('consulta', '')})" if nome else f"Frente da consulta {a.get('consulta', '')}"


def classe_de(a):
    ap = a.get('apresentacao') or {}
    if a['status'] == 'aprovado':
        return 'confirmada'
    if a.get('valor') is None or ap.get('classe') == 'a_apurar':
        return 'a_apurar'
    return 'estimada'


def montar(pacote):
    pacote = Path(pacote).resolve()
    reg = C.ler_json(pacote / 'achados.json')
    raiz = Path(reg['raiz_cliente'])
    econ = {x['id']: x for x in ((C.ler_json(pacote / 'carteira.json', {}) or {}).get('itens') or [])}
    ids = {a['id'] for a in reg['achados'] if a['status'] != 'cancelado'}
    docs_vistos, itens = set(), []
    for a in reg['achados']:
        if a['status'] == 'cancelado':
            continue
        ap = a.get('apresentacao') or {}
        e = econ.get(a['id']) or {}
        persp = e.get('perspectiva') or {}
        titulo = titulo_de(a, e)
        classe = classe_de(a)
        risco = a['tipo'] == 'Risco'
        monitor = (not risco and persp.get('esforco') == 'registrar_e_seguir')
        frase = monetizacao.frase(persp) if persp else ''
        via = ' · '.join(x for x in (persp.get('rotulo_monetizacao'), persp.get('prazo_texto')) if x)
        como = e.get('como') or ap.get('efeito') or ''
        falta = ap.get('pendencia') or e.get('pendencia_documental') or ''
        providencia = ('retificação ou recolhimento conforme o caso' if risco else
                       'nenhuma enquanto não houver via' if monitor else (como or 'retificação e pedido conforme a via'))
        efeito = 'sem_efeito' if risco else 'monitoramento' if monitor else 'uso_futuro'
        obs = ('Risco: exposição a retificar ou recolher, não benefício.' if risco else
               monetizacao.PRAZO_NAO_DEMONSTRADO if monitor else frase)
        base_rel = _rel(pacote / a['base'], raiz) if a.get('base') else ''
        evid = [x for x in ([{'rotulo': f'Base do achado {a["id"]}', 'arquivo': base_rel, 'aba': 'Base'}] if base_rel else [])
                + [{'rotulo': 'Consulta de origem', 'arquivo': _rel((a.get('fonte') or {}).get('arquivo', ''), raiz)}]
                if x['arquivo']]
        comum = {'quitacao': 'nao_quitado' if risco else {'guia_paga':'pagamento','debito_compensado':'compensacao','debito_apurado':'aberto'}.get(persp.get('origem_do_efeito'), 'saldo'), 'providencia': providencia, 'efeito': efeito,
                 'via': via, 'demonstrado': (persp.get('monetizacao') == 'demonstrada') and not monitor}
        if risco or monitor:
            comum['observacao'] = obs
        parcelas = []
        if classe == 'a_apurar':
            parcelas.append(dict(comum, id=f'{a["id"]}-apurar', competencia='', linhas_competencias=list(a.get('competencias') or []),
                                 valor=None, classe='a_apurar', origem=titulo,
                                 destrava=ap.get('destrava') or falta or 'documento indicado no cartão'))
        else:
            por_mes = valores_por_competencia(pacote, reg, a)
            if por_mes:
                for comp, v in por_mes.items():
                    parcelas.append(dict(comum, id=f'{a["id"]}-{comp}', competencia=comp, valor=v, classe=classe,
                                         origem=f'{titulo} — {_mes(comp)}'))
            else:
                parcelas.append(dict(comum, id=f'{a["id"]}-1', competencia='', linhas_competencias=list(a.get('competencias') or []),
                                     valor=a['valor'], classe=classe, origem=titulo))
        if ap.get('parcelas_por_linha'):
            import pandas as pd
            dfp = pd.read_excel(pacote / a['base'], sheet_name='Base').where(lambda x: x.notna(), None)
            parcelas = []
            for _, row in dfp.iterrows():
                ln = int(row[ap['parcelas_por_linha'].get('linha', '_linha_origem')])
                val = None if classe == 'a_apurar' else float(row[ap['parcelas_por_linha']['valor']])
                parcelas.append(dict(comum, id=f'{a["id"]}-L{ln}', competencia=str(row[ap['parcelas_por_linha']['periodo']]),
                                     linhas_origem=[ln], valor=val, classe=classe, origem=str(row.get('Identificacao') or titulo),
                                     quitacao={'pago':'pagamento','pago_darf':'pagamento','compensado':'compensacao','parcelado':'parcelamento'}.get(str(row.get('Quitacao') or ''), comum['quitacao']),
                                     destrava=ap.get('destrava') or falta, observacao=str(row.get('Memoria') or '')))
        pend = []
        for doc in ap.get('documentos') or []:
            chave = (str(doc.get('documento') or '').strip().upper(), '', '')
            if not doc.get('documento'):
                continue
            docs_vistos.add(chave)
            pend.append({'documento': doc['documento'], 'conferir': doc.get('conferir', ''), 'detentor': 'cliente',
                         'procurado_em': doc.get('procurado_em') or 'acervo do cliente lido no diagnóstico (consultas, SPED e e-CAC)',
                         'destrava_valor': doc.get('destrava_valor', a.get('valor')), 'parcelas': [p['id'] for p in parcelas if not doc.get('linhas_origem') or set(p.get('linhas_origem') or []) & set(doc['linhas_origem'])],
                         **{k:doc[k] for k in ('chave','numero','serie','emitente','competencia','item','valor') if k in doc}})
        # O mesmo documento pode provar várias parcelas. Preserve todos os vínculos.
        unicos = {}
        for d in pend:
            k = C._chave_pendencia(d)
            if k not in unicos:
                unicos[k] = d
                continue
            prev = unicos[k]
            prev['parcelas'] = list(dict.fromkeys(prev['parcelas'] + d['parcelas']))
            prev['conferir'] = '; '.join(dict.fromkeys([prev['conferir'], d['conferir']]))
            valores = [p.get('valor') for p in parcelas if p['id'] in prev['parcelas']]
            prev['destrava_valor'] = round(sum(valores), 2) if valores and all(v is not None for v in valores) else None
        pend = list(unicos.values())
        item = {'id': a['id'], 'tipo': a['tipo'], 'titulo': titulo, 'tributo': ap.get('tributo') or persp.get('tributo') or '',
                'natureza': e.get('natureza', ''), 'fundamento': ap.get('fundamento') or e.get('fundamento', ''), 'grau': ap.get('grau') if ap.get('grau') in C.GRAUS else 'Médio', 'achados': [a['id']],
                'o_que_aconteceu': ' '.join(x for x in (ap.get('premissa') or (a.get('calculo') or {}).get('descricao') or titulo,
                                                        f"Período: {ap['periodo']}." if ap.get('periodo') else '') if x),
                'caminho': (' '.join(x for x in (como, frase) if x) or 'Via a definir na validação técnica.') if not risco
                           else (ap.get('efeito') or 'Retificação e recolhimento conforme o caso.'),
                'falta': falta, 'decisao_diego': '', 'classificacao': e.get('classificacao', ''),
                'sobreposicao': [s for s in (ap.get('sobreposicao') or []) if s in ids and s != a['id']],
                'evidencias': evid, 'parcelas': parcelas, 'pendencias': pend}
        for campo in ('memoria_calculo', 'ja_aproveitado_referencia', 'aproveitamento_nota', 'sobreposicao_externa', 'prova_grupo'):
            if campo in ap: item[campo] = ap[campo]
        if a.get('valor') is not None and classe != 'a_apurar':
            item['potencial'] = a['valor']
        if monitor:
            item['monitoramento'] = {'condicao_retomada': persp.get('retomar_se') or 'surgir via de uso documentada para este crédito'}
        itens.append(item)
    cob = reg.get('validacao_cobertura') or {}
    cart = {'versao': 1,
            'cliente': {'nome': reg.get('cliente', ''), 'cnpj': '', 'modelo': ''},
            'data_analise': reg['data_analise'], 'versao_diagnostico': pacote.name,
            'gerada_automaticamente': {'pacote': _rel(pacote, raiz), 'em': datetime.datetime.now().replace(microsecond=0).isoformat(),
                                       'versao_skill': (reg.get('versao_skill') or {}).get('conjunto_sha256', '')},
            'pipeline': {'especificacao': _rel(reg['especificacao'], raiz), 'layout': '', 'saida': SAIDA_PADRAO, 'pos_montagem': []},
            'primeira_tela': PRIMEIRA_TELA, 'capacidade': [], 'itens': itens}
    if cob.get('cobertura') not in (None, 'cobertura_completa'):
        cart['preliminar'] = {'motivo': 'Cobertura incompleta: diagnóstico PRELIMINAR enquanto houver pendência de cobertura.',
                              'pendencias': [p.get('mensagem', str(p)) for p in cob.get('pendencias') or []]}
    cart.update((reg.get('parametros_analise') or {}).get('painel') or {})
    # A Central calcula o destino dos DARFs sem alterar decisões ou valores dos achados.
    central = C.ler_json(raiz / PASTA_DIAG / '_Análise das consultas/Central/monetizacao_tributos.json', {}) or {}
    dig = lambda value: ''.join(c for c in str(value or '') if c.isdigit())
    if dig(central.get('cnpj')) and dig(central.get('cnpj')) == dig(cart['cliente'].get('cnpj')):
        for cfg in cart.get('estrategia_tributos', []):
            tax = next((t for t in central.get('tributos', []) if t.get('tributo') == cfg['tributo']), {})
            ledger = tax.get('destinacao_darfs') or {}
            if ledger.get('tabelas'):
                anteriores = [t for t in cfg.get('tabelas', []) if not str(t.get('id', '')).startswith('destinacao_')]
                # Uma conciliação local só substitui o quadro automático quando
                # sua tabela de prova também está presente na especificação.
                substituidas = cfg.get('tabelas_central_substituidas') or {}
                ids_locais = {t.get('id') for t in anteriores}
                importadas = [t for t in ledger['tabelas']
                              if not (substituidas.get(t.get('id')) and substituidas[t['id']] in ids_locais)]
                cfg['tabelas'] = importadas + anteriores
    import layout_auto                                     # noqa: E402 (depende do montador do Pool, só quando há modelo)
    modelo, arquivo = layout_auto.detectar_modelo(raiz)
    cart['cliente']['modelo'] = modelo
    if arquivo:
        cart['pipeline']['modelo_arquivo'] = _rel(arquivo, raiz)
    manual = layout_auto.layout_do_cliente(raiz)
    if manual:
        cart['pipeline']['layout'] = _rel(manual, raiz)
    erros, _ = C.validar(cart)
    if erros:
        raise ValueError('Carteira automática inválida: ' + ' | '.join(erros[:5]))
    return cart


def gravar(pacote, destino=None):
    """Grava a carteira. Devolve (arquivo, aviso)."""
    cart = montar(pacote)
    raiz = Path(C.ler_json(Path(pacote) / 'achados.json')['raiz_cliente'])
    alvo = Path(destino) if destino else raiz / PASTA_DIAG / 'carteira.json'
    aviso = ''
    if not destino and alvo.is_file():
        atual = C.ler_json(alvo, {}) or {}
        if not atual.get('gerada_automaticamente'):
            alvo = alvo.with_name('carteira_automatica.json')
            aviso = ('Já existe uma carteira feita à mão em ' + str(alvo.with_name('carteira.json')) +
                     '; a automática foi gravada ao lado (carteira_automatica.json) e o painel continua abrindo a manual.')
    C.gravar_atomico(alvo, cart)
    return alvo, aviso


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pacote')
    ap.add_argument('--destino')
    x = ap.parse_args()
    arq, aviso = gravar(x.pacote, x.destino)
    print(arq)
    if aviso:
        print('[AVISO] ' + aviso, file=sys.stderr)
