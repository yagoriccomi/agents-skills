# -*- coding: utf-8 -*-
"""Devolução de compra sem estorno do crédito de PIS/COFINS (2.3.14; omissão da CLIENTE_910 119, R$ 45.066,86).

A devolução de mercadoria comprada com crédito (CFOP 5.201, 5.202, 5.208-5.210, 5.410-5.413, 5.553, 5.556 e os
correspondentes 6.xxx/7.xxx) desfaz a aquisição: o crédito tomado na entrada tem de ser estornado no mês da devolução
(M110/M510 com ajuste de redução, código 06 - estorno, ou entrada escriturada pelo líquido).

Critério, por competência, na EFD-Contribuições:
- crédito a estornar = Σ (valor do item devolvido − desconto) × (alíquota de PIS + COFINS da última entrada com crédito,
  CST 50 a 66, do mesmo código de item até o mês da devolução);
- estorno feito = Σ VL_AJ dos M110/M510 de redução (IND_AJ 0) com COD_AJ 06;
- indício quando o crédito a estornar passa do estorno feito em mais de R$ 10.
Item devolvido cuja entrada não teve crédito (monofásico, alíquota zero, CST 70-75) não entra. É indício, não achado:
a contraprova é a nota original e a escrituração da entrada.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'devolucao_compra'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO']
FAMILIAS = ['CRED_PISCOFINS_NC']
CFOP_DEV = {f'{p}{s}' for p in '567' for s in ('201', '202', '208', '209', '210', '410', '411', '412', '413', '553', '556')}


def _ajustes_estorno(con, view):
    """VL_AJ de redução com código 06 (estorno) por competência; o registro vem com os campos em lista."""
    if not c.tem(con, view):
        return {}
    m = c.df(con, f'SELECT * FROM "{view}"')
    out = {}
    for r in m.to_dict('records'):
        campos = r.get('campos')
        if campos is not None and not isinstance(campos, str):
            campos = list(campos)
        if isinstance(campos, list) and len(campos) >= 3:
            ind, val, cod = str(campos[0]).strip(), campos[1], str(campos[2]).strip()
        else:
            ind, val, cod = str(r.get('IND_AJ', '')).strip(), r.get('VL_AJ'), str(r.get('COD_AJ', '')).strip()
        if ind == '0' and cod == '06':
            try:
                v = float(str(val).replace(',', '.'))
            except (TypeError, ValueError):
                v = 0.0
            out[r['competencia']] = out.get(r['competencia'], 0.0) + v
    return out


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_contrib_c170'):
        papel['motivo'] = 'Sem C170 da EFD-Contribuições na base: devolução de compra não verificada.'
        return c.gravar(ctx, papel)
    d = c.df(con, 'SELECT competencia, COD_ITEM, CFOP, CST_PIS, VL_ITEM, VL_DESC, ALIQ_PIS, ALIQ_COFINS, arquivo, linha '
                  'FROM efd_contrib_c170')
    for k in ('VL_ITEM', 'VL_DESC', 'ALIQ_PIS', 'ALIQ_COFINS'):
        d[k] = pd.to_numeric(d[k], errors='coerce').fillna(0.0)
    d['CFOP'] = d['CFOP'].astype(str).str.strip()
    cst = pd.to_numeric(d['CST_PIS'], errors='coerce')
    ent = d[cst.between(50, 66) & (d.ALIQ_PIS + d.ALIQ_COFINS > 0)].sort_values('competencia')
    dev = d[d.CFOP.isin(CFOP_DEV)].copy()
    n_univ = c.universo_add(papel, dev, 'devolucoes')
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_c170', ['C170']), ('efd_contrib_m110', ['M110']),
                                        ('efd_contrib_m510', ['M510'])])
    if dev.empty:
        papel['universo'] = {'descricao': 'Nenhuma saída de devolução de compra no C170 da EFD-Contribuições.',
                             'linhas': int(n_univ), 'competencias': []}
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Sem devolução de compra no período.'
        return c.gravar(ctx, papel)
    # alíquota da última entrada com crédito do mesmo item até o mês da devolução
    aliq = []
    por_item = {k: g[['competencia', 'ALIQ_PIS', 'ALIQ_COFINS']].to_numpy() for k, g in ent.groupby('COD_ITEM')}
    for r in dev.itertuples():
        hist = por_item.get(r.COD_ITEM)
        a = 0.0
        if hist is not None:
            antes = [h for h in hist if str(h[0]) <= str(r.competencia)]
            if antes:
                a = float(antes[-1][1]) + float(antes[-1][2])
        aliq.append(a)
    dev['aliq_credito'] = aliq
    dev['credito_a_estornar'] = (dev.VL_ITEM - dev.VL_DESC).clip(lower=0) * dev.aliq_credito / 100.0
    com = dev[dev.credito_a_estornar > 0]
    estorno = {}
    for v in ('efd_contrib_m110', 'efd_contrib_m510'):
        for k, x in _ajustes_estorno(con, v).items():
            estorno[k] = estorno.get(k, 0.0) + x
    por_mes = com.groupby('competencia').credito_a_estornar.sum()
    falta = {m: float(v - estorno.get(m, 0.0)) for m, v in por_mes.items() if v - estorno.get(m, 0.0) > 10.0}
    papel['universo'] = {'descricao': f'{len(dev)} item(ns) de devolução de compra no C170; {len(com)} com entrada creditada '
                                      'do mesmo item; estorno pelos M110/M510 de redução código 06.',
                         'linhas': int(n_univ), 'competencias': sorted(set(dev.competencia))}
    if not falta:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Devoluções de compra com crédito estornadas no mês (ou sem crédito na entrada).'
        return c.gravar(ctx, papel)
    total = sum(falta.values())
    papel['indicios'] = [c.indicio(
        'DEV-COMPRA-SEM-ESTORNO', 'PIS/COFINS', list(falta), total,
        f'{len(falta)} competência(s) com devolução de compra de item creditado na entrada e estorno menor que o crédito: '
        f'soma {c.brl(total)}. Maiores: ' + '; '.join(f'{m} {c.brl(v)}' for m, v in sorted(falta.items(), key=lambda x: -x[1])[:8])
        + '.',
        'Conferir a nota de entrada original (crédito tomado, CST 50 a 66) e se a entrada foi escriturada pelo líquido da '
        'devolução; sem estorno, é risco de glosa do crédito (Lei 10.833/2003, art. 3º; IN RFB 2.121/2022, art. 167).',
        int(len(com)))]
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'Devolução de compra sem estorno do crédito em {len(falta)} competência(s).'
    return c.gravar(ctx, papel, com.assign(verificacao='devolução de compra com crédito na entrada'))
