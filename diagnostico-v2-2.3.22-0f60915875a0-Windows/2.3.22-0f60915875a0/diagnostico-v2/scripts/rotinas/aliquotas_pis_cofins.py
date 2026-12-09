# -*- coding: utf-8 -*-
"""IT11 · Alíquota de PIS/COFINS × regime da competência (0110 COD_INC_TRIB) × CST.

Regime 1 = não cumulativo; 2 = cumulativo; 3 = ambos (só aponta alíquota incoerente com o próprio código).
- Créditos M100/M500 de alíquota básica (COD_CRED terminado em 01) fora de 1,65%/7,6% — em especial 0,65%/3%
  (alíquota cumulativa em crédito não cumulativo).
- Itens de crédito C170/C175/A170/F100/D101/D105 com CST 50–56 a 0,65%/3% em regime não cumulativo.
- Débito: M210/M610 COD_CONT 01 (básica NC) fora de 1,65/7,6 ou COD_CONT 51 (básica cumulativa) fora de 0,65/3;
  COD_CONT 51 em regime 1 e 01 em regime 2; saídas C170/C175 CST 01 com alíquota do outro regime.
Diferença = base × (alíquota esperada − informada). Positivo em crédito = crédito a menor; em débito = débito a menor.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'aliquotas_pis_cofins'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO', 'REG_MENSAL', 'BASE_DIVERGENTE', '011_TRIB']
FAMILIAS = ['CRED_PISCOFINS_NC', 'CLASSIF_SAIDAS', 'CLASSIF_REGIME']
NC = {'PIS': 1.65, 'COFINS': 7.6}
CUM = {'PIS': 0.65, 'COFINS': 3.0}
CST_CRED = ('50', '51', '52', '53', '54', '55', '56')


def _regime(con):
    if not c.tem(con, 'efd_contrib_0110'):
        return {}
    return dict(con.execute('SELECT competencia, max(COD_INC_TRIB) FROM efd_contrib_0110 GROUP BY 1').fetchall())


def _perto(a, b):
    return a is not None and abs(float(a) - b) < 0.005


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    reg = _regime(con)
    if not reg:
        papel['motivo'] = 'Sem EFD-Contribuições (0110) na base.'
        return c.gravar(ctx, papel)
    achados = []
    n_univ = 0
    # 1. créditos M100/M500 de alíquota básica
    for trib, v, aliq in (('PIS', 'efd_contrib_m100', 'ALIQ_PIS'), ('COFINS', 'efd_contrib_m500', 'ALIQ_COFINS')):
        if not c.tem(con, v):
            continue
        d = c.df(con, f"SELECT arquivo, linha, competencia, COD_CRED, VL_BC_{trib} base, {aliq} aliq FROM {v}")
        n_univ += c.universo_add(papel, d, 'aliquota')
        d = d[d.COD_CRED.str[-2:].eq('01') & d.aliq.notna() & (d.base.fillna(0) > 0)]
        d = d[d.competencia.map(reg).isin(['1', '3'])]
        d = d[(d.aliq - NC[trib]).abs() >= 0.005]
        for r in d.itertuples():
            achados.append({'grupo': 'credito_bloco_m', 'tributo': trib, 'arquivo': r.arquivo, 'linha': r.linha,
                            'competencia': r.competencia, 'registro': v[-4:].upper(), 'codigo': r.COD_CRED,
                            'regime': reg.get(r.competencia), 'base': r.base, 'aliq_informada': r.aliq,
                            'aliq_esperada': NC[trib], 'diferenca': r.base * (NC[trib] - r.aliq) / 100})
    # 2. itens de crédito a 0,65/3 em regime não cumulativo
    for v, regn, cstcol, campos in (('efd_contrib_c170', 'C170', 'CST_PIS', 'VL_BC_PIS b_p, ALIQ_PIS a_p, VL_BC_COFINS b_c, ALIQ_COFINS a_c'),
                                    ('efd_contrib_c175', 'C175', 'CST_PIS', 'VL_BC_PIS b_p, ALIQ_PIS a_p, VL_BC_COFINS b_c, ALIQ_COFINS a_c'),
                                    ('efd_contrib_a170', 'A170', 'CST_PIS', 'VL_BC_PIS b_p, ALIQ_PIS a_p, VL_BC_COFINS b_c, ALIQ_COFINS a_c'),
                                    ('efd_contrib_f100', 'F100', 'CST_PIS', 'VL_BC_PIS b_p, ALIQ_PIS a_p, VL_BC_COFINS b_c, ALIQ_COFINS a_c')):
        if not c.tem(con, v):
            continue
        d = c.df(con, f'SELECT arquivo, linha, competencia, {cstcol} cst, {campos} FROM {v}')
        n_univ += c.universo_add(papel, d, 'aliquota')
        reg_d = d.competencia.map(reg)
        cred = d[d.cst.isin(CST_CRED) & reg_d.eq('1')]
        cum = cred[(cred.a_p.sub(CUM['PIS']).abs() < 0.005) | (cred.a_c.sub(CUM['COFINS']).abs() < 0.005)]
        sai = d[d.cst.isin(['01']) & reg_d.isin(['1', '2'])]
        sai = sai.assign(reg=sai.competencia.map(reg))
        sai_err = sai[((sai.reg == '1') & ((sai.a_p - CUM['PIS']).abs() < 0.005)) |
                      ((sai.reg == '2') & ((sai.a_p - NC['PIS']).abs() < 0.005))]
        for grupo, x, esp in (('credito_item', cum, NC), ('debito_item', sai_err, None)):
            for r in x.itertuples():
                rg = reg.get(r.competencia)
                e = esp or (CUM if rg == '2' else NC)
                for trib, b, a in (('PIS', r.b_p, r.a_p), ('COFINS', r.b_c, r.a_c)):
                    if b and a is not None and abs(a - e[trib]) >= 0.005:
                        achados.append({'grupo': grupo, 'tributo': trib, 'arquivo': r.arquivo, 'linha': r.linha,
                                        'competencia': r.competencia, 'registro': regn, 'codigo': r.cst, 'regime': rg,
                                        'base': b, 'aliq_informada': a, 'aliq_esperada': e[trib],
                                        'diferenca': b * (e[trib] - a) / 100})
    # 3. débito M210/M610
    for trib, v in (('PIS', 'efd_contrib_m210'), ('COFINS', 'efd_contrib_m610')):
        if not c.tem(con, v):
            continue
        d = c.df(con, f'SELECT arquivo, linha, competencia, COD_CONT, VL_BC_CONT base, ALIQ_{trib} aliq FROM {v}')
        n_univ += c.universo_add(papel, d, 'aliquota')
        for r in d.itertuples():
            rg = reg.get(r.competencia)
            esp = NC[trib] if r.COD_CONT == '01' else CUM[trib] if r.COD_CONT == '51' else None
            fora = (rg == '1' and r.COD_CONT == '51') or (rg == '2' and r.COD_CONT == '01')
            if (esp is not None and r.aliq is not None and abs(r.aliq - esp) >= 0.005 and (r.base or 0) > 0) or fora:
                e = (CUM if rg == '2' else NC)[trib] if fora else esp
                achados.append({'grupo': 'debito_bloco_m', 'tributo': trib, 'arquivo': r.arquivo, 'linha': r.linha,
                                'competencia': r.competencia, 'registro': v[-4:].upper(), 'codigo': r.COD_CONT,
                                'regime': rg, 'base': r.base, 'aliq_informada': r.aliq, 'aliq_esperada': e,
                                'diferenca': (r.base or 0) * (e - (r.aliq or 0)) / 100})
    a = pd.DataFrame(achados)
    indicios = []
    rot = {'credito_bloco_m': ('AL-CRED-M100', 'Crédito M100/M500 de alíquota básica (cód. xx01) fora de 1,65%/7,6% em regime não cumulativo'),
           'credito_item': ('AL-CRED-ITEM', 'Itens de crédito (CST 50–56) a 0,65%/3% (alíquota cumulativa) em regime não cumulativo'),
           'debito_bloco_m': ('AL-DEB-M210', 'Contribuição M210/M610 com código/alíquota incompatível com o regime do 0110'),
           'debito_item': ('AL-DEB-ITEM', 'Saídas CST 01 com alíquota do outro regime')}
    if len(a):
        for g, x in a.groupby('grupo'):
            idd, txt = rot[g]
            por = x.groupby(['competencia', 'tributo']).agg(base=('base', 'sum'), dif=('diferenca', 'sum'),
                                                           aliq=('aliq_informada', lambda s: ', '.join(sorted({f'{v:g}' for v in s.dropna()}))))
            indicios.append(c.indicio(
                idd, 'PIS/COFINS', list(x.competencia), float(x.diferenca.sum()),
                f'{txt}: {len(x)} linha(s). ' + '; '.join(f'{k[0]} {k[1]} base {c.brl(r.base)} alíq. {r.aliq} dif. {c.brl(r.dif)}'
                                                         for k, r in por.head(12).iterrows()) +
                f'. Diferença total base × (esperada − informada) = {c.brl(x.diferenca.sum())}.',
                'Confirmar produto, fornecedor e enquadramento (alíquota diferenciada, ZFM, regime misto, receita '
                'excluída do regime) antes de tratar como erro de alíquota.', len(x)))
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_0110', ['0110']), ('efd_contrib_m100', ['M100']),
                                        ('efd_contrib_m500', ['M500']), ('efd_contrib_m210', ['M210']),
                                        ('efd_contrib_m610', ['M610']), ('efd_contrib_c170', ['C170']),
                                        ('efd_contrib_c175', ['C175']), ('efd_contrib_a170', ['A170']),
                                        ('efd_contrib_f100', ['F100'])])
    papel['universo'] = {'descricao': 'Linhas M100/M500/M210/M610/C170/C175/A170/F100 com alíquota, confrontadas com o '
                                      f'regime do 0110 (regimes encontrados: {sorted(set(reg.values()))}).',
                         'linhas': int(n_univ), 'competencias': sorted(reg)}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} grupo(s) de alíquota incompatível com regime/CST.' if indicios
                       else 'Alíquotas coerentes com o regime e o CST.')
    return c.gravar(ctx, papel, a if len(a) else None)
