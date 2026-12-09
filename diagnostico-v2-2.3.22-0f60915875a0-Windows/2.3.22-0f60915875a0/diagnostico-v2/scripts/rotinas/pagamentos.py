# -*- coding: utf-8 -*-
"""IT05/IT09/IT26/IT28 · Débito declarado × pagamento comprovado × compensação.

Fontes (a primeira que existir): `2. Diagnóstico/_Análise das consultas/Central/<nome>.json`, depois
`1. Documentos/Dados/<nome>.json` — `debitos_quitacao.json` (linhas por PA e código: declarado, pago, compensado,
parcelado, pedido, aberto), `perdcomp_saldo_credito.json` (créditos e consumo); e a EFD-Contribuições (M200/M600).
1. PA trocado: DARF acima do débito em um PA casado com débito sem quitação de PA vizinho (até 3 meses), mesmo código
   e mesmo valor (±0,5%).
2. DARF acima do débito e débito sem quitação restantes.
3. PER/DCOMP que pede ou consome mais que o crédito de origem.
4. EFD-Contribuições: contribuição a recolher (M200/M600) × débito declarado (DCTF/DCTFWeb) por PA; competências
   sem recolhimento (débito absorvido por crédito) separadas das com guia.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import _comum as c

ROTINA = 'pagamentos'
PONTOS = ['DARF_EXCESSO', 'DARF_DUPLICADO', 'APUR_PAGO_PIS_COF', 'RFB_PAG_VINC', 'DCOMP_DESTINO', 'PER_SALDO',
          '104_PAGAMENTOS']
FAMILIAS = ['PAG_A_MAIOR', 'PAG_DUPLICIDADE', 'SALDO_CREDITOS_FISCAIS']
COD_PIS = {'6912', '8109', '691201', '810902'}
COD_COFINS = {'5856', '2172', '585601', '217201'}


GRUPOS = {'PISCOFINS': 'PIS/COFINS', 'IRPJCSLL': 'IRPJ/CSLL', 'PREV': 'contribuição previdenciária', 'IRRF': 'IRRF',
          'OUTROS': 'outros tributos'}
COD_IRPJ_CSLL = {'2089', '0220', '2362', '5993', '2430', '3373', '2372', '6012', '2484', '6773', '2469'}


def _grupo(codigo, tributo=''):
    k = str(codigo or '').strip()[:4]
    t = str(tributo or '').upper()
    if k in {x[:4] for x in COD_PIS | COD_COFINS} or t in ('PIS', 'COFINS'):
        return 'PISCOFINS'
    if k in COD_IRPJ_CSLL or t.startswith(('IRPJ', 'CSLL')):
        return 'IRPJCSLL'
    if t.startswith('IRRF') or k in ('0561', '0588', '1708', '3208', '0481', '8045', '5952', '8739'):
        return 'IRRF'
    if t.startswith(('CP ', 'CP', 'SAL', 'SEN', 'SES', 'SEB', 'INC')) or k in ('1082', '1138', '1646', '1170', '1191', '1196', '1200'):
        return 'PREV'
    return 'OUTROS'


def localizar(ctx, nome):
    cli = ctx.get('cliente')
    if not cli:
        return None
    for p in (Path(cli) / '2. Diagnóstico' / '_Análise das consultas' / 'Central' / nome,
              Path(cli) / '1. Documentos' / 'Dados' / nome):
        if p.exists():
            return p
    return None


def _ler(p):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        print(f'[AVISO] {p.name} ilegível: {e}')
        return None


def _n(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def _dist(a, b):
    return abs((int(a[:4]) * 12 + int(a[5:7])) - (int(b[:4]) * 12 + int(b[5:7])))


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    pq, ps = localizar(ctx, 'debitos_quitacao.json'), localizar(ctx, 'perdcomp_saldo_credito.json')
    tem_m200 = c.tem(con, 'efd_contrib_m200')
    if not pq and not ps and not tem_m200:
        papel['motivo'] = 'Sem debitos_quitacao.json/perdcomp_saldo_credito.json (Central ou Dados) nem M200 na base.'
        return c.gravar(ctx, papel)
    indicios, base_rows, fontes, n_univ, comps = [], [], [], 0, set()
    trocados = set()
    q = pd.DataFrame()
    if pq:
        dq = _ler(pq) or {}
        q = pd.DataFrame(dq.get('linhas') or [])
        fontes.append(c.fonte_arquivo(ctx, pq, ['linhas']))
    if len(q):
        for k in ('declarado', 'pago', 'compensado', 'parcelado', 'pedido', 'darf_origem'):
            q[k] = q.get(k, 0.0)
            q[k] = q[k].map(_n)
        if 'aberto' not in q:
            q['aberto'] = q.declarado - q.pago - q.compensado - q.parcelado + q.pedido
        q['aberto'] = q.aberto.map(_n)
        q['arquivo'] = fontes[0]['arquivo']
        q['linha'] = q.get('_linha', pd.Series(range(1, len(q) + 1))).fillna(0).astype(int)
        q = q[q.pa.astype(str).str.match(r'^\d{4}-\d{2}$')]
        n_univ += c.universo_add(papel, q, 'quitacao')
        comps |= set(q.pa)
        acima = q[q.aberto < -c.TOL].copy()
        falta = q[q.aberto > c.TOL].copy()
        pares, usados = [], set()
        for i, a in acima.iterrows():
            v = -a.aberto
            cand = falta[(falta.codigo == a.codigo) & (~falta.index.isin(usados))]
            cand = cand[[0 < _dist(a.pa, p) <= 3 for p in cand.pa] if len(cand) else []]
            cand = cand[(cand.aberto - v).abs() <= max(0.01, 0.005 * v)] if len(cand) else cand
            if len(cand):
                j = cand.index[0]
                usados.add(j)
                pares.append((i, j))
        if pares:
            ii = [i for i, _ in pares]
            jj = [j for _, j in pares]
            val = float(sum(-acima.loc[i].aberto for i in ii))
            indicios.append(c.indicio(
                'PG-PA-TROCADO', 'federal', list(acima.loc[ii].pa) + list(falta.loc[jj].pa), val,
                f'{len(pares)} par(es) DARF acima do débito × débito sem quitação de PA vizinho, mesmo código e valor: ' +
                '; '.join(f'{acima.loc[i].codigo} {acima.loc[i].pa} excesso {c.brl(-acima.loc[i].aberto)} ↔ '
                          f'{falta.loc[j].pa} aberto {c.brl(falta.loc[j].aberto)}' for i, j in pares[:10]) + '.',
                'Conferir o PA informado em cada DARF (comprovante de arrecadação) e pedir a retificação do DARF (REDARF) '
                'antes de tratar o excesso como indébito ou o aberto como dívida.', 2 * len(pares)))
            base_rows.append(pd.concat([acima.loc[ii], falta.loc[jj]]).assign(verificacao='PA trocado'))
            trocados = {(falta.loc[j].pa, 'PIS' if str(falta.loc[j].codigo) in COD_PIS else 'COFINS') for j in jj}
        ra = acima[~acima.index.isin([i for i, _ in pares])]
        rf = falta[~falta.index.isin(usados)]
        # 2.3.14 (CLIENTE_910 119): um indício por grupo de tributo. Agregado, o indício foi "tratado" por um achado de PIS/COFINS
        # e o DARF de IRPJ/CSLL sem débito declarado (R$ 58 mil em 19/08/2025) ficou omitido; cada grupo pede destino.
        ra = ra.assign(_grupo=[_grupo(cd, tb) for cd, tb in zip(ra.codigo, ra.get('tributo', ra.codigo))]) if len(ra) else ra
        for grupo, sub in (ra.groupby('_grupo') if len(ra) else []):
            # Homologação 24/11 (lacuna 14): um DARF "acima do débito" pode ter quitado débitos sem quitação de PA
            # ANTERIOR (com acréscimos, por isso sem valor igual). Lista esses débitos na contraprova: é REDARF, não indébito.
            anteriores = []
            for r in sub.itertuples():
                for f in rf.itertuples():
                    if str(f.pa) < str(r.pa) and 0 < _dist(f.pa, r.pa) <= 12:
                        anteriores.append(f'{r.codigo} {r.pa} × {f.codigo} {f.pa} aberto {c.brl(f.aberto)}')
            sem_debito = sub[sub.declarado <= c.TOL]
            indicios.append(c.indicio(
                'PG-DARF-ACIMA' + ('' if grupo == 'PISCOFINS' else '-' + grupo), 'federal', list(sub.pa), float(-sub.aberto.sum()),
                f'{len(sub)} linha(s) de {GRUPOS[grupo]} com quitação acima do débito declarado (líquida do já pedido em '
                f'PER/DCOMP), soma {c.brl(-sub.aberto.sum())}. Maiores: ' + '; '.join(
                    f'{r.codigo} {r.pa} {c.brl(-r.aberto)}' for r in sub.nsmallest(8, 'aberto').itertuples()) + '.'
                + (f' {len(sem_debito)} delas sem nenhum débito declarado no PA (soma {c.brl(sem_debito.pago.sum())}): '
                   'pagamento indevido a restituir ou débito não declarado a retificar.' if len(sem_debito) else '')
                + (f' Há {len(anteriores)} débito(s) sem quitação em PA anterior (até 12 meses) que o DARF pode ter quitado: '
                   + '; '.join(anteriores[:8]) + '.' if anteriores else ''),
                'Conferir declaração do PA (DCTF/DCTFWeb retificadora), vinculação do DARF e pedidos anteriores.'
                + (' Antes de tratar como indébito, conferir no comprovante de arrecadação se o DARF quitou os débitos de PA '
                   'anterior listados (com multa e juros): nesse caso é retificação do DARF (REDARF), não restituição.'
                   if anteriores else ''), len(sub)))
            base_rows.append(sub.drop(columns=['_grupo']).assign(verificacao=f'DARF acima do débito ({GRUPOS[grupo]})'))
        if len(rf):
            indicios.append(c.indicio(
                'PG-SEM-QUITACAO', 'federal', list(rf.pa), float(rf.aberto.sum()),
                f'{len(rf)} débito(s) declarado(s) sem quitação comprovada, soma {c.brl(rf.aberto.sum())}.',
                'Conferir pagamento fora da pasta, parcelamento, compensação de ofício e a situação fiscal; ausência do '
                'comprovante não prova falta de pagamento.', len(rf)))
            base_rows.append(rf.assign(verificacao='débito sem quitação'))
        dc = q[(q.pedido > q.darf_origem + c.TOL) & (q.darf_origem > 0)]
        if len(dc):
            indicios.append(c.indicio(
                'PG-DCOMP-ACIMA-DARF', 'federal', list(dc.pa), float((dc.pedido - dc.darf_origem).sum()),
                f'{len(dc)} PA(s) em que o pedido em PER/DCOMP supera o DARF de origem: ' +
                '; '.join(f'{r.codigo} {r.pa} DARF {c.brl(r.darf_origem)} x pedido {c.brl(r.pedido)}' for r in dc.head(8).itertuples()) + '.',
                'Conferir os PER/DCOMP do crédito (retificadores, cancelados) e o despacho decisório.', len(dc)))
            base_rows.append(dc.assign(verificacao='PER/DCOMP acima do DARF'))
    if ps:
        dsc = _ler(ps) or {}
        cr = pd.DataFrame(dsc.get('creditos') or [])
        fontes.append(c.fonte_arquivo(ctx, ps, ['creditos']))
        n_univ += c.universo_add(papel, cr, 'perdcomp')
        if len(cr) and {'consumido', 'valor_original'} <= set(cr.columns):
            cr['excesso'] = cr.consumido.map(_n) - cr.valor_original.map(_n)
            ex = cr[cr.excesso > c.TOL]
            if len(ex):
                indicios.append(c.indicio(
                    'PG-DCOMP-CONSUMO-ACIMA', 'federal', [], float(ex.excesso.sum()),
                    f'{len(ex)} crédito(s) com consumo em PER/DCOMP acima do valor original, soma {c.brl(ex.excesso.sum())}.',
                    'Conferir a cadeia de documentos do crédito e a atualização pela Selic antes de tratar como excesso.',
                    len(ex)))
                base_rows.append(ex.assign(arquivo=fontes[-1]['arquivo'], linha=ex.index + 1, verificacao='consumo acima'))
    quadro = pd.DataFrame()
    if tem_m200:
        m = []
        for trib, v in (('PIS', 'efd_contrib_m200'), ('COFINS', 'efd_contrib_m600')):
            if c.tem(con, v):
                x = c.df(con, f"SELECT competencia pa, '{trib}' tributo, sum(VL_TOT_CONT_NC_PER + VL_TOT_CONT_CUM_PER) debito, "
                              f"sum(VL_TOT_CONT_REC) a_recolher, min(arquivo) arquivo, min(linha) linha FROM {v} GROUP BY 1")
                m.append(x)
        quadro = pd.concat(m, ignore_index=True)
        n_univ += c.universo_add(papel, quadro, 'apuracao')
        comps |= set(quadro.pa)
        quadro['situacao'] = ['sem débito' if d <= c.TOL else ('absorvido por crédito' if r <= c.TOL else 'com guia')
                              for d, r in zip(quadro.debito, quadro.a_recolher)]
        if len(q):
            qq = q.assign(tributo=q.codigo.astype(str).map(lambda k: 'PIS' if k in COD_PIS else 'COFINS' if k in COD_COFINS else None))
            agg = qq.dropna(subset=['tributo']).groupby(['pa', 'tributo']).agg(declarado=('declarado', 'sum'), pago=('pago', 'sum'),
                                                                              compensado=('compensado', 'sum')).reset_index()
            quadro = quadro.merge(agg, on=['pa', 'tributo'], how='left')
            dentro = quadro[quadro.pa.between(q.pa.min(), q.pa.max())]
            div = dentro[(dentro.declarado.fillna(0) - dentro.a_recolher).abs() > c.TOL]
            if len(div):
                indicios.append(c.indicio(
                    'PG-EFD-X-DCTF', 'PIS/COFINS', list(div.pa), float((div.a_recolher - div.declarado.fillna(0)).abs().sum()),
                    f'{len(div)} PA(s) com contribuição a recolher na EFD (M200/M600) diferente do débito declarado: ' +
                    '; '.join(f'{r.pa} {r.tributo} EFD {c.brl(r.a_recolher)} x declarado {c.brl(r.declarado or 0)}'
                              for r in div.head(8).itertuples()) + '.',
                    'Conferir DCTF/DCTFWeb do PA, retificações e retenções deduzidas antes de concluir.', len(div)))
                base_rows.append(div.assign(verificacao='EFD x declarado'))
            # homologação 24/11 (caso de referência, COFINS 07/2023): "com guia" não basta; a guia precisa cobrir o a recolher
            falta = dentro.assign(pago=dentro.pago.fillna(0), compensado=dentro.compensado.fillna(0))
            falta = falta.assign(falta=falta.a_recolher - falta.pago - falta.compensado)
            vencido = falta.pa.map(lambda p: c.mes_seguinte(p) + '-25' < ctx['hoje'].isoformat())   # PIS/COFINS: dia 25
            falta = falta[(falta.situacao == 'com guia') & (falta.falta > 10.0) & vencido &
                          ~pd.Series([(p, t) in trocados for p, t in zip(falta.pa, falta.tributo)], index=falta.index)]
            if len(falta):
                indicios.append(c.indicio(
                    'PG-EFD-SEM-QUITACAO', 'PIS/COFINS', list(falta.pa), float(falta.falta.sum()),
                    f'{len(falta)} PA(s) com contribuição a recolher na EFD acima do pago e compensado: ' +
                    '; '.join(f'{r.pa} {r.tributo} a recolher {c.brl(r.a_recolher)}, pago {c.brl(r.pago or 0)}, '
                              f'compensado {c.brl(r.compensado or 0)}, falta {c.brl(r.falta)}'
                              for r in falta.head(8).itertuples()) + '.',
                    'Conferir DARF com PA trocado (mês vizinho), parcelamento e DCOMP antes de concluir; o que faltar e não '
                    'estiver declarado não aparece no SIEF e fica exposto a lançamento de ofício.', len(falta)))
                base_rows.append(falta.assign(verificacao='EFD x quitação'))
    papel['fontes'] = fontes + c.fontes_de(ctx, [('efd_contrib_m200', ['M200']), ('efd_contrib_m600', ['M600'])])
    sit = quadro.situacao.value_counts().to_dict() if len(quadro) else {}
    papel['universo'] = {'descricao': f'Linhas de débito/quitação por PA e código e M200/M600 por competência. '
                                      f'Competências PIS/COFINS: {sit}.', 'linhas': int(n_univ), 'competencias': sorted(comps)}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) entre débito, pagamento e compensação.' if indicios
                       else 'Débitos, pagamentos e compensações conciliados.')
    if not pq and not ps:
        papel['motivo'] += ' Sem papel de pagamentos (Central/Dados): pagamento não verificado.'
    bdf = pd.concat(base_rows, ignore_index=True) if base_rows else None
    if bdf is not None:
        bdf = bdf[[k for k in bdf.columns if k not in ('comp_por_doc', 'vinc_por_doc', 'docs', 'darfs_pagamentos')]]
    return c.gravar(ctx, papel, bdf, {'Quadro_PIS_COFINS': quadro})
