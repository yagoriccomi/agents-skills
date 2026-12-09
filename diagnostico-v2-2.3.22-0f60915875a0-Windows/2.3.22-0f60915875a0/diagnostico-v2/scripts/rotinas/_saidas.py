# -*- coding: utf-8 -*-
"""Itens de saída da EFD-Contribuições com o participante e o NCM (base comum das regras de saída, 29/11/2026).

C170 (item) + C100 (documento: participante, número, chave, data) + 0150 (CNPJ/CPF, IE, município) + 0200 (NCM,
descrição). Tudo do próprio arquivo SPED; nada de fonte externa. Uma linha por item, com `arquivo` e `linha` do C170
para o rastreio da evidência.
"""
from __future__ import annotations

import sys
import pandas as pd

from . import _comum as c

# IBGE: dois primeiros dígitos do código do município -> UF
UF_IBGE = {'11': 'RO', '12': 'AC', '13': 'AM', '14': 'RR', '15': 'PA', '16': 'AP', '17': 'TO', '21': 'MA', '22': 'PI',
           '23': 'CE', '24': 'RN', '25': 'PB', '26': 'PE', '27': 'AL', '28': 'SE', '29': 'BA', '31': 'MG', '32': 'ES',
           '33': 'RJ', '35': 'SP', '41': 'PR', '42': 'SC', '43': 'RS', '50': 'MS', '51': 'MT', '52': 'GO', '53': 'DF'}


def _num(s):
    return pd.to_numeric(s.astype(str).str.replace(',', '.', regex=False), errors='coerce').fillna(0.0)


def _campos_0200(con, view):
    """0200 gravado como lista em `campos`: COD_ITEM, DESCR_ITEM, COD_BARRA, COD_ANT_ITEM, UNID_INV, TIPO_ITEM, COD_NCM."""
    if not c.tem(con, view):
        return pd.DataFrame(columns=['arquivo', 'COD_ITEM', 'DESCR_ITEM', 'NCM'])
    d = c.df(con, f'SELECT arquivo, campos FROM "{view}"')
    out = []
    for r in d.itertuples():
        cp = list(r.campos) if r.campos is not None else []
        if len(cp) >= 7:
            out.append((r.arquivo, str(cp[0]).strip(), str(cp[1]).strip(), str(cp[6]).strip()))
    return pd.DataFrame(out, columns=['arquivo', 'COD_ITEM', 'DESCR_ITEM', 'NCM']).drop_duplicates(['arquivo', 'COD_ITEM'])


def uf_empresa(con):
    for v in ('efd_icms_0000', 'efd_contrib_0000'):
        if c.tem(con, v):
            d = c.df(con, f'SELECT * FROM "{v}" LIMIT 1')
            for col in ('UF',):
                if col in d.columns and str(d[col].iloc[0]).strip():
                    return str(d[col].iloc[0]).strip()
            if 'COD_MUN' in d.columns:
                return UF_IBGE.get(str(d['COD_MUN'].iloc[0])[:2])
    return None


def regime_pis_cofins(con):
    """{competencia: 'nao_cumulativo' | 'cumulativo' | 'misto'} pelo 0110 (COD_INC_TRIB 1, 2, 3)."""
    if not c.tem(con, 'efd_contrib_0110'):
        return {}
    d = c.df(con, 'SELECT competencia, COD_INC_TRIB FROM efd_contrib_0110')
    m = {'1': 'nao_cumulativo', '2': 'cumulativo', '3': 'misto'}
    return {r.competencia: m.get(str(r.COD_INC_TRIB).strip(), 'nao_cumulativo') for r in d.itertuples()}


