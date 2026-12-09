"""Como cada débito foi de fato quitado: guia, compensação, dedução ou nada. Base da composição do valor.

Uso:  python -I quitacao_debitos.py "<pasta do cliente>" --codigos 5856,6912 [--de AAAA-MM] [--ate AAAA-MM] [--saida <arquivo.json>]
      python -I quitacao_debitos.py "<pasta do cliente>" --grupo "PIS e COFINS"

Lê `debitos_quitacao.json` (papel da Central) da saída MAIS RECENTE entre: `2. Diagnóstico/_Análise das consultas/Central`,
`%LOCALAPPDATA%/CeCAC/clientes/<CNPJ> - <nome>/output` e `1. Documentos/Dados` (coleta antiga). A fonte e a data usadas
saem no relatório e no JSON (`fonte`). Para os códigos e o período pedidos, mostra por
período: declarado, deduzido na própria declaração, pago em guia, quanto dessa guia já consta de pedido ou restituição,
compensado (documento a documento) e em aberto. No fim imprime o esqueleto da `composicao` para a carteira.

Por que existe: oportunidade de pagamento indevido, em duplicidade ou sobre base indevida só vale pelo que foi PAGO.
Débito escriturado não é pagamento; compensação não homologada não quitou; compensação homologada não devolve o crédito;
guia já usada em pedido anterior não se pede de novo. A situação de cada compensação (em análise, homologada, não
homologada) NÃO está neste papel: vem da consulta de processamento ou do despacho, e por isso sai aqui como `null`.
A carteira recusa parcela sem situação, de propósito.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import sys

ARQUIVO = 'debitos_quitacao.json'


def cnpjs_do_cliente(raiz):
    """CNPJ do cliente: execução registrada da Central; na falta, prefixo dos SPED em 1. Documentos/ReceitaBX."""
    raiz = Path(raiz)
    exe = raiz / '2. Diagnóstico' / '_Análise das consultas' / 'Central' / 'execucao_analises.json'
    if exe.is_file():
        try:
            c = re.sub(r'\D', '', str(json.loads(exe.read_text(encoding='utf-8-sig')).get('cnpj') or ''))
            if len(c) == 14:
                return {c}
        except (OSError, ValueError) as erro:
            print(f'[AVISO] execucao_analises.json ilegível: {erro}', file=sys.stderr)
    rb = raiz / '1. Documentos' / 'ReceitaBX'
    return {m.group(1) for f in (rb.rglob('*.txt') if rb.is_dir() else []) if (m := re.match(r'(\d{14})-', f.name))}


def fontes_candidatas(raiz, clientes_central=None):
    raiz = Path(raiz)
    cand = [('acervo do diagnóstico (Central)', raiz / '2. Diagnóstico' / '_Análise das consultas' / 'Central' / ARQUIVO)]
    base = Path(clientes_central) if clientes_central else (Path(os.environ['LOCALAPPDATA']) / 'CeCAC' / 'clientes'
                                                             if os.environ.get('LOCALAPPDATA') else None)
    if base and base.is_dir():
        cnpjs = cnpjs_do_cliente(raiz)
        raizes = {c[:8] for c in cnpjs}
        for pasta in sorted(base.iterdir()):
            m = re.match(r'(\d{14})\s*-', pasta.name)
            # A Central grava pelo CNPJ da matriz; casa pelo radical para não perder a saída de outra filial.
            if m and (m.group(1) in cnpjs or m.group(1)[:8] in raizes):
                cand.append(('saída da Central neste PC', pasta / 'output' / ARQUIVO))
    cand.append(('coleta em 1. Documentos/Dados', raiz / '1. Documentos' / 'Dados' / ARQUIVO))
    return [(origem, p) for origem, p in cand if p.is_file()]


def carregar_com_fonte(raiz, clientes_central=None):
    """(linhas, fonte). Usa a saída mais recente (data de gravação) e registra as demais consideradas."""
    cand = fontes_candidatas(raiz, clientes_central)
    if not cand:
        raise FileNotFoundError(f'{ARQUIVO} não encontrado (acervo, Central deste PC ou 1. Documentos/Dados): '
                                'rode a Central (papel de débitos e quitações) antes')
    datados = sorted(((p.stat().st_mtime, origem, p) for origem, p in cand), reverse=True)
    mtime, origem, arq = datados[0]
    linhas = json.loads(arq.read_text(encoding='utf-8-sig'))['linhas']
    quando = lambda t: datetime.datetime.fromtimestamp(t).isoformat(timespec='seconds')
    fonte = {'origem': origem, 'arquivo': str(arq), 'gravado_em': quando(mtime),
             'consideradas': [{'origem': o, 'arquivo': str(p), 'gravado_em': quando(t)} for t, o, p in datados[1:]]}
    return linhas, fonte


def carregar(raiz):
    return carregar_com_fonte(raiz)[0]


def avaliar(linhas, codigos=None, grupo=None, de=None, ate=None):
    sel = [x for x in linhas if (not codigos or str(x.get('codigo')) in codigos) and (not grupo or x.get('grupo') == grupo)
           and (not de or x['pa'] >= de) and (not ate or x['pa'] <= ate)]
    por_pa, docs = [], {}
    tot = dict.fromkeys(('declarado', 'deducoes', 'pago', 'guia_ja_pedida', 'pago_livre', 'compensado', 'aberto'), 0.0)
    for x in sorted(sel, key=lambda x: (x['pa'], str(x.get('codigo')))):
        pago = x.get('pago') or 0.0
        usada = min(pago, max(x.get('pedido') or 0.0, x.get('restituido') or 0.0))    # guia já em pedido ou já restituída
        linha = {'pa': x['pa'], 'codigo': str(x.get('codigo')), 'declarado': x.get('declarado') or 0.0, 'deducoes': x.get('deducoes') or 0.0,
                 'pago': pago, 'guias': x.get('darfs') or '', 'guia_ja_pedida': usada, 'pago_livre': round(pago - usada, 2),
                 'compensado': x.get('compensado') or 0.0, 'compensacoes': dict(x.get('comp_por_doc') or {}),
                 'aberto': max(0.0, x.get('aberto') or 0.0), 'situacao_no_papel': x.get('situacao') or ''}
        por_pa.append(linha)
        for k in tot:
            tot[k] += linha[k]
        for doc, valor in linha['compensacoes'].items():
            docs[doc] = docs.get(doc, 0.0) + valor
    tot = {k: round(v, 2) for k, v in tot.items()}
    composicao = []
    if tot['pago_livre']:
        composicao.append({'parcela': 'pago em guia, sem uso em pedido anterior', 'valor': tot['pago_livre'], 'situacao': 'pago_darf', 'prova': 'externa'})
    if tot['guia_ja_pedida']:
        composicao.append({'parcela': 'guia que já consta de pedido ou restituição', 'valor': tot['guia_ja_pedida'], 'situacao': 'ja_pedido'})
    for doc, valor in sorted(docs.items()):
        composicao.append({'parcela': f'compensação {doc}', 'valor': round(valor, 2), 'situacao': None,
                           '_definir': 'compensado_em_analise | compensado_homologado | compensacao_nao_homologada, pela consulta de processamento'})
    if tot['aberto']:
        composicao.append({'parcela': 'débito em aberto', 'valor': tot['aberto'], 'situacao': 'nao_pago'})
    return {'debitos': len(por_pa), 'totais': tot, 'compensacoes': {k: round(v, 2) for k, v in sorted(docs.items())},
            'composicao_esqueleto': composicao, 'por_periodo': por_pa,
            'leitura': 'A dedução na própria declaração não é pagamento. O valor da oportunidade é só o que a composição mostrar que conta.'}


if __name__ == '__main__':
    for _f in (sys.stdout, sys.stderr):
        try:
            _f.reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            print('[AVISO] saída sem UTF-8', file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pasta')
    ap.add_argument('--codigos', help='códigos de receita separados por vírgula')
    ap.add_argument('--grupo')
    ap.add_argument('--de')
    ap.add_argument('--ate')
    ap.add_argument('--saida')
    a = ap.parse_args()
    if not a.codigos and not a.grupo:
        ap.error('informe --codigos ou --grupo')
    try:
        linhas, fonte = carregar_com_fonte(a.pasta)
        r = avaliar(linhas, set(a.codigos.split(',')) if a.codigos else None, a.grupo, a.de, a.ate)
        r['fonte'] = fonte
    except (OSError, ValueError, KeyError) as erro:
        print(f'[ERRO] {erro}', file=sys.stderr)
        sys.exit(1)
    t = r['totais']
    print(f"Fonte: {fonte['origem']} · gravada em {fonte['gravado_em']} · {fonte['arquivo']}")
    print(f"{r['debitos']} débito(s). Declarado {t['declarado']:,.2f} | deduzido na declaração {t['deducoes']:,.2f} | pago em guia {t['pago']:,.2f} "
          f"(já pedido {t['guia_ja_pedida']:,.2f}; livre {t['pago_livre']:,.2f}) | compensado {t['compensado']:,.2f} em {len(r['compensacoes'])} "
          f"documento(s) | em aberto {t['aberto']:,.2f}")
    print('\nEsqueleto da composição (defina a situação de cada compensação antes de usar):')
    print(json.dumps(r['composicao_esqueleto'], ensure_ascii=False, indent=1))
    print('\n' + r['leitura'])
    if a.saida:
        Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
        Path(a.saida).write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding='utf-8')
