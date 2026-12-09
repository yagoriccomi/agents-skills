# -*- coding: utf-8 -*-
"""Base do crédito de PIS/COFINS nas compras (C170 da EFD-Contribuições), conferida nos dois sentidos.

Por que existe (homologação de 24/11/2026, caso de referência): a análise viu "crédito indevido negativo em todos os meses"
desde 05/2023 e concluiu só que não havia risco. O lado negativo era oportunidade: a base ficava abaixo de
(item − desconto − ICMS) em 3,15% ou 6,10% do item, assinatura de IPI de 3,25% ou 6,5% embutido no valor do item e
excluído da base.

Por linha de compra (C100 de entrada, CST 50–56, CFOP 1xxx/2xxx de aquisição): base esperada = VL_ITEM − VL_DESC,
menos o VL_ICMS a partir de 05/2023 (Lei 14.592/2023). Separa: ICMS excluído antes de 05/2023; exclusão além do ICMS
(com a razão sobre o item, para reconhecer IPI embutido); IPI destacado fora da base; base acima do esperado (risco).
Não decide o mérito: frete, seguro e IPI não recuperável podem integrar o custo; o analista confere no XML.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'base_credito'
PONTOS = ['010_PRE', '010_POS', '010_IND']
FAMILIAS = ['CRED_PISCOFINS_NC']
CFOP_COMPRA = ('101', '102', '116', '117', '118', '120', '121', '122', '401', '403')
VIGENCIA_ICMS = '2023-05'
TOL_LINHA = 0.50
TOL_TOTAL = 1000.0
IPI_COMUNS = (0.0195, 0.026, 0.0325, 0.039, 0.0455, 0.05, 0.065, 0.0975, 0.10, 0.13, 0.15)

SQL = f"""
SELECT i.arquivo, i.linha, i.competencia, i.CFOP cfop, i.CST_COFINS cst, coalesce(i.VL_ITEM, 0) item,
       coalesce(i.VL_DESC, 0) descto, coalesce(i.VL_ICMS, 0) icms, coalesce(i.VL_IPI, 0) ipi,
       coalesce(i.VL_BC_COFINS, 0) bc, coalesce(i.ALIQ_PIS, 0) a_p, coalesce(i.ALIQ_COFINS, 0) a_c,
       n.NUM_DOC num_doc, n.COD_PART cod_part
FROM efd_contrib_c170 i JOIN efd_contrib_c100 n ON n.arquivo = i.arquivo AND n.linha = i.pai_linha
WHERE n.IND_OPER = '0' AND i.CST_COFINS BETWEEN '50' AND '56'
  AND substr(i.CFOP, 1, 1) IN ('1', '2') AND substr(i.CFOP, 2, 3) IN {CFOP_COMPRA}
