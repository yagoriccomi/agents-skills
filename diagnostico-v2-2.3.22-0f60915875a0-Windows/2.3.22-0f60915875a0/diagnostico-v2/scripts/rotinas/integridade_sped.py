# -*- coding: utf-8 -*-
"""IT21 · Integridade das escriturações.

1. D200 (EFD-Contribuições) sem D201/D205, ou com D201 abaixo do valor do documento: receita de transporte fora da base.
2. C100 regular da EFD-Contribuições sem C170/C175 (escrituração individualizada exige o item).
3. D190 (saídas da EFD ICMS-IPI) × D200 (EFD-Contribuições) por competência.
4. Competências com documento na EFD ICMS-IPI e sem EFD-Contribuições (ou com EFD-Contribuições sem documento).
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'integridade_sped'
PONTOS = ['SPED_ENTREGAS', 'PERIODOS_COMUNS', 'PIS_APURACAO', 'COF_APURACAO', 'BASE_DIVERGENTE']
FAMILIAS = ['CLASSIF_SAIDAS', 'CRED_PISCOFINS_NC']
SIT_REGULAR = ('00', '01', '06', '07', '08')
SIT_SEM_VALOR = ('02', '03', '04', '05')


def _d200(ctx, base_rows):
    con = ctx['con']
    if not c.tem(con, 'efd_contrib_d200'):
        return [], 0
    t201 = c.tem(con, 'efd_contrib_d201')
    t205 = c.tem(con, 'efd_contrib_d205')
    sql = f'''
      WITH d AS (SELECT arquivo, linha, competencia, COD_SIT, NUM_DOC_INI, NUM_DOC_FIN, CFOP,
                        coalesce(VL_DOC,0) - coalesce(VL_DESC,0) vl FROM efd_contrib_d200
                 WHERE coalesce(COD_SIT,'00') NOT IN {SIT_SEM_VALOR}),
           p AS ({"SELECT arquivo, pai_linha, sum(VL_ITEM) it, sum(VL_BC_PIS) bc, count(*) n FROM efd_contrib_d201 GROUP BY 1,2"
                  if t201 else "SELECT NULL arquivo, NULL pai_linha, 0.0 it, 0.0 bc, 0 n WHERE false"}),
           q AS ({"SELECT arquivo, pai_linha, count(*) n FROM efd_contrib_d205 GROUP BY 1,2"
                  if t205 else "SELECT NULL arquivo, NULL pai_linha, 0 n WHERE false"})
      SELECT d.*, coalesce(p.it,0) d201_vl_item, coalesce(p.bc,0) d201_bc, coalesce(p.n,0) n_d201, coalesce(q.n,0) n_d205
      FROM d LEFT JOIN p ON p.arquivo=d.arquivo AND p.pai_linha=d.linha
             LEFT JOIN q ON q.arquivo=d.arquivo AND q.pai_linha=d.linha'''
    d = c.df(con, sql)
    d['falta'] = (d.vl - d.d201_vl_item).clip(lower=0)
    ruim = d[(d.n_d201 == 0) | (d.n_d205 == 0) | (d.falta > 0.01)]
    out = []
    if len(ruim):
        por = ruim.groupby('competencia').agg(falta=('falta', 'sum'), n=('linha', 'count'),
                                              sem201=('n_d201', lambda s: int((s == 0).sum()))).reset_index()
        tot = float(por.falta.sum())
        fbc = (d.vl - d.d201_bc).clip(lower=0).groupby(d.competencia).sum()
        out.append(c.indicio(
            'IS-D200-SEM-D201', 'PIS/COFINS', list(por.competencia), tot,
            f'{len(ruim)} D200 (de {len(d)}) sem D201/D205 ou com D201 abaixo do documento, em {len(por)} competência(s); '
            f'valor fora da base = soma (VL_DOC - VL_DESC - soma D201.VL_ITEM) = {c.brl(tot)}. Por competência: ' +
            '; '.join(f'{r.competencia} {c.brl(r.falta)}' for r in por.itertuples()) + '. '
            f'Pela base de cálculo (VL_DOC - VL_DESC - soma D201.VL_BC_PIS, inclui itens com CST sem base): '
            f'{c.brl(fbc.sum())} em {int((fbc > 0.01).sum())} competência(s).',
            'Conferir os CT-e do intervalo (NUM_DOC_INI..FIN) e o D190 do mês; se a receita foi tributada por outro '
            'registro (F100, D101), não há omissão.', len(ruim)))
        base_rows.append(ruim.assign(verificacao='D200 sem D201/D205'))
    return out, len(d)


def _c100(ctx, base_rows):
    con = ctx['con']
    if not c.tem(con, 'efd_contrib_c100'):
        return [], 0
    t170, t175 = c.tem(con, 'efd_contrib_c170'), c.tem(con, 'efd_contrib_c175')
    filhos = ' UNION ALL '.join(
        [f'SELECT arquivo, pai_linha FROM {v}' for v, t in (('efd_contrib_c170', t170), ('efd_contrib_c175', t175)) if t])
    filhos = filhos or 'SELECT NULL arquivo, NULL pai_linha WHERE false'
    d = c.df(con, f'''SELECT c.arquivo, c.linha, c.competencia, c.cnpj_estab, c.IND_OPER, c.COD_MOD, c.COD_SIT, c.NUM_DOC,
                             c.DT_DOC, c.VL_DOC FROM efd_contrib_c100 c
                      WHERE c.COD_SIT IN {SIT_REGULAR} AND coalesce(c.VL_DOC,0) > 0
                        AND NOT EXISTS (SELECT 1 FROM ({filhos}) f WHERE f.arquivo=c.arquivo AND f.pai_linha=c.linha)''')
    n = con.execute('SELECT count(*) FROM efd_contrib_c100').fetchone()[0]
    if d.empty:
        return [], n
    por = d.groupby(['competencia', 'IND_OPER']).VL_DOC.agg(['sum', 'count']).reset_index()
    base_rows.append(d.assign(verificacao='C100 sem C170/C175'))
    return [c.indicio('IS-C100-SEM-ITEM', 'PIS/COFINS', list(por.competencia), float(d.VL_DOC.sum()),
                      f'{len(d)} C100 regulares sem C170/C175 na EFD-Contribuições (de {n}); soma VL_DOC {c.brl(d.VL_DOC.sum())} '
                      f'(entradas {c.brl(d[d.IND_OPER == "0"].VL_DOC.sum())}, saídas {c.brl(d[d.IND_OPER == "1"].VL_DOC.sum())}).',
                      'Conferir o indicador de escrituração (C010 IND_ESCRI) e se a nota foi escriturada de forma consolidada '
                      '(C180/C190) antes de tratar como item faltante.', len(d))], n


def _d190_d200(ctx, base_rows):
    con = ctx['con']
    if not (c.tem(con, 'efd_icms_d190') and c.tem(con, 'efd_contrib_d200')):
        return []
    a = c.df(con, "SELECT competencia, sum(VL_OPR) d190 FROM efd_icms_d190 WHERE substr(CFOP,1,1) IN ('5','6','7') GROUP BY 1")
    b = c.df(con, f"SELECT competencia, sum(coalesce(VL_DOC,0)) d200 FROM efd_contrib_d200 "
                  f"WHERE coalesce(COD_SIT,'00') NOT IN {SIT_SEM_VALOR} GROUP BY 1")
    m = a.merge(b, on='competencia', how='outer').fillna(0.0)
    m['dif'] = m.d190 - m.d200
    ruim = m[(m.dif.abs() > c.TOL) & (m.dif.abs() > 0.005 * m[['d190', 'd200']].max(axis=1))].sort_values('competencia')
    if ruim.empty:
        return []
    linhas = c.df(con, "SELECT arquivo, linha, competencia, CFOP, VL_OPR FROM efd_icms_d190 WHERE substr(CFOP,1,1) IN ('5','6','7')")
    base_rows.append(linhas[linhas.competencia.isin(ruim.competencia)].assign(verificacao='D190 x D200'))
    return [c.indicio('IS-D190-D200', 'PIS/COFINS', list(ruim.competencia), float(ruim.dif.clip(lower=0).sum()),
                      f'Saídas de transporte D190 (EFD ICMS-IPI) x D200 (EFD-Contribuições) divergem em {len(ruim)} competência(s): ' +
                      '; '.join(f'{r.competencia} D190 {c.brl(r.d190)} x D200 {c.brl(r.d200)}' for r in ruim.head(12).itertuples()) +
                      '. Valor de referência = soma das diferenças positivas (D190 acima do D200).',
                      'Conferir CT-e cancelados, complementares e anulados e a data de referência (DT_REF) do D200.',
                      int(len(ruim)))]


def _periodos(ctx):
    con = ctx['con']
    if not c.tem(con, 'efd_icms_0000'):
        return [], set()
    docs_i = {}
    for v in ('efd_icms_c100', 'efd_icms_d100'):
        if c.tem(con, v):
            for comp, n in con.execute(f'SELECT competencia, count(*) FROM {v} GROUP BY 1').fetchall():
                docs_i[comp] = docs_i.get(comp, 0) + n
    comps_c = {x for (x,) in con.execute('SELECT DISTINCT competencia FROM efd_contrib_0000').fetchall()} \
        if c.tem(con, 'efd_contrib_0000') else set()
    docs_c = {}
    for v in ('efd_contrib_c100', 'efd_contrib_d100', 'efd_contrib_d200', 'efd_contrib_a100', 'efd_contrib_c180',
              'efd_contrib_f100'):
        if c.tem(con, v):
            for comp, n in con.execute(f'SELECT competencia, count(*) FROM {v} GROUP BY 1').fetchall():
                docs_c[comp] = docs_c.get(comp, 0) + n
    sem = sorted(m for m, n in docs_i.items() if n and m not in comps_c)
    zerada = sorted(m for m, n in docs_i.items() if n and m in comps_c and not docs_c.get(m))
    out = []
    if sem:
        out.append(c.indicio('IS-SEM-EFD-CONTRIB', 'PIS/COFINS', sem, None,
                             f'{len(sem)} competência(s) com documento na EFD ICMS-IPI e sem EFD-Contribuições na pasta: {", ".join(sem)}.',
                             'Conferir no ReceitaNet a entrega (ausência na pasta não prova falta de entrega) e o regime do mês.',
                             sum(docs_i[m] for m in sem)))
    if zerada:
        out.append(c.indicio('IS-EFD-CONTRIB-SEM-DOC', 'PIS/COFINS', zerada, None,
                             f'{len(zerada)} competência(s) com documento na EFD ICMS-IPI e EFD-Contribuições sem nenhum '
                             f'documento: {", ".join(zerada)}.',
                             'Conferir se a escrituração foi consolidada (F100/F550, C180) ou entregue zerada.',
                             sum(docs_i[m] for m in zerada)))
    return out, set(docs_i) | comps_c


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not (c.tem(con, 'efd_contrib_0000') or c.tem(con, 'efd_icms_0000')):
        papel['motivo'] = 'Sem EFD-Contribuições nem EFD ICMS-IPI na base.'
        return c.gravar(ctx, papel)
    rows = []
    i1, n1 = _d200(ctx, rows)
    i2, n2 = _c100(ctx, rows)
    for _v, _rot in (('efd_contrib_d200', 'D200'), ('efd_contrib_c100', 'C100')):
        if c.tem(ctx['con'], _v):
            c.universo_add(papel, c.df(ctx['con'], f'SELECT arquivo, linha, competencia FROM {_v}'), _rot)
    i3 = _d190_d200(ctx, rows)
    i4, comps = _periodos(ctx)
    papel['indicios'] = i1 + i2 + i3 + i4
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_d200', ['D200']), ('efd_contrib_d201', ['D201']),
                                        ('efd_contrib_d205', ['D205']), ('efd_contrib_c100', ['C100']),
                                        ('efd_contrib_c170', ['C170']), ('efd_contrib_c175', ['C175']),
                                        ('efd_icms_d190', ['D190']), ('efd_icms_0000', ['0000']),
                                        ('efd_contrib_0000', ['0000'])])
    papel['universo'] = {'descricao': 'D200 e C100 da EFD-Contribuições com seus filhos; D190 da EFD ICMS-IPI; '
                                      'competências das duas EFD.', 'linhas': int(n1 + n2), 'competencias': sorted(comps)}
    papel['estado'] = 'com_indicio' if papel['indicios'] else 'sem_ocorrencia'
    papel['motivo'] = (f"{len(papel['indicios'])} verificação(ões) com divergência." if papel['indicios']
                       else 'D200/D201/D205, C100/C170 e períodos das duas EFD consistentes.')
    base_df = pd.concat(rows, ignore_index=True) if rows else None
    return c.gravar(ctx, papel, base_df)
