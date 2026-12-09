# -*- coding: utf-8 -*-
"""Crédito de PIS/COFINS vedado ao cerealista sobre entradas vinculadas às vendas com suspensão (29/11/2026; omissão da
caso de referência: crédito sobre sacaria de milho e quirera, R$ 25.214,49).

Fundamento: Lei 10.925/2004, art. 8º, § 4º, II (vedado ao cerealista o crédito em relação às receitas de vendas efetuadas
com suspensão); IN RFB 2.121/2022, art. 564 e art. 576. Vigência: até 31/12/2026 (LC 214/2025 revoga os arts. 8º a 9º-A).

Aplicabilidade (verificada antes de ler as entradas): a empresa vende com CST 09 produtos de cerealista (10.01 a 10.08,
exceto 1006.20 e 1006.30, e 1801.00.00). Nas entradas da EFD-Contribuições com crédito (CST 50 a 56):
- mercadoria do mesmo NCM (4 dígitos) dos produtos vendidos com suspensão -> classe A (crédito vinculado à revenda
  suspensa);
- embalagem (sacaria, NCM 6305 e 3923) cuja descrição cita o produto vendido com suspensão -> classe B (vínculo pela
  descrição).
Os créditos comuns (rateio pela receita) são da rotina rateio_0111: não somar.
Valor: crédito de PIS e COFINS das linhas (VL_PIS + VL_COFINS do C170 de entrada).
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'cerealista_credito_vedado'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO']
FAMILIAS = ['CRED_PISCOFINS_NC']
CEREAIS = ('1001', '1002', '1003', '1004', '1005', '1006', '1007', '1008', '1801')
NOMES = {'1001': 'TRIGO', '1002': 'CENTEIO', '1003': 'CEVADA', '1004': 'AVEIA', '1005': 'MILHO', '1006': 'ARROZ',
         '1007': 'SORGO', '1008': 'MILHETO', '1801': 'CACAU'}


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not (c.tem(con, 'efd_contrib_c170') and c.tem(con, 'efd_contrib_0200')):
        papel['motivo'] = 'Sem C170/0200 da EFD-Contribuições.'
        return c.gravar(ctx, papel)
    vend = S.itens_saida(con, "lpad(trim(CAST(i.CST_PIS AS VARCHAR)), 2, '0') = '09'")
    vend = vend[vend.NCM.str.startswith(CEREAIS) & ~vend.NCM.str.startswith(('100620', '100630'))] if vend is not None else None
    if vend is None or vend.empty:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Sem venda de produto de cerealista com suspensão (CST 09): vedação do art. 8º, § 4º, II, não se aplica.'
        return c.gravar(ctx, papel)
    familias = sorted(set(vend.NCM.str[:4]))
    nomes = [NOMES[f] for f in familias if f in NOMES]
    e = c.df(con, 'SELECT i.arquivo, i.linha, i.competencia, i.COD_ITEM, i.DESCR_COMPL, trim(CAST(i.CFOP AS VARCHAR)) AS CFOP, '
                  'i.CST_PIS, i.VL_ITEM, i.VL_PIS, i.VL_COFINS, d.NUM_DOC FROM efd_contrib_c170 i JOIN efd_contrib_c100 d '
                  'ON d.arquivo = i.arquivo AND d.linha = i.pai_linha '
                  "WHERE trim(CAST(d.IND_OPER AS VARCHAR)) = '0' "
                  "AND lpad(trim(CAST(i.CST_PIS AS VARCHAR)), 2, '0') BETWEEN '50' AND '56'")
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_c170', ['C170']), ('efd_contrib_c100', ['C100']), ('efd_contrib_0200', ['0200'])])
    e = e.merge(S._campos_0200(con, 'efd_contrib_0200'), on=['arquivo', 'COD_ITEM'], how='left')
    e['NCM'] = e.NCM.fillna('').astype(str).str.replace('.', '', regex=False)
    e['DESCR'] = (e.DESCR_ITEM.fillna('').astype(str) + ' ' + e.DESCR_COMPL.fillna('').astype(str)).map(c.sem_acento)
    e['credito'] = S._num(e.VL_PIS) + S._num(e.VL_COFINS)
    n_univ = c.universo_add(papel, e, 'entradas com crédito CST 50-56')
    revenda = e[e.NCM.str[:4].isin(familias) & (e.credito > 0)]
    rx = '|'.join(nomes) if nomes else '^$'
    embal = e[e.NCM.str.startswith(('6305', '3923')) & e.DESCR.str.contains(rx, regex=True) & (e.credito > 0)]
    papel['universo'] = {'descricao': f'{len(e)} entrada(s) com crédito; produtos vendidos com suspensão: {", ".join(familias)}.',
                         'linhas': int(n_univ), 'competencias': sorted(set(e.competencia))}
    indicios, linhas = [], []
    for sel, id_, cat, txt in ((revenda, 'CEREALISTA-CREDITO-MERCADORIA-SUSPENSA', 'A',
                                'crédito na entrada de mercadoria do mesmo NCM dos produtos vendidos com suspensão'),
                               (embal, 'CEREALISTA-CREDITO-EMBALAGEM-DO-PRODUTO-SUSPENSO', 'B',
                                'crédito na embalagem (sacaria) descrita com o produto vendido com suspensão')):
        if sel.empty or sel.credito.sum() <= c.TOL:
            continue
        ind = c.indicio(id_, 'PIS/COFINS', sel.competencia, float(sel.credito.sum()),
                        f'{len(sel)} entrada(s): {txt}: {c.brl(sel.credito.sum())} de PIS e COFINS. '
                        'Lei 10.925/2004, art. 8º, § 4º, II; IN RFB 2.121/2022, art. 564.',
                        'Conferir a destinação (mercadoria ou embalagem usada em venda tributada mantém o crédito); vedado, '
                        'estornar o crédito na EFD-Contribuições. Não somar com o rateio dos créditos comuns.', len(sel))
        ind.update(categoria=cat, regra='L10925-A8-P4-II')
        indicios.append(ind)
        linhas.append(sel.assign(verificacao=id_, categoria=cat))
    if not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Sem crédito em entrada vinculada aos produtos vendidos com suspensão.'
        return c.gravar(ctx, papel)
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(indicios)} indício(s) de crédito vedado ao cerealista.'
    base_l = pd.concat(linhas, ignore_index=True)[['arquivo', 'linha', 'competencia', 'NUM_DOC', 'NCM', 'DESCR', 'CFOP', 'CST_PIS',
                                                    'VL_ITEM', 'credito', 'verificacao', 'categoria']]
    return c.gravar(ctx, papel, base_l)
