# -*- coding: utf-8 -*-
"""IT12 · Rateio proporcional (0111) × receita efetiva por CST/CFOP.

Receita efetiva das saídas da EFD-Contribuições (C170 de C100 de saída, C175, C181, A170 de A100 de saída, D201, F100
de receita): CST 01–05 = tributada; 04/06/07/09 = não tributada; CFOP 7xxx = exportação; CST 08 no mercado interno fica
em separado (sem incidência: pode não ser receita); CST 49/99 e CFOP de transferência, devolução, remessa e retorno
não são receita. A fração tributada do 0111 é comparada com a efetiva; o efeito estimado nos créditos comuns
(M105/M505 CST 53–56/63–66) = base × Δfração × alíquota.
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c

ROTINA = 'rateio_0111'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO', '011_CFOP', '011_TRIB', 'BASE_DIVERGENTE']
FAMILIAS = ['CRED_PISCOFINS_NC']
TRIB, NT = ('01', '02', '03', '05'), ('04', '06', '07', '09')
CFOP_NAO_RECEITA = re.compile(r'^[1-7](15[0-9]|20[0-9]|21[0-9]|41[0-3]|50[34]|55[0-7]|66[0-6]|9[0-4][0-9])$')
CST_COMUM = ('53', '54', '55', '56', '63', '64', '65', '66')
ALIQ = {'PIS': 1.65, 'COFINS': 7.6}
LIMIAR = 0.005   # 0,5 ponto percentual de diferença na fração tributada


def _saidas(con):
    q = []
    if c.tem(con, 'efd_contrib_c170', 'efd_contrib_c100'):
        q.append("""SELECT i.arquivo, i.linha, i.competencia, 'C170' registro, i.CST_PIS cst, i.CFOP cfop,
                    coalesce(i.VL_ITEM,0)-coalesce(i.VL_DESC,0) vl FROM efd_contrib_c170 i JOIN efd_contrib_c100 n
                    ON n.arquivo=i.arquivo AND n.linha=i.pai_linha
                    WHERE n.IND_OPER='1' AND coalesce(n.COD_SIT,'00') NOT IN ('02','03','04','05')""")
    if c.tem(con, 'efd_contrib_c175'):
        q.append("SELECT arquivo, linha, competencia, 'C175', CST_PIS, CFOP, coalesce(VL_OPR,0)-coalesce(VL_DESC,0) "
                 "FROM efd_contrib_c175 WHERE substr(CFOP,1,1) IN ('5','6','7')")
    if c.tem(con, 'efd_contrib_c181'):
        cols = {x[0].lower() for x in con.execute('describe efd_contrib_c181').fetchall()}
        ausentes = {'arquivo','linha','competencia','cst_pis','cfop','vl_item','vl_desc'} - cols
        if ausentes:
            raise ValueError('C181 sem campos necessários: ' + ', '.join(sorted(ausentes)))
        q.append("SELECT arquivo, linha, competencia, 'C181', CST_PIS, CFOP, VL_ITEM-coalesce(VL_DESC,0) "
                 "FROM efd_contrib_c181")
    if c.tem(con, 'efd_contrib_a170', 'efd_contrib_a100'):
        q.append("""SELECT i.arquivo, i.linha, i.competencia, 'A170', i.CST_PIS, NULL, coalesce(i.VL_ITEM,0)-coalesce(i.VL_DESC,0)
                    FROM efd_contrib_a170 i JOIN efd_contrib_a100 n ON n.arquivo=i.arquivo AND n.linha=i.pai_linha
                    WHERE n.IND_OPER='1' AND coalesce(n.COD_SIT,'00') NOT IN ('02','03','04','05')""")
    if c.tem(con, 'efd_contrib_d201', 'efd_contrib_d200'):
        q.append("""SELECT i.arquivo, i.linha, i.competencia, 'D201', i.CST_PIS, n.CFOP, coalesce(i.VL_ITEM,0)
                    FROM efd_contrib_d201 i JOIN efd_contrib_d200 n ON n.arquivo=i.arquivo AND n.linha=i.pai_linha""")
    if c.tem(con, 'efd_contrib_f100'):
        q.append("SELECT arquivo, linha, competencia, 'F100', CST_PIS, NULL, coalesce(VL_OPER,0) FROM efd_contrib_f100 "
                 "WHERE IND_OPER IN ('1','2')")
    if not q:
        return pd.DataFrame(columns=['arquivo', 'linha', 'competencia', 'registro', 'cst', 'cfop', 'vl'])
    return c.df(con, "SELECT * FROM (" + " UNION ALL ".join(q) +
                ") AS saidas(arquivo,linha,competencia,registro,cst,cfop,vl)")


def _conferir_consolidado(con, s, r0):
    """C181 é filho de C180 por item consolidado. C185 confirma a receita, nunca a adiciona."""
    meses = set(s.loc[s.registro == 'C181', 'competencia'])
    falhas, memoria = {}, []
    if not meses:
        return falhas, memoria
    chave = ['arquivo', 'competencia', 'cnpj_estab', 'pai_linha']
    def ler(reg, campos):
        nome = 'efd_contrib_' + reg
        if not c.tem(con, nome):
            return None
        cols = {str(x[0]).lower() for x in con.execute('describe ' + nome).fetchall()}
        if not set(campos.lower().split(',')) <= cols:
            return None
        return c.df(con, 'SELECT ' + campos + ' FROM ' + nome).rename(columns=str.lower)
    pai = ler('c180', 'arquivo,competencia,cnpj_estab,linha,cod_item,vl_tot_item')
    comum = ','.join(chave) + ',linha,cfop,vl_item,vl_desc,'
    pis, cof = ler('c181', comum+'cst_pis'), ler('c185', comum+'cst_cofins')
    if any(x is None for x in (pai, pis, cof)):
        return dict.fromkeys(sorted(meses), 'Faltam C180/C181/C185 ou campos de vínculo, CST e valor.'), []
    pai = pai.rename(columns={'linha': 'pai_linha'})
    def normalizar(x, trib):
        x = x.rename(columns={'cst_'+trib: 'cst'}).copy()
        for col in ('vl_item', 'vl_desc'):
            if col == 'vl_desc':
                x[col] = x[col].fillna(0)
            x[col] = (x[col] * 100).round().astype('Int64')
        return x
    pis, cof = normalizar(pis, 'pis'), normalizar(cof, 'cofins')
    for mes in sorted(meses):
        a, b, h = (x[x.competencia == mes] for x in (pis, cof, pai))
        if mes in set(s.loc[s.registro == 'C170', 'competencia']):
            falhas[mes] = 'C170 e C181 simultâneos sem segregação comprovada.'
            continue
        if (a.isna().any().any() or b.isna().any().any() or h.isna().any().any()
                or h.duplicated(chave).any() or a.duplicated(['arquivo','linha']).any()
                or not a.cfop.astype(str).str.fullmatch(r'[567][0-9]{3}').all()
                or not a.cst.isin((*TRIB, *NT, '08', '49', '99')).all()
                or (a.vl_item < a.vl_desc).any() or (a.vl_desc < 0).any()):
            falhas[mes] = 'Vínculo, CFOP, CST, valor ou desconto inconclusivo no consolidado.'
            continue
        def lados(x):
            return x.groupby(chave+['cfop','cst'])[['vl_item','vl_desc']].sum().sort_index()
        bruto = a.groupby(chave).vl_item.sum().sort_index()
        origem = (h.set_index(chave).vl_tot_item*100).round().astype('Int64').sort_index()
        if not bruto.equals(origem) or not lados(a).equals(lados(b)):
            falhas[mes] = 'C180 × C181 bruto ou C181 × C185 por item, CFOP e CST não conciliados.'
            continue
        efetiva = s[(s.competencia == mes) & s.classe.isin(['trib_mi','nt_mi','exportacao'])].vl.sum()
        declarado = r0.loc[mes,'total'] if mes in r0.index else None
        outros = sorted(set(s.loc[(s.competencia == mes) & s.classe.isin(['outros','cst08_mi']), 'registro']))
        memoria.append(dict(competencia=mes, naturezas_a_conferir=outros, linhas=len(a), bruto_c181=round(float(a.vl_item.sum())/100,2),
                            desconto_c181=round(float(a.vl_desc.sum())/100,2), receita_comparavel=round(float(efetiva),2),
                            total_0111=float(declarado) if pd.notna(declarado) else None))
        if not pd.notna(declarado) or declarado <= 0:
            falhas[mes] = 'Sem denominador 0111 positivo. Confirmar método e vinculação dos créditos.'
        elif s.loc[s.competencia == mes, 'classe'].isin(['outros','cst08_mi']).any():
            falhas[mes] = 'Natureza da receita pendente por CST não classificado ou 08 interno.'
        elif abs(efetiva-declarado) > 0.005 or r0.loc[mes,'cum'] or not pd.notna(r0.loc[mes,'trib']):
            falhas[mes] = 'Conciliar descontos, demais receitas e segregação do denominador do 0111.'
        elif any(not c.tem(con, tabela) or not con.execute(
                f'SELECT 1 FROM {tabela} WHERE competencia=? AND VL_BC_{tributo}_TOT IS NOT NULL LIMIT 1',
                [mes]).fetchone() for tabela, tributo in (('efd_contrib_m105','PIS'), ('efd_contrib_m505','COFINS'))):
            falhas[mes] = 'Faltam bases de crédito M105/M505 na competência.'
    return falhas, memoria


def classe(cst, cfop):
    cfop = '' if pd.isna(cfop) else str(cfop)
    if pd.isna(cst):
        return 'outros'
    if cst in ('49', '99') or (cfop and CFOP_NAO_RECEITA.match(cfop)):
        return 'nao_receita'
    exp = cfop.startswith('7')
    if cst in TRIB:
        return 'exportacao' if exp else 'trib_mi'
    if cst in NT:
        return 'exportacao' if exp else 'nt_mi'
    if cst == '08':
        return 'exportacao' if exp else 'cst08_mi'
    return 'outros'


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_contrib_0000'):
        papel['motivo'] = 'Sem EFD-Contribuições na base.'
        return c.gravar(ctx, papel)
    if c.tem(con, 'efd_contrib_0111'):
        r0 = c.df(con, 'SELECT competencia, sum(REC_BRU_NCUM_TRIB_MI) trib, sum(REC_BRU_NCUM_NT_MI) nt, '
                       'sum(REC_BRU_NCUM_EXP) exp, sum(REC_BRU_CUM) cum, sum(REC_BRU_TOTAL) total, min(arquivo) arquivo, '
                       'min(linha) linha FROM efd_contrib_0111 GROUP BY 1').set_index('competencia')
    else:
        # 2.3.16: sem 0111 nenhum, os meses ainda passam pela conferência de apropriação abaixo (RT-SEM-0111)
        r0 = pd.DataFrame(columns=['trib', 'nt', 'exp', 'cum', 'total', 'arquivo', 'linha'])
    try:
        s = _saidas(con)
    except ValueError as erro:
        papel['motivo'] = str(erro)
        return c.gravar(ctx, papel)
    s['classe'] = [classe(a, b) for a, b in zip(s.cst, s.cfop)]
    falhas, memoria = _conferir_consolidado(con, s, r0)
    papel['consolidacao'] = {'criterio': 'C180 por arquivo/estabelecimento/competência/linha pai × soma bruta C181; '
                              'C185 por CFOP/CST confere bruto e descontos. Receita = VL_ITEM - VL_DESC, uma vez.',
                              'meses': memoria, 'limitacoes': falhas}
    validas = s[~s.competencia.isin(falhas)]
    efe = validas.pivot_table(index='competencia', columns='classe', values='vl', aggfunc='sum', fill_value=0.0)
    for k in ('trib_mi', 'nt_mi', 'exportacao', 'cst08_mi', 'nao_receita', 'outros'):
        if k not in efe:
            efe[k] = 0.0
    comum = pd.DataFrame()
    for trib, v in (('PIS', 'efd_contrib_m105'), ('COFINS', 'efd_contrib_m505')):
        if c.tem(con, v):
            x = c.df(con, f'SELECT competencia, sum(VL_BC_{trib}_TOT) b FROM {v} WHERE CST_{trib} IN {CST_COMUM} GROUP BY 1')
            comum[trib] = x.set_index('competencia').b
    linhas, rows = [], []
    for comp, r in r0.iterrows():
        if not r.total:
            continue
        e = efe.loc[comp] if comp in efe.index else None
        f0 = r.trib / r.total
        if e is None:
            continue
        rec = e.trib_mi + e.nt_mi + e.exportacao
        rec08 = rec + e.cst08_mi
        if rec <= 0:
            continue
        fe = e.trib_mi / rec
        fe08 = e.trib_mi / rec08 if rec08 else fe
        dfr = fe - f0
        bp = float(comum.get('PIS', pd.Series(dtype=float)).get(comp, 0) or 0)
        bc = float(comum.get('COFINS', pd.Series(dtype=float)).get(comp, 0) or 0)
        efeito = bp * dfr * ALIQ['PIS'] / 100 + bc * dfr * ALIQ['COFINS'] / 100
        rows.append({'competencia': comp, 'arquivo': r.arquivo, 'linha': int(r.linha), 'rec_0111_trib': r.trib,
                     'rec_0111_total': r.total, 'fracao_0111': round(f0, 6), 'rec_efetiva_trib': e.trib_mi,
                     'rec_efetiva_nt': e.nt_mi, 'rec_efetiva_exp': e.exportacao, 'cst08_mi': e.cst08_mi,
                     'nao_receita': e.nao_receita, 'fracao_efetiva': round(fe, 6), 'fracao_efetiva_com_cst08': round(fe08, 6),
                     'delta': round(dfr, 6), 'base_comum_pis': bp, 'base_comum_cofins': bc, 'efeito_estimado': round(efeito, 2)})
        if abs(dfr) >= LIMIAR or e.cst08_mi > c.TOL:
            linhas.append(comp)
    t = pd.DataFrame(rows)
    indicios = []
    # 2.3.16 (caso de referência, conferência independente): sem 0111 (ou zerado) de 02/2025 a 09/2026, todo o crédito foi
    # lançado como vinculado só à receita tributada (CST 50) com 50% a 93% da receita não tributada ou de exportação;
    # a rotina só olhava as competências com 0111 e não viu R$ 1,09 mi de saldo que passaria a ressarcível.
    so50 = pd.DataFrame()
    for trib, v in (('PIS', 'efd_contrib_m105'), ('COFINS', 'efd_contrib_m505')):
        if c.tem(con, v):
            x = c.df(con, f"SELECT competencia, sum(VL_BC_{trib}_TOT) b FROM {v} WHERE CST_{trib} = '50' GROUP BY 1")
            so50[trib] = x.set_index('competencia').b
    sem0111, tab_sem = [], pd.DataFrame()
    com0111 = {k for k, r in r0.iterrows() if r.total}
    for comp, e in efe.iterrows():
        if comp in com0111:
            continue
        rec = e.trib_mi + e.nt_mi + e.exportacao
        fora = e.nt_mi + e.exportacao
        bp = float(so50.get('PIS', pd.Series(dtype=float)).get(comp, 0) or 0)
        bc = float(so50.get('COFINS', pd.Series(dtype=float)).get(comp, 0) or 0)
        if rec <= 0 or fora / rec < 0.10 or (bp + bc) <= 0:
            continue
        efeito = (bp * ALIQ['PIS'] + bc * ALIQ['COFINS']) / 100 * fora / rec
        sem0111.append({'competencia': comp, 'rec_trib': e.trib_mi, 'rec_nt': e.nt_mi, 'rec_exp': e.exportacao,
                        'fracao_fora': round(fora / rec, 6), 'base_cst50_pis': bp, 'base_cst50_cofins': bc,
                        'efeito_estimado': round(efeito, 2)})
    if sem0111:
        u = pd.DataFrame(sem0111)
        linhas += list(u.competencia)
        tab_sem = u.assign(sem_0111=True)
        indicios.append(c.indicio(
            'RT-SEM-0111', 'PIS/COFINS', list(u.competencia), float(u.efeito_estimado.sum()),
            f'{len(u)} competência(s) sem 0111 (ou zerado) com crédito todo em CST 50 (vinculado só à receita tributada) e '
            f'receita não tributada ou de exportação relevante (ex.: ' +
            '; '.join(f'{r.competencia} {r.fracao_fora:.0%} fora da tributada' for r in u.head(6).itertuples()) +
            f'). Parcela do crédito que seria vinculada à receita não tributada e de exportação (ressarcível) = '
            f'{c.brl(u.efeito_estimado.sum())}.',
            'Confirmar o método de apropriação do crédito comum (direta ou rateio proporcional) e, se rateio, recompor o '
            '0111 e o CST dos créditos; a parte vinculada à exportação e às vendas com suspensão vai ao saldo ressarcível.',
            len(u)))
    if len(t):
        sel = t[t.competencia.isin(linhas)]
        sub = sel[(sel.delta.abs() >= LIMIAR) & ((sel.base_comum_pis + sel.base_comum_cofins) > 0)]
        if len(sub):
            indicios.append(c.indicio(
                'RT-FRACAO', 'PIS/COFINS', list(sub.competencia), float(sub.efeito_estimado.sum()),
                f'Fração tributada do 0111 difere da receita efetiva (sem CST 49/99, transferências, devoluções e remessas; '
                f'CST 08 do mercado interno fora) em {len(sub)} competência(s) (≥ {LIMIAR:.1%}). Ex.: ' +
                '; '.join(f'{r.competencia} 0111 {r.fracao_0111:.2%} x efetiva {r.fracao_efetiva:.2%}'
                          for r in sub.head(8).itertuples()) +
                f'. Efeito estimado nos créditos comuns (M105/M505 CST 53–56/63–66 × Δ × 1,65%/7,6%) = '
                f'{c.brl(sub.efeito_estimado.sum())} (positivo = crédito a menor; negativo = crédito a maior).',
                'Recompor o 0111 mês a mês pelas receitas que de fato compõem a receita bruta (CFOP e CST) e conferir '
                'operações de industrialização por encomenda, revenda e não receita antes de quantificar.', len(sub)))
        c08 = sel[sel.cst08_mi > c.TOL]
        if len(c08):
            indicios.append(c.indicio(
                'RT-CST08', 'PIS/COFINS', list(c08.competencia), float(c08.cst08_mi.sum()),
                f'Saídas CST 08 no mercado interno ({c.brl(c08.cst08_mi.sum())} em {len(c08)} competência(s)) entram no '
                f'rateio como receita não tributada; podem não ser receita (remessa, bonificação, transferência).',
                'Classificar as operações CST 08 por CFOP e natureza antes de mantê-las no denominador do rateio.', len(c08)))
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_0111', ['0111']), ('efd_contrib_c170', ['C170']),
                                        ('efd_contrib_c180', ['C180']), ('efd_contrib_c185', ['C185']), ('efd_contrib_c175', ['C175']), ('efd_contrib_c181', ['C181']),
                                        ('efd_contrib_a170', ['A170']), ('efd_contrib_d201', ['D201']),
                                        ('efd_contrib_f100', ['F100']), ('efd_contrib_m105', ['M105']),
                                        ('efd_contrib_m505', ['M505'])])
    papel['universo'] = {'descricao': f'{len(r0)} competência(s) com 0111; {len(s)} linhas de saída classificadas por CST/CFOP.',
                         'linhas': sum(c.universo_add(papel, grupo, reg) for reg, grupo in s.groupby('registro')), 'competencias': sorted(set(r0.index) | set(s.competencia))}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) no rateio proporcional.' if indicios
                       else 'Fração do 0111 compatível com a receita efetiva.')
    if falhas or efe.empty:
        if not indicios:
            papel['estado'] = 'sem_fonte'
        papel['motivo'] = ('Confronto limitado. ' + '; '.join(sorted(set(falhas.values())))
                           if falhas else 'Sem saídas suficientes para o confronto.')
    base_df = s[s.competencia.isin(linhas)] if indicios else None
    return c.gravar(ctx, papel, base_df, {'Comparativo': pd.concat([t, tab_sem], ignore_index=True)})
