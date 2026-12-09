"""Teto de recuperação (2.3.14; cotejo da CLIENTE_910 119, 28/11/2026).

Na CLIENTE_910, T10, T13 e O11_SALDO pediram os mesmos DARF de PIS/COFINS: R$ 3,55 mi pedidos contra R$ 2,74 mi pagos (R$ 812 mil
contados duas vezes), e a totalização não pegou porque as três se declararam "complementares".

O que este módulo garante, a partir do que cada memória declara em `recuperacao` e do consumo que ela calcula
(`memoria.consumo`: tributo × competência × estabelecimento × origem do pagamento):

1. **Teto de caixa** só para as naturezas que dependem de pagamento anterior (repetição de indébito e compensação de
   pagamento): Σ pedido por tributo e competência, somando todos os achados, ≤ Σ pago na fonte
   (`1. Documentos/Dados/debitos_quitacao.json`, depois `darfs.json`, ou o pagamento que a própria memória traz com
   fonte). Achados ligados por sobreposição que não soma (integral, parcial, alternativas, mesmo fato gerador, saldo que
   alimenta, já aproveitado) contam pelo maior. Sem pagamento comprovado não há indébito: reprova.
2. **Crédito escritural, ressarcimento, saldo negativo, redução de débito, economia futura e realização condicionada**
   não passam pelo teto de pagamento (não dependem de DARF). Para eles vale a unicidade do recurso: as mesmas linhas da
   mesma fonte, no mesmo tributo, em duas oportunidades sem sobreposição declarada reprovam.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import memoria as MEM

CENT = 0.01
CODIGOS = {
    'PIS': {'8109', '6912'},
    'COFINS': {'2172', '5856'},
    'IRPJ': {'2089', '0220', '2362', '5993', '2430', '3373'},
    'CSLL': {'2372', '6012', '2484', '6773', '2469'},
    'IPI': {'1097', '0676', '5123'},
    'CPRB': {'2985', '2991'},
}
# contam pelo maior (um contém o outro ou só um pode ser pedido); "parcial" e "ja_aproveitado" somam e abatem o ajuste
PELO_MAIOR = ('integral', 'alternativas', 'mesmo_fato_gerador', 'saldo_alimenta')
COM_AJUSTE = ('parcial', 'ja_aproveitado')


def _tributo_do_codigo(codigo, texto=''):
    c = str(codigo or '').strip()[:4]
    for t, cods in CODIGOS.items():
        if c in cods:
            return t
    up = str(texto or '').upper()
    for t in ('COFINS', 'PIS', 'IRPJ', 'CSLL', 'IPI', 'CPRB'):
        if t in up:
            return t
    return None


def _pa(v):
    s = str(v or '').strip()
    if len(s) >= 10 and s[2] == '/' and s[5] == '/':          # DD/MM/AAAA
        return f'{s[6:10]}-{s[3:5]}'
    if len(s) == 7 and s[2] == '/':                          # MM/AAAA
        return f'{s[3:7]}-{s[0:2]}'
    return s[:7]


def _f(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def pagamentos(raiz):
    """{(tributo, competência): {'pago': x, 'fonte': arquivo}} do acervo; vazio quando não há fonte de pagamento.
    O disponível é o pago menos o que já foi pedido em PER/DCOMP ou restituído sobre o mesmo DARF. A quitação
    (debitos_quitacao.json) vale por tributo e competência; o que ela não traz vem do darfs.json."""
    out = {}
    base = Path(raiz) / '1. Documentos' / 'Dados'
    dq = base / 'debitos_quitacao.json'
    if dq.is_file():
        try:
            linhas = json.loads(dq.read_text(encoding='utf-8')).get('linhas') or []
        except (OSError, ValueError):
            linhas = []
        for l in linhas:
            t = _tributo_do_codigo(l.get('codigo'), l.get('tributo'))
            if not t:
                continue
            x = out.setdefault((t, _pa(l.get('pa'))), {'pago': 0.0, 'pedido': 0.0,
                                                        'fonte': '1. Documentos/Dados/debitos_quitacao.json'})
            x['pago'] += max(0.0, _f(l.get('pago')) - _f(l.get('pedido')) - _f(l.get('restituido')))
            x['pedido'] += _f(l.get('pedido')) + _f(l.get('restituido'))
    dj = base / 'darfs.json'
    if dj.is_file():
        try:
            darfs = json.loads(dj.read_text(encoding='utf-8')).get('darfs') or []
        except (OSError, ValueError):
            darfs = []
        do_darf = {}
        for d in darfs:
            for c in d.get('composicao') or []:
                t = _tributo_do_codigo(c.get('codigo'), c.get('descricao'))
                if t:
                    k = (t, _pa(d.get('pa')))
                    do_darf[k] = do_darf.get(k, 0.0) + _f(c.get('principal'))
        for k, v in do_darf.items():
            if k not in out:
                out[k] = {'pago': v, 'fonte': '1. Documentos/Dados/darfs.json'}
    return out


def _ligados(achados):
    """Componentes de achados ligados por sobreposição que não soma."""
    import totalizacao as TZ
    pai = {}

    def raiz(x):
        pai.setdefault(x, x)
        while pai[x] != x:
            pai[x] = pai[pai[x]]
            x = pai[x]
        return x
    for a in achados:
        for r in TZ.relacoes(a):
            if r.get('tipo') in PELO_MAIOR and r.get('id'):
                pai[raiz(a['id'])] = raiz(r['id'])
    return raiz


def _ajustes(achados):
    """[(id, outro, valor_ajuste)] das sobreposições parciais declaradas (o valor comum de conhecimento da frente)."""
    import totalizacao as TZ
    out = []
    for a in achados:
        for r in TZ.relacoes(a):
            if r.get('tipo') in COM_AJUSTE and r.get('id'):
                out.append((a['id'], r['id'], _f(r.get('valor_ajuste'))))
    return out


def _vivo(a):
    return (a.get('status') != 'cancelado' and a.get('tipo') == 'Oportunidade' and a.get('valor') is not None
            and not (a.get('apresentacao') or {}).get('impedimento'))


def controles(achados, raiz):
    """Erros `TETO_*` e `SOBREPOSICAO_NAO_DECLARADA` (texto `CÓDIGO: <id>: ...`, o id é a chave do roteamento)."""
    erros = []
    vivos = [a for a in achados if _vivo(a) and isinstance(a.get('memoria'), dict)]
    raiz_de = _ligados(vivos)
    pag = None
    # 1. teto de caixa
    por_chave = defaultdict(list)          # (tributo, comp) -> [(id, valor, pago_declarado)]
    for a in vivos:
        rec = a['memoria'].get('recuperacao') or {}
        if rec.get('natureza') not in MEM.NATUREZAS_COM_PAGAMENTO:
            continue
        for c in a['memoria'].get('consumo') or []:
            por_chave[(c['tributo'], c['competencia'])].append((a['id'], float(c['valor']), c.get('pago_declarado')))
    if por_chave:
        pag = pagamentos(raiz)
    # parcial: o valor_ajuste declarado sai do total, rateado pelas competências que os dois pedem (peso = o menor dos dois)
    abate = defaultdict(float)
    for x, y, ajuste in _ajustes(vivos):
        comuns = {}
        for k, usos in por_chave.items():
            vx = sum(v for i, v, _ in usos if i == x)
            vy = sum(v for i, v, _ in usos if i == y)
            if vx > 0 and vy > 0:
                comuns[k] = min(vx, vy)
        peso = sum(comuns.values())
        for k, w in comuns.items():
            abate[k] += min(w, ajuste * w / peso) if peso else 0.0
    sem_pagamento = defaultdict(list)
    por_achado = {a['id']: a for a in vivos}
    for (trib, comp), usos in sorted(por_chave.items()):
        fonte = (pag or {}).get((trib, comp))
        # 2.3.16 (caso de referência, T19_PG_IRPJCSLL): o DARF 3373 de 03/2024 (R$ 1.054.989,47) já tinha R$ 54.239,67 pedidos no
        # PER 02238...1711, e o achado pediu exatamente esse valor de novo; o teto só abatia o pedido do pago do mês. Com
        # pedido ou restituição na mesma competência, o achado demonstra que pede outra parcela.
        if fonte and fonte.get('pedido', 0.0) > CENT:
            for i in sorted({i for i, _, _ in usos}):
                just = ((por_achado.get(i, {}).get('memoria') or {}).get('justificativas') or {})
                if len(str((just if isinstance(just, dict) else {}).get('ja_pedido') or '').strip()) < 40:
                    erros.append(f'TETO_JA_PEDIDO: {i}: {trib} {comp}: o pagamento desta competência já tem '
                                 f'{fonte["pedido"]:,.2f} pedidos em PER/DCOMP ou restituídos ({fonte["fonte"]}). Demonstre em '
                                 'memoria.justificativas.ja_pedido que este pedido é outra parcela (DARF, PER/DCOMP e valores), '
                                 'ou tire-o do achado')
        declarados = [p for _, _, p in usos if p is not None]
        limite = fonte['pago'] if fonte and fonte['pago'] > 0 else (max(declarados) if declarados else None)
        origem = fonte['fonte'] if fonte and fonte['pago'] > 0 else ('pagamento declarado na memória' if declarados else None)
        if limite is None:
            for i, v, _ in usos:
                sem_pagamento[i].append(f'{trib} {comp} ({v:,.2f})')
            continue
        grupos = defaultdict(float)
        por_id = defaultdict(float)
        for i, v, _ in usos:
            por_id[i] += v
        for i, v in por_id.items():
            g = raiz_de(i)
            grupos[g] = max(grupos[g], v)
        total = sum(grupos.values()) - abate.get((trib, comp), 0.0)
        if total - limite > CENT:
            ids = sorted(por_id, key=lambda i: -por_id[i])
            partes = ', '.join(f'{i} {por_id[i]:,.2f}' for i in ids)
            erros.append(f'TETO_RECUPERACAO_EXCEDIDO: {ids[0]}: {trib} {comp}: os achados pedem {total:,.2f} ({partes}) '
                         f'e o pago comprovado é {limite:,.2f} ({origem}); excesso {total - limite:,.2f}. O mesmo DARF '
                         'não pode ser pedido duas vezes: declare a sobreposição (parcial com valor_ajuste, alternativas '
                         'ou integral) entre eles, ou limite o pedido de cada um ao que sobra do pagamento')
    for i, itens in sem_pagamento.items():
        erros.append(f'TETO_SEM_PAGAMENTO: {i}: repetição de indébito ou compensação sem pagamento comprovado em '
                     f'{"; ".join(itens[:6])}{" ..." if len(itens) > 6 else ""}: sem DARF no acervo '
                     '(debitos_quitacao.json, darfs.json) nem recuperacao.pago_coluna com o valor pago da linha, não há '
                     'indébito demonstrado')
    # 2. unicidade do recurso (mesmas linhas, mesmo tributo, duas oportunidades sem sobreposição)
    uso = defaultdict(list)
    for a in vivos:
        tribs = {c['tributo'] for c in a['memoria'].get('consumo') or []}
        arq = (a.get('fonte') or {}).get('arquivo')
        if not arq or not tribs:
            continue
        for n in a.get('linhas_origem') or []:
            for t in tribs:
                uso[(arq, n, t)].append(a['id'])
    # aqui vale qualquer relação declarada (inclusive "complementares": partes distintas do mesmo documento, como a base
    # sem ICMS e a parcela do ICMS); no teto de caixa, "complementares" não basta
    import totalizacao as TZ
    declarados = {frozenset((a['id'], r.get('id'))) for a in vivos for r in TZ.relacoes(a) if r.get('id')}
    pares = defaultdict(int)
    for k, ids in uso.items():
        ids = sorted(set(ids))
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                if raiz_de(ids[x]) != raiz_de(ids[y]) and frozenset((ids[x], ids[y])) not in declarados:
                    pares[(ids[x], ids[y], k[2])] += 1
    for (x, y, t), n in sorted(pares.items()):
        erros.append(f'SOBREPOSICAO_NAO_DECLARADA: {x}: {n} linha(s) da mesma fonte também estão em {y} no mesmo tributo '
                     f'({t}): o mesmo crédito não entra em duas oportunidades; declare a sobreposição ou separe as linhas')
    return erros
