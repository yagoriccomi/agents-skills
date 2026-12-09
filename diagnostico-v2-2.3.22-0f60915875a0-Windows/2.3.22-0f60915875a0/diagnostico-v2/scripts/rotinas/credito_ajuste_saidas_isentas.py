# -*- coding: utf-8 -*-
"""Crédito de ICMS lançado por ajuste (E111) sem o estorno proporcional às saídas isentas (29/11/2026; omissão da
caso de referência: RO020003, crédito de guias de ICMS antecipado, R$ 72.551,04, fora do estorno).

Regra geral, com os códigos por UF em `references/ajustes_icms_uf.json`:
- crédito por ajuste que se vincula a mercadorias entradas (ex.: RO020003, guia de ICMS antecipado paga) segue a
  mesma regra de estorno das saídas isentas ou não tributadas que o crédito das notas;
- por mês: estorno devido = crédito do ajuste × participação das saídas isentas e não tributadas (CST 30, 40 e 41) no
  total das saídas do C190 (CFOP 5 e 6, sem devolução e remessa);
- estorno feito = E111 com os códigos de estorno da UF + VL_ESTORNOS_CRED do E110, abatido o que já se refere ao
  crédito das notas não é separável: o indício usa só o estorno pelos códigos do ajuste; com estorno geral no mês, a
  memória mostra o valor e a conclusão fica com a frente (classe B).
Classe B: Python identifica e calcula; a vinculação da guia às mercadorias (E112, guia) confirma.
Não somar com o estorno do crédito das notas (frente de saídas isentas): são bases diferentes.
"""
from __future__ import annotations

import json

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'credito_ajuste_saidas_isentas'
PONTOS = ['ICMS_APURACAO']
FAMILIAS = ['CRED_ICMS']
TABELA = c.REFERENCES / 'ajustes_icms_uf.json'
FORA = ('201', '202', '208', '209', '210', '410', '411', '412', '413', '553', '556', '901', '902', '903', '904', '905',
        '906', '907', '908', '909', '910', '911', '912', '913', '914', '915', '916', '917', '949')


def executar(base, contexto=None, tabela=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not (c.tem(con, 'efd_icms_e111') and c.tem(con, 'efd_icms_c190')):
        papel['motivo'] = 'Sem E111 ou C190 da EFD ICMS/IPI: ajustes de crédito não verificados.'
        return c.gravar(ctx, papel)
    uf = S.uf_empresa(con)
    t = json.loads((tabela or TABELA).read_text(encoding='utf-8'))
    cods = {a['codigo']: a for a in t.get('credito_de_entrada', []) if a['uf'] == uf}
    estornos = {k for e in t.get('estorno_saidas_isentas', []) if e['uf'] == uf for k in e['codigos']}
    if not cods:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = f'UF {uf or "não identificada"} sem código de crédito por ajuste conferido em references/ajustes_icms_uf.json.'
        return c.gravar(ctx, papel)
    e = c.df(con, 'SELECT arquivo, linha, competencia, COD_AJ_APUR, VL_AJ_APUR, DESCR_COMPL_AJ FROM efd_icms_e111')
    e['COD_AJ_APUR'] = e.COD_AJ_APUR.astype(str).str.strip()
    e['VL'] = S._num(e.VL_AJ_APUR)
    cred = e[e.COD_AJ_APUR.isin(cods)]
    papel['fontes'] = c.fontes_de(ctx, [('efd_icms_e111', ['E111']), ('efd_icms_c190', ['C190']), ('efd_icms_e110', ['E110'])])
    n_univ = c.universo_add(papel, cred, 'E111 de crédito vinculado a entradas')
    if cred.empty:
        papel['estado'] = 'sem_ocorrencia'
        papel['universo'] = {'descricao': f'Nenhum E111 com {", ".join(cods)}.', 'linhas': 0, 'competencias': []}
        papel['motivo'] = 'Sem crédito por ajuste vinculado a entradas.'
        return c.gravar(ctx, papel)
    s = c.df(con, 'SELECT competencia, CST_ICMS, CFOP, VL_OPR FROM efd_icms_c190')
    s['CFOP'] = s.CFOP.astype(str).str.strip()
    s['CST'] = s.CST_ICMS.astype(str).str.strip().str[-2:]
    s['VL'] = S._num(s.VL_OPR)
    s = s[s.CFOP.str[0].isin(['5', '6']) & ~s.CFOP.str[-3:].isin(FORA)]
    tot = s.groupby('competencia').VL.sum()
    ise = s[s.CST.isin(['30', '40', '41'])].groupby('competencia').VL.sum()
    fator = (ise / tot).fillna(0.0)
    feito = e[e.COD_AJ_APUR.isin(estornos)].groupby('competencia').VL.sum()
    geral = {}
    if c.tem(con, 'efd_icms_e110'):
        g = c.df(con, 'SELECT competencia, VL_ESTORNOS_CRED FROM efd_icms_e110')
        geral = S._num(g.VL_ESTORNOS_CRED).groupby(g.competencia).sum().to_dict()
    cm = cred.groupby('competencia').VL.sum()
    linhas = []
    for comp, v in cm.items():
        f = float(fator.get(comp, 0.0))
        devido = v * f
        falta = devido - float(feito.get(comp, 0.0))
        if falta > c.TOL:
            linhas.append({'competencia': comp, 'credito_ajuste': round(v, 2), 'fator_isentas': round(f, 6),
                           'estorno_devido': round(devido, 2), 'estorno_por_codigo': round(float(feito.get(comp, 0.0)), 2),
                           'estorno_geral_E110': round(float(geral.get(comp, 0.0)), 2), 'falta': round(falta, 2)})
    papel['universo'] = {'descricao': f'{len(cred)} E111 de crédito por ajuste ({", ".join(cods)}) em {cm.size} mês(es); '
                                      'fator de saídas isentas e não tributadas pelo C190.',
                         'linhas': int(n_univ), 'competencias': sorted(cm.index)}
    if not linhas:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Crédito por ajuste estornado na proporção das saídas isentas (ou sem saída isenta).'
        return c.gravar(ctx, papel)
    d = pd.DataFrame(linhas)
    total = float(d.falta.sum())
    com_geral = int((d.estorno_geral_E110 > 0).sum())
    ind = c.indicio('ICMS-CREDITO-AJUSTE-SEM-ESTORNO', 'ICMS', d.competencia, total,
                    f'Crédito por ajuste {", ".join(cods)} ({next(iter(cods.values()))["descricao"]}) de {c.brl(d.credito_ajuste.sum())} '
                    f'em {len(d)} mês(es), sem estorno na proporção das saídas isentas e não tributadas: {c.brl(total)}. '
                    + (f'Em {com_geral} mês(es) há estorno geral no E110: conferir se ele já inclui o ajuste. ' if com_geral else '')
                    + t.get('fundamento_estorno', {}).get(uf, ''),
                    'Conferir no E112 as guias e as mercadorias a que se referem; mercadoria de saída tributada mantém o crédito. '
                    'Não somar com o estorno do crédito das notas.', len(cred))
    ind.update(categoria='B', regra=next(iter(cods)))
    papel['indicios'] = [ind]
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'Crédito por ajuste sem estorno proporcional às saídas isentas em {len(d)} mês(es).'
    base_l = cred.merge(d, on='competencia', how='inner')[['arquivo', 'linha', 'competencia', 'COD_AJ_APUR', 'VL', 'DESCR_COMPL_AJ',
                                                            'fator_isentas', 'estorno_devido', 'estorno_por_codigo',
                                                            'estorno_geral_E110', 'falta']]
    return c.gravar(ctx, papel, base_l)