"""


def _assinatura(r):
    for a in IPI_COMUNS:
        if abs(r - a / (1 + a)) < 0.0008:
            return f'IPI {a * 100:.2f}%'.replace('.', ',')
    return None


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_contrib_c170', 'efd_contrib_c100'):
        papel['motivo'] = 'Sem C100/C170 na EFD-Contribuições da base.'
        return c.gravar(ctx, papel)
    d = c.df(con, SQL)
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_c170', ['C170']), ('efd_contrib_c100', ['C100'])])
    n = c.universo_add(papel, d, 'c170_compra')
    papel['universo'] = {'descricao': 'Itens de compra com crédito (CST 50–56, CFOP de aquisição) da EFD-Contribuições.',
                         'linhas': n, 'competencias': sorted(set(d.competencia)) if n else []}
    if not n:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Nenhum item de compra com crédito na EFD-Contribuições.'
        return c.gravar(ctx, papel)
    pos = d.competencia >= VIGENCIA_ICMS
    d['esperada'] = d.item - d.descto - d.icms.where(pos, 0.0)
    dif = d.bc - d.esperada
    deficit = (-dif).where(dif < -TOL_LINHA, 0.0)
    d['icms_antes_0523'] = deficit.clip(upper=d.icms).where(~pos, 0.0)
    d['exclusao_alem_icms'] = (deficit - d.icms_antes_0523).round(2)
    d['excesso'] = dif.where(dif > TOL_LINHA, 0.0)
    d['ipi_fora_da_base'] = d.ipi.where((d.ipi > 0) & (d.bc < d.esperada + d.ipi - TOL_LINHA), 0.0) \
        .clip(upper=(d.esperada + d.ipi - d.bc).clip(lower=0))
    d['aliquota'] = ((d.a_p + d.a_c) / 100).where((d.a_p > 0) & (d.a_c > 0), 0.0925)
    d['razao_item'] = (d.exclusao_alem_icms / d.item.where(d.item > 0)).round(4)
    comps = ('icms_antes_0523', 'exclusao_alem_icms', 'ipi_fora_da_base', 'excesso')
    indicios = []

    def soma(col):
        x = d[d[col] > 0]
        return x, float(x[col].sum()), float((x[col] * x.aliquota).sum())

    x, b, v = soma('icms_antes_0523')
    if b > TOL_TOTAL:
        indicios.append(c.indicio(
            'BC-ICMS-ANTES-0523', 'PIS/COFINS', list(x.competencia), v,
            f'{len(x)} item(ns) de compra antes de 05/2023 com o ICMS tirado da base do crédito: base {c.brl(b)}, crédito '
            f'{c.brl(v)} (alíquota da própria linha).',
            'Antes da Lei 14.592/2023 (vigência 01/05/2023) o ICMS da aquisição integra a base; conferir o corte de 5 anos '
            'e se o crédito já não foi recuperado por extemporâneo.', len(x)))
    x, b, v = soma('exclusao_alem_icms')
    if b > TOL_TOTAL:
        r = x.razao_item.round(3).value_counts().head(3)
        sig = x.razao_item.map(lambda z: _assinatura(z) if pd.notna(z) else None)
        por_sig = x.assign(sig=sig).dropna(subset=['sig']).groupby('sig').exclusao_alem_icms.agg(['count', 'sum'])
        txt_sig = ('; assinatura de IPI embutido no item (razão = a/(1+a)): ' + ', '.join(
            f'{k} em {int(s["count"])} linha(s), {c.brl(s["sum"])}' for k, s in por_sig.iterrows())) if len(por_sig) else ''
        indicios.append(c.indicio(
            'BC-EXCLUSAO-ALEM-ICMS', 'PIS/COFINS', list(x.competencia), v,
            f'{len(x)} item(ns) de compra com a base abaixo de item − desconto − ICMS (desde 05/2023) ou além do ICMS (antes): '
            f'base excluída {c.brl(b)}, crédito {c.brl(v)}. Razões mais comuns sobre o item: ' +
            ', '.join(f'{k:.1%} ({int(q)} linhas)' for k, q in r.items()) + f'{txt_sig}.',
            'Conferir no XML o que ficou fora da base: IPI não recuperável e frete pago pelo adquirente integram o custo de '
            'aquisição; desconto incondicional e ICMS (desde 05/2023) não. Sem o XML, a classe é estimada.', len(x)))
    x, b, v = soma('ipi_fora_da_base')
    if b > TOL_TOTAL:
        indicios.append(c.indicio(
            'BC-IPI-FORA-DA-BASE', 'PIS/COFINS', list(x.competencia), v,
            f'{len(x)} item(ns) com IPI destacado ({c.brl(b)}) fora da base do crédito: crédito {c.brl(v)}.',
            'IPI não recuperável (comércio, sem saída tributada pelo IPI) integra o custo; recuperável não. Conferir o '
            'enquadramento antes de registrar.', len(x)))
    x, b, v = soma('excesso')
    if b > TOL_TOTAL:
        indicios.append(c.indicio(
            'BC-EXCESSO', 'PIS/COFINS', list(x.competencia), v,
            f'{len(x)} item(ns) com base acima de item − desconto − ICMS (desde 05/2023) ou acima de item − desconto (antes): '
            f'excesso {c.brl(b)}, crédito {c.brl(v)}.',
            'Frete, seguro e IPI não recuperável cobrados na nota podem integrar a base legitimamente; conferir no XML '
            'antes de registrar como risco.', len(x)))
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) na base do crédito das compras.' if indicios else
                       'Base do crédito das compras coerente com item − desconto − ICMS.')
    linhas = d[(d[list(comps)] > 0).any(axis=1)].drop(columns=['a_p', 'a_c'])
    return c.gravar(ctx, papel, linhas if indicios else None)