def itens_saida(con, onde=''):
    """DataFrame dos itens de saída (C100 IND_OPER 1) da EFD-Contribuições, ou None sem as views.

    `onde`: filtro SQL sobre o C170 (aliás `i`), aplicado antes de juntar e tratar — numa base grande (CLIENTE_910 119: milhões
    de itens) trazer tudo para o pandas levava ~3 min por rotina; filtrado no DuckDB, segundos."""
    if not (c.tem(con, 'efd_contrib_c170') and c.tem(con, 'efd_contrib_c100')):
        return None
    filtro = f' AND ({onde})' if onde else ''
    x = c.df(con, 'SELECT i.arquivo, i.linha, i.pai_linha, i.competencia, i.COD_ITEM, i.DESCR_COMPL, i.CFOP, i.CST_ICMS, '
                  'i.CST_PIS, i.VL_ITEM, i.VL_DESC, i.VL_BC_PIS, i.ALIQ_PIS, i.VL_PIS, i.ALIQ_COFINS, i.VL_COFINS, i.VL_ICMS, '
                  'i.ALIQ_ICMS, i.QTD, i.UNID, d.IND_OPER, d.COD_PART, d.NUM_DOC, d.CHV_NFE, d.DT_DOC, d.COD_SIT '
                  'FROM efd_contrib_c170 i JOIN efd_contrib_c100 d ON d.arquivo = i.arquivo AND d.linha = i.pai_linha '
                  "WHERE trim(CAST(d.IND_OPER AS VARCHAR)) = '1' "
                  "AND trim(CAST(d.COD_SIT AS VARCHAR)) NOT IN ('02', '03', '04', '05')" + filtro)   # canceladas etc.
    if c.tem(con, 'efd_contrib_0150'):
        p = c.df(con, 'SELECT arquivo, COD_PART, NOME, CNPJ, CPF, IE, COD_MUN FROM efd_contrib_0150') \
            .drop_duplicates(['arquivo', 'COD_PART'])
        x = x.merge(p, on=['arquivo', 'COD_PART'], how='left')
    for col in ('NOME', 'CNPJ', 'CPF', 'IE', 'COD_MUN'):
        if col not in x.columns:
            x[col] = ''
        x[col] = x[col].fillna('').astype(str).str.strip()
    x = x.merge(_campos_0200(con, 'efd_contrib_0200'), on=['arquivo', 'COD_ITEM'], how='left')
    x['NCM'] = x['NCM'].fillna('').astype(str).str.replace('.', '', regex=False).str.strip()
    x['DESCR'] = (x['DESCR_ITEM'].fillna('').astype(str) + ' ' + x['DESCR_COMPL'].fillna('').astype(str)).map(c.sem_acento)
    for k in ('VL_ITEM', 'VL_DESC', 'VL_BC_PIS', 'ALIQ_PIS', 'VL_PIS', 'ALIQ_COFINS', 'VL_COFINS', 'VL_ICMS', 'ALIQ_ICMS', 'QTD'):
        x[k] = _num(x[k])
    x['CFOP'] = x['CFOP'].astype(str).str.strip()
    x['CST_ICMS'] = x['CST_ICMS'].astype(str).str.strip().str[-2:]
    x['CST_PIS'] = x['CST_PIS'].astype(str).str.strip().str.zfill(2)
    x['VL_LIQ'] = (x['VL_ITEM'] - x['VL_DESC']).clip(lower=0)
    import numpy as np
    x['destinatario'] = np.where(x.CNPJ != '', 'PJ', np.where(x.CPF != '', 'PF', 'sem_cadastro'))
    x['UF_DEST'] = x['COD_MUN'].str[:2].map(UF_IBGE).fillna('')
    return x


def aliquota_interna_observada(con, uf):
    """{competencia: alíquota} modal das saídas internas tributadas (CFOP 5xxx, CST 00/20, ALIQ_ICMS > 0) da EFD
    ICMS/IPI ou do C170 da EFD-Contribuições: a alíquota que a própria empresa aplica no estado (sem tabela externa)."""
    for view, cols in (('efd_icms_c190', 'competencia, CST_ICMS, CFOP, ALIQ_ICMS, VL_BC_ICMS'),
                       ('efd_contrib_c170', 'competencia, CST_ICMS, CFOP, ALIQ_ICMS, VL_BC_ICMS')):
        if not c.tem(con, view):
            continue
        try:
            d = c.df(con, f'SELECT {cols} FROM "{view}"')
        except Exception:          # noqa: BLE001  (view sem as colunas esperadas)
            print(f'[AVISO] projeção indisponível para a consulta de saídas: {type(erro).__name__}', file=sys.stderr)
            continue
        d['CFOP'] = d['CFOP'].astype(str).str.strip()
        d['CST'] = d['CST_ICMS'].astype(str).str.strip().str[-2:]
        d['ALIQ'] = _num(d['ALIQ_ICMS'])
        d['BC'] = _num(d['VL_BC_ICMS'])
        d = d[d.CFOP.str.startswith('5') & d.CST.isin(['00', '20']) & (d.ALIQ >= 7) & (d.BC > 0)]
        if d.empty:
            continue
        out = {}
        for comp, g in d.groupby('competencia'):
            out[comp] = float(g.groupby('ALIQ').BC.sum().idxmax()) / 100.0
        return out
    return {}
