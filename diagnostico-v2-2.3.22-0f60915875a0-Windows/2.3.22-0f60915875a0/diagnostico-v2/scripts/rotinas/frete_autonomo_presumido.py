# -*- coding: utf-8 -*-
"""Crédito de PIS/COFINS sobre frete de carga contratado de transportador autônomo (pessoa física) ou de transportadora
do Simples Nacional, não escriturado (29/11/2026; documentos da caso de referência: subcontratação de transportadores).

Fundamento: Lei 10.833/2003, art. 3º, §§ 19 e 20 (redação da Lei 14.440/2022); IN RFB 2.121/2022, arts. 210 e 211
(redação da IN 2.152/2023): crédito de 75% das alíquotas (PIS 1,2375% e COFINS 5,7%) sobre o valor pago:
- transportadora de carga que subcontrata: desde a Lei 11.051/2004;
- demais PJ do regime não cumulativo que contratam o frete: desde a Lei 14.440/2022 (02/09/2022; data a conferir no
  texto publicado);
- não vale para o frete que integra o custo de aquisição do bem (IN 2.121, art. 210, § 3º): esse frete segue o bem.

Fonte do valor pago: contas de resultado da ECD (I050 natureza 04, analíticas) cujo nome indica frete a autônomo ou
pessoa física (AUTONOMO, CARRETEIRO, AGREGADO, PESSOA FISICA, TAC, RPA); débito bruto do I155 por período
(o encerramento zeraria o líquido). Crédito já tomado: módulo creditos_escriturados, natureza 14 (subcontratação de
transporte) e CST 60 a 66 (crédito presumido) no F100/C170/D101. Comparação anual. Classe B: a conta é identificada
pelo nome e o pagamento a PF precisa de RPA/CIOT; conta só "frete de terceiros" (pode ser PJ normal) fica fora.
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'frete_autonomo_presumido'
PONTOS = ['PIS_CREDITOS', 'COF_CREDITOS']
FAMILIAS = ['CRED_PISCOFINS_NC']
RX_TAC = re.compile(r'AUTONOM|CARRETEIR|AGREGAD|PESSOA FISICA|\bP\.? ?F\b|\bTAC\b|\bRPA\b', re.I)
RX_FRETE = re.compile(r'FRETE|CARRETO|TRANSPORT|CARRETEIR|AGREGAD|TAC\b', re.I)
ALIQ = 0.012375 + 0.057
INICIO_GERAL = '2022-09'
# transportadora: "serviços de terceiros pessoa física" no custo costuma ser o carreteiro; é heurística (indício à parte)
RX_SERV_PF = re.compile(r'SERVI\w* (?:DE )?TERCEIROS? (?:-? ?)?(?:PESSOA FISICA|P\.? ?F)', re.I)


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    reg = S.regime_pis_cofins(con)
    nc = {m for m, r in reg.items() if r in ('nao_cumulativo', 'misto')}
    if not nc:
        papel['estado'] = 'inaplicavel'
        papel['fundamento'] = ('Lei 10.833/2003, art. 3º, § 19: o crédito é do regime não cumulativo; sem mês não cumulativo '
                               'no 0110, não se aplica.')
        papel['motivo'] = 'Sem mês no regime não cumulativo (0110).'
        return c.gravar(ctx, papel)
    if not (c.tem(con, 'ecd_i050') and c.tem(con, 'ecd_i155') and c.tem(con, 'ecd_i150')):
        papel['motivo'] = 'Sem I050/I150/I155 da ECD: frete a autônomo não verificado.'
        return c.gravar(ctx, papel)
    transportadora = c.tem(con, 'efd_icms_d100') and con.execute(
        "SELECT count(*) FROM efd_icms_d100 WHERE trim(CAST(IND_OPER AS VARCHAR)) = '1'").fetchone()[0] > 0
    inicio = '2004-01' if transportadora else INICIO_GERAL
    contas = c.df(con, "SELECT DISTINCT COD_CTA, CTA FROM ecd_i050 WHERE trim(CAST(COD_NAT AS VARCHAR)) = '04' "
                       "AND trim(CAST(IND_CTA AS VARCHAR)) = 'A'")
    contas['CTA_N'] = contas.CTA.map(c.sem_acento)
    alvo = contas[contas.CTA_N.str.contains(RX_TAC) & contas.CTA_N.str.contains(RX_FRETE)]
    heur = contas[contas.CTA_N.str.contains(RX_SERV_PF) & ~contas.COD_CTA.isin(alvo.COD_CTA)] if transportadora         else contas.iloc[0:0]
    alvo = pd.concat([alvo.assign(heuristica=False), heur.assign(heuristica=True)], ignore_index=True)
    if alvo.empty:
        papel['estado'] = 'sem_ocorrencia'
        papel['universo'] = {'descricao': 'Nenhuma conta de resultado de frete a autônomo/pessoa física na ECD.', 'linhas': 0,
                             'competencias': []}
        papel['motivo'] = 'Sem conta de frete a autônomo identificável no plano de contas (frete de terceiros PJ fica fora).'
        return c.gravar(ctx, papel)
    lista = ', '.join("'" + str(k).replace("'", "''") + "'" for k in set(alvo.COD_CTA))
    s = c.df(con, 'SELECT s.arquivo, s.linha, s.COD_CTA, s.VL_DEB, p.DT_INI FROM ecd_i155 s JOIN ecd_i150 p '
                  f'ON p.arquivo = s.arquivo AND p.linha = s.pai_linha WHERE s.COD_CTA IN ({lista})')
    s['heuristica'] = s.COD_CTA.isin(set(alvo[alvo.heuristica].COD_CTA))
    s['competencia'] = s.DT_INI.astype(str).str[:7]
    s['despesa'] = S._num(s.VL_DEB)
    s = s[s.competencia.isin(nc) & (s.competencia >= inicio)]
    n_univ = c.universo_add(papel, s, 'saldos periódicos das contas de frete a autônomo')
    papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050']), ('ecd_i150', ['I150']), ('ecd_i155', ['I155']),
                                        ('efd_contrib_0110', ['0110'])])
    try:
        import creditos_escriturados as CE
        cr = CE.carregar(c.pasta_sped(ctx), desde=inicio)
        cr = cr[(cr.nat_bc_cred == '14') | cr.cst.astype(str).str.strip().isin([str(k) for k in range(60, 67)])]
    except Exception:          # noqa: BLE001
        cr = pd.DataFrame(columns=['competencia', 'credito'])
    tomado = cr.groupby(cr.competencia.astype(str).str[:4]).credito.sum() if len(cr) else pd.Series(dtype=float)
    desp = s[~s.heuristica].groupby(s.competencia.str[:4]).despesa.sum()
    linhas = []
    for ano, v in desp.items():
        devido = float(v) * ALIQ
        falta = devido - float(tomado.get(ano, 0.0))
        if falta > c.TOL:
            linhas.append({'competencia': f'{ano}-12', 'ano': ano, 'frete_autonomo_ecd': round(float(v), 2),
                           'credito_presumido_teorico': round(devido, 2), 'credito_ja_escriturado': round(float(tomado.get(ano, 0.0)), 2),
                           'falta': round(falta, 2)})
    papel['universo'] = {'descricao': f'{len(alvo)} conta(s) de frete a autônomo/PF na ECD ({"; ".join(sorted(alvo.CTA.astype(str))[:5])}); '
                                      f'{"transportadora (CT-e emitido)" if transportadora else "não transportadora (desde 09/2022)"}; '
                                      f'{len(cr)} linha(s) de crédito de subcontratação/presumido já escrituradas.',
                         'linhas': int(n_univ), 'competencias': sorted(set(s.competencia))}
    indicios = []
    sh = s[s.heuristica]
    if len(sh) and float(sh.despesa.sum()) > c.TOL:
        ja = float(tomado.sum()) if len(tomado) else 0.0
        teor = float(sh.despesa.sum()) * ALIQ
        if teor - ja > c.TOL:
            nomes = '; '.join(sorted(set(alvo[alvo.heuristica].CTA.astype(str))))
            ih = c.indicio('FRETE-AUTONOMO-CONTA-SERVICO-PF', 'PIS/COFINS', sorted(set(sh.competencia)), teor - ja,
                           f'Transportadora com {c.brl(sh.despesa.sum())} em conta(s) de serviço de terceiros pessoa física '
                           f'({nomes}): se for frete de carreteiro (TAC), o crédito presumido de 6,9375% seria '
                           f'{c.brl(teor)}; já escriturado como subcontratação/presumido {c.brl(ja)}. Lei 10.833/2003, art. 3º, '
                           '§§ 19 e 20.', 'Ler os históricos (I250) e os RPA/CIOT: só o frete de carga contratado de PF conta.',
                           len(sh))
            ih.update(categoria='B', regra='L10833-A3-P19', natureza='heuristica')
            indicios.append(ih)
    if not linhas and not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Frete a autônomo da ECD com crédito presumido escriturado (natureza 14 ou CST 60 a 66) no ano.'
        return c.gravar(ctx, papel)
    if not linhas:
        papel['indicios'] = indicios
        papel['estado'] = 'com_indicio'
        papel['motivo'] = 'Só conta de serviço de terceiros PF (heurística) sem crédito presumido.'
        return c.gravar(ctx, papel, s)
    d = pd.DataFrame(linhas)
    ind = c.indicio('FRETE-AUTONOMO-SEM-CREDITO-PRESUMIDO', 'PIS/COFINS', d.competencia, float(d.falta.sum()),
                    f'{len(d)} ano(s) com frete a transportador autônomo/PF na ECD sem o crédito presumido correspondente: '
                    f'{c.brl(d.frete_autonomo_ecd.sum())} pagos × 6,9375% (75% das alíquotas) = '
                    f'{c.brl(d.credito_presumido_teorico.sum())}; já escriturado {c.brl(d.credito_ja_escriturado.sum())}; falta '
                    f'{c.brl(d.falta.sum())}. Lei 10.833/2003, art. 3º, §§ 19 e 20; IN RFB 2.121/2022, arts. 210 e 211.',
                    'Conferir RPA/CIOT dos pagamentos (o crédito é do frete contratado de PF ou de transportadora do Simples), '
                    'excluir frete que integra o custo de aquisição (IN 2.121, art. 210, § 3º) e conferir a data de vigência '
                    'para não transportadora (Lei 14.440/2022).', len(s))
    ind.update(categoria='B', regra='L10833-A3-P19', natureza='indicio')
    papel['indicios'] = [ind] + indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(d)} ano(s) com frete a autônomo sem crédito presumido.'
    return c.gravar(ctx, papel, s, extras={'Anos': d})
