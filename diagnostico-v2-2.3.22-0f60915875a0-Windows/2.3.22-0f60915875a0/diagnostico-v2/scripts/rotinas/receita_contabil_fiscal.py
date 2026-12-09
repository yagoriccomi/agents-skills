# -*- coding: utf-8 -*-
"""IT20 · Receita contábil (ECD) × receita escriturada (EFD).

Contas de receita: analíticas de natureza 04 ligadas ao referencial de receita bruta (I051 3.01.01.01.01) ou, sem I051,
pelo nome (RECEITA/VENDA/FRETE/SERVIÇO/FATURAMENTO, sem dedução, devolução, cancelamento, imposto ou custo).
Partidas de encerramento (I200 IND_LCTO = E) ficam fora.
1. Por competência: soma (C − D) dessas contas × receita da EFD-Contribuições (M210 VL_REC_BRT + M400 VL_TOT_REC).
2. Por partida a crédito: se a maioria dos históricos traz número de documento, casa pelo número com os documentos de
   saída (EFD ICMS-IPI C100/D100, EFD-Contribuições C100/A100 e faixas do D200); senão, por valor e data (± JANELA dias).
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c

ROTINA = 'receita_contabil_fiscal'
PONTOS = ['SETOR_RECEITA', 'RAZAO', 'CONTABIL_DRE', 'PERIODOS_COMUNS', 'PLANO_CONTAS']
FAMILIAS = ['CLASSIF_REGIME', 'PAG_BASE_INDEVIDA']
REF_RECEITA = '3.01.01.01.01'
NOME_RECEITA = re.compile(r'RECEITA|VENDA|FRETE|SERVIC|FATURAMENTO|PRESTAC')
NOME_FORA = re.compile(r'\(-\)|DEDU|DEVOL|CANCEL|ABATIM|IMPOST|PIS|COFINS|ICMS|ISS|CUSTO|DESCONTO|FINANC|JUROS|CMV|CPV|IPI')
JANELA = 5
MIN_FRACAO_NUMERO = 0.5


def contas_receita(con):
    contas = c.df(con, "SELECT DISTINCT COD_CTA, CTA FROM ecd_i050 WHERE COD_NAT = '04' AND IND_CTA = 'A'")
    ref = {}
    if c.tem(con, 'ecd_i051'):
        for cod, r in con.execute('SELECT DISTINCT p.COD_CTA, i.COD_CTA_REF FROM ecd_i051 i JOIN ecd_i050 p '
                                  'ON p.arquivo = i.arquivo AND p.linha = i.pai_linha').fetchall():
            ref.setdefault(cod, set()).add(str(r or ''))
    sel = {}
    for cod, nome in contas.itertuples(index=False):
        n = c.sem_acento(nome)
        if cod in ref:
            ok = any(r.startswith(REF_RECEITA) for r in ref[cod]) and not NOME_FORA.search(n)
            crit = 'I051 ' + REF_RECEITA
        else:
            ok = bool(NOME_RECEITA.search(n)) and not NOME_FORA.search(n)
            crit = 'nome'
        if ok:
            sel[cod] = (nome, crit)
    return sel


def _documentos(con):
    partes = []
    for v, tipo in (('efd_icms_d100', 'CT-e (EFD ICMS-IPI D100)'), ('efd_icms_c100', 'NF (EFD ICMS-IPI C100)'),
                    ('efd_contrib_c100', 'NF (EFD-Contribuições C100)'), ('efd_contrib_a100', 'NFS (EFD-Contribuições A100)')):
        if c.tem(con, v):
            dt = 'DT_DOC'
            partes.append(c.df(con, f"SELECT '{tipo}' origem, arquivo, linha, competencia, NUM_DOC, {dt} dt, VL_DOC vl "
                                    f"FROM {v} WHERE IND_OPER = '1' AND coalesce(COD_SIT,'00') NOT IN ('02','03','04','05')"))
    d = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=['origem', 'NUM_DOC', 'dt', 'vl'])
    d['num'] = pd.to_numeric(d.NUM_DOC, errors='coerce')
    faixas = c.df(con, "SELECT arquivo, linha, competencia, NUM_DOC_INI, NUM_DOC_FIN, VL_DOC FROM efd_contrib_d200") \
        if c.tem(con, 'efd_contrib_d200') else pd.DataFrame()
    return d, faixas


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'ecd_i050', 'ecd_i250', 'ecd_i200'):
        papel['motivo'] = 'Sem ECD (I050/I200/I250) na base.'
        return c.gravar(ctx, papel)
    contas = contas_receita(con)
    if not contas:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Nenhuma conta de receita bruta identificada no plano de contas da ECD (I050/I051).'
        return c.gravar(ctx, papel)
    con.register('_contas_rec', pd.DataFrame({'COD_CTA': list(contas)}))
    p = c.df(con, '''SELECT l.arquivo, l.linha, l.competencia, h.DT_LCTO dt, h.NUM_LCTO, l.COD_CTA, l.VL_DC, l.IND_DC, l.HIST
                     FROM ecd_i250 l JOIN ecd_i200 h ON h.arquivo = l.arquivo AND h.linha = l.pai_linha
                     WHERE coalesce(h.IND_LCTO,'N') <> 'E' AND l.COD_CTA IN (SELECT COD_CTA FROM _contas_rec)''')
    p['valor'] = p.VL_DC.where(p.IND_DC == 'C', -p.VL_DC)
    ecd_mes = p.groupby('competencia').valor.sum()
    efd_mes = pd.Series(dtype=float)
    if c.tem(con, 'efd_contrib_m210'):
        efd_mes = c.df(con, 'SELECT competencia, sum(VL_REC_BRT) v FROM efd_contrib_m210 GROUP BY 1').set_index('competencia').v
    if c.tem(con, 'efd_contrib_m400'):
        m4 = c.df(con, 'SELECT competencia, sum(VL_TOT_REC) v FROM efd_contrib_m400 GROUP BY 1').set_index('competencia').v
        efd_mes = efd_mes.add(m4, fill_value=0)
    comps_efd = set(r[0] for r in con.execute('SELECT DISTINCT competencia FROM efd_contrib_0000').fetchall()) \
        if c.tem(con, 'efd_contrib_0000') else set()
    indicios = []
    mensal = pd.DataFrame({'ecd': ecd_mes}).join(pd.DataFrame({'efd': efd_mes}), how='left')
    mensal = mensal[mensal.index.isin(comps_efd)].fillna(0.0)
    mensal['dif'] = mensal.ecd - mensal.efd
    acima = mensal[(mensal.dif > c.TOL) & (mensal.dif > 0.01 * mensal.ecd.abs())]
    if len(acima):
        indicios.append(c.indicio(
            'RC-MENSAL', 'PIS/COFINS', list(acima.index), float(acima.dif.sum()),
            f'Receita contábil acima da receita da EFD-Contribuições (M210 VL_REC_BRT + M400) em {len(acima)} competência(s), '
            f'soma {c.brl(acima.dif.sum())}: ' + '; '.join(f'{k} ECD {c.brl(r.ecd)} x EFD {c.brl(r.efd)}'
                                                           for k, r in acima.head(12).iterrows()) + '.',
            'Conferir regime de competência x caixa, receitas não operacionais lançadas na conta e notas emitidas '
            'em outro mês antes de tratar como receita omitida.', int(len(acima))))
    # casamento por partida
    cred = p[p.IND_DC == 'C'].copy()
    cred['num_hist'] = cred.HIST.map(c.numero_documento)
    frac = float(cred.num_hist.notna().mean()) if len(cred) else 0.0
    docs, faixas = _documentos(con)
    modo = 'numero' if frac >= MIN_FRACAO_NUMERO else 'valor_data'
    situ, ref = [], []
    if modo == 'numero':
        por_num = docs.dropna(subset=['num']).drop_duplicates('num').set_index('num')
        fx = faixas.assign(ini=pd.to_numeric(faixas.get('NUM_DOC_INI'), errors='coerce'),
                           fim=pd.to_numeric(faixas.get('NUM_DOC_FIN'), errors='coerce')) if len(faixas) else faixas
        # dicionário em vez de .loc por partida (24/11/2026: ~525 mil partidas de receita, uma por cupom)
        ref_num = {k: f"{o} {cp} {a}:{li}" for k, o, cp, a, li in zip(por_num.index, por_num.origem, por_num.competencia,
                                                                        por_num.arquivo, por_num.linha)}
        for n in cred.num_hist:
            if n is None or pd.isna(n):
                situ.append(None); ref.append(None)
            elif n in ref_num:
                situ.append('documento escriturado'); ref.append(ref_num[n])
            elif len(fx) and ((fx.ini <= n) & (fx.fim >= n)).any():
                d = fx[(fx.ini <= n) & (fx.fim >= n)].iloc[0]
                situ.append('documento escriturado'); ref.append(f"faixa D200 {d.competencia} {d.arquivo}:{d.linha}")
            else:
                situ.append(None); ref.append('NUM_NAO_ACHADO')
    else:
        situ, ref = [None] * len(cred), [None] * len(cred)
    # sem número (ou modo valor/data): valor e data ± JANELA dias, um documento por partida
    usados = set()
    dd = docs.dropna(subset=['dt', 'vl']).copy()
    dd['dt'] = pd.to_datetime(dd.dt)
    # Índice por valor em centavos (24/11/2026): a varredura de `dd` inteiro por partida era O(N×M) e não terminava
    # com milhões de C100 de NFC-e. Mesma regra: |Δvalor| <= 0,01, |Δdata| <= JANELA, primeiro candidato livre na
    # ordem de `dd`. Chaves c-1, c, c+1 cobrem a tolerância de um centavo; a conferência exata é refeita no candidato.
    dd = dd.reset_index(drop=True)
    vl_arr = dd.vl.astype(float).to_numpy()
    dt_arr = dd.dt.to_numpy(dtype='datetime64[ns]').astype('int64')
    import bisect
    import numpy as np
    chaves_doc = np.rint(vl_arr * 100).astype('int64')
    ordem_idx = np.lexsort((dt_arr, chaves_doc))          # por valor em centavos e, dentro dele, por data
    pos = {}
    if len(ordem_idx):
        ch_ord = chaves_doc[ordem_idx]
        cortes = np.flatnonzero(np.diff(ch_ord)) + 1
        for bloco in np.split(ordem_idx, cortes):
            pos[int(chaves_doc[bloco[0]])] = (dt_arr[bloco].tolist(), bloco.tolist())
    janela_ns = pd.Timedelta(days=JANELA).value
    for j, r in enumerate(cred.itertuples()):
        if situ[j] is not None:
            continue
        if True:
            vl_alvo = float(r.VL_DC)
            alvo = pd.Timestamp(r.dt)
            melhor = None
            # c-2..c+2: com mais de duas casas o arredondamento de cada lado desloca a chave em até um centavo
            # (25/11/2026); valor ou data ausente não casa, como na varredura original.
            faixa = () if pd.isna(vl_alvo) or pd.isna(alvo) else range(int(round(vl_alvo * 100)) - 2, int(round(vl_alvo * 100)) + 3)
            alvo_ns = 0 if pd.isna(alvo) else alvo.value
            for chave in faixa:
                item = pos.get(chave)
                if not item:
                    continue
                dts, ordens = item
                lo = bisect.bisect_left(dts, alvo_ns - janela_ns)
                hi = bisect.bisect_right(dts, alvo_ns + janela_ns)
                for t in range(lo, hi):
                    ordem = ordens[t]
                    if ordem in usados or (melhor is not None and ordem >= melhor):
                        continue
                    if abs(vl_arr[ordem] - vl_alvo) <= 0.01:
                        melhor = ordem
            if melhor is not None:
                k = melhor; usados.add(k)
                d = dd.iloc[k]
                situ[j], ref[j] = 'documento escriturado', f"{d.origem} {d.arquivo}:{d.linha}"
            else:
                situ[j] = ('nº citado sem documento na EFD (nem de mesmo valor e data)' if ref[j] == 'NUM_NAO_ACHADO'
                           else 'sem documento de mesmo valor e data' + ('' if modo == 'valor_data' else ' (histórico sem número)'))
                ref[j] = None
    cred['situacao'], cred['documento_efd'] = situ, ref
    cred['conta_nome'] = cred.COD_CTA.map(lambda k: contas[k][0])
    sem = cred[cred.situacao != 'documento escriturado']
    if len(sem):
        por = sem.groupby('situacao').valor.agg(['sum', 'count'])
        indicios.append(c.indicio(
            'RC-PARTIDA-SEM-DOC', 'PIS/COFINS', list(sem.competencia), float(sem.valor.sum()),
            f'{len(sem)} de {len(cred)} partidas a crédito de receita sem documento fiscal de saída correspondente '
            f'(casamento por {"número no histórico" if modo == "numero" else f"valor e data ±{JANELA} dias"}; '
            f'{frac:.0%} dos históricos com número). ' +
            '; '.join(f'{k}: {int(v["count"])} partidas {c.brl(v["sum"])}' for k, v in por.iterrows()) +
            f'. Casadas: {int((cred.situacao == "documento escriturado").sum())} partidas.',
            'Conferir no razão a natureza de cada partida (reclassificação, estorno, receita financeira) e procurar o '
            'documento (CT-e/NF-e/NFS-e) pelo número ou pelo tomador antes de tratar como receita sem nota.', len(sem)))
    papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050']), ('ecd_i051', ['I051']), ('ecd_i200', ['I200']),
                                        ('ecd_i250', ['I250']), ('efd_contrib_m210', ['M210']), ('efd_contrib_m400', ['M400']),
                                        ('efd_icms_d100', ['D100']), ('efd_icms_c100', ['C100']),
                                        ('efd_contrib_c100', ['C100']), ('efd_contrib_a100', ['A100']),
                                        ('efd_contrib_d200', ['D200'])])
    papel['universo'] = {'descricao': f'{len(p)} partidas das {len(contas)} contas de receita da ECD '
                                      f'({", ".join(sorted({v[1] for v in contas.values()}))}); {len(docs)} documentos de saída.',
                         'linhas': c.universo_add(papel, p, 'partidas'), 'competencias': sorted(set(p.competencia.dropna()))}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) de receita contábil sem correspondência na EFD.' if indicios
                       else 'Receita contábil coberta pela EFD e pelos documentos de saída.')
    base_df = sem.drop(columns=['VL_DC']).rename(columns={'num_hist': 'num_doc_historico'}) if len(sem) else None
    extras = {'Mensal': mensal.reset_index().rename(columns={'index': 'competencia'}),
              'Contas': pd.DataFrame([{'COD_CTA': k, 'nome': v[0], 'criterio': v[1]} for k, v in contas.items()])}
    return c.gravar(ctx, papel, base_df, extras)
