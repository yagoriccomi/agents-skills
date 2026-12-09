# -*- coding: utf-8 -*-
"""Receitas financeiras sem PIS/COFINS no regime não cumulativo (29/11/2026; omissão da caso de referência: juros,
descontos obtidos e rendimentos de aplicação de 11/2021 a 12/2025 sem apuração, risco de R$ 7.692,82).

Fundamento: Decreto 8.426/2015, art. 1º — desde 01/07/2015, alíquotas de 0,65% (PIS) e 4% (COFINS) sobre as receitas
financeiras da PJ sujeita, ainda que em parte, ao regime não cumulativo; § 2º: juros sobre capital próprio às alíquotas
cheias (1,65% e 7,6%); § 3º: alíquota zero na variação cambial de exportação e nas operações de hedge. Lucro presumido
(cumulativo puro): receita financeira fora da base (Lei 9.718/1998, art. 3º, com a Lei 12.973/2014) -> inaplicável.

Aplicabilidade (verificada antes de ler a ECD): algum mês do 0110 com COD_INC_TRIB 1 ou 3.
Receita financeira do mês: contas de resultado analíticas da ECD (I050 COD_NAT 04) com nome de receita financeira
(juros ativos ou recebidos, rendimentos, aplicações, descontos obtidos, variação monetária ativa, atualização
monetária ativa); crédito bruto do I155 em cada período do I150 (o débito de encerramento zeraria o líquido). JCP vai em indício próprio
(alíquotas cheias); variação cambial fica fora (pode ser de exportação, alíquota zero).
Oferecida: base do M210 com alíquota de 0,65%. Falta = receita da ECD − base oferecida, por mês, quando positiva.
Valor: falta × 4,65%. Classe B: a classificação da conta é pelo nome.
Descontos recebidos/obtidos de fornecedor (pagamento antecipado de duplicata) são descontos condicionais: receita
financeira (29/11/2026: a 451 tinha R$ 82,3 mil em "Descontos recebidos" fora do padrão antigo, que só aceitava
"obtidos"). Conta de nome genérico ("Outros rendimentos", "Outras receitas financeiras") é heurística: vai em
indício próprio, fora do valor principal, para a frente conferir o histórico (na 451, 57,6 mil de "Rc Situação
Boletos" numa conta "Outros Rendimentos"); a heurística não soma nem exclui sozinha.
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'receitas_financeiras'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO']
FAMILIAS = ['CLASSIF_REGIME']
RX_FIN = re.compile(r'JUROS? (?:ATIVOS?|RECEB|AUFERID|S/ ?APLIC|DE APLIC)|RENDIMENT|APLICA[CÇ]|DESCONTOS? (?:FINANC\w* |CONDICIONAIS )?(?:OBTID|RECEB|AUFERID)|'
                    r'VARIA[CÇ][AÃ]O MONET\w* ATIVA|VARIA[CÇ][OÕ]ES MONET\w* ATIVAS|ATUALIZA[CÇ][AÃ]O MONET\w* ATIVA|'
                    r'RECEITAS? FINANCEIRA|JUROS ATIVOS', re.I)
RX_JCP = re.compile(r'JUROS S(?:OBRE|/) ?(?:O )?CAPITAL PR[OÓ]PRIO|\bJCP\b', re.I)
RX_FORA = re.compile(r'CAMBIA', re.I)
RX_GENERICA = re.compile(r'\bOUTR[OA]S?\b|\bDIVERS[OA]S\b', re.I)


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    reg = S.regime_pis_cofins(con)
    nc = {m for m, r in reg.items() if r in ('nao_cumulativo', 'misto')}
    if not nc:
        papel['estado'] = 'inaplicavel'
        papel['motivo'] = 'Sem mês no regime não cumulativo (0110): receita financeira fora da base no cumulativo puro.'
        return c.gravar(ctx, papel)
    if not (c.tem(con, 'ecd_i050') and c.tem(con, 'ecd_i155') and c.tem(con, 'ecd_i150')):
        papel['motivo'] = 'Sem I050/I150/I155 da ECD: receitas financeiras não verificadas.'
        return c.gravar(ctx, papel)
    contas = c.df(con, "SELECT DISTINCT COD_CTA, CTA FROM ecd_i050 WHERE trim(CAST(COD_NAT AS VARCHAR)) = '04' "
                       "AND trim(CAST(IND_CTA AS VARCHAR)) = 'A'")
    contas['CTA_N'] = contas.CTA.map(c.sem_acento)
    jcp = set(contas[contas.CTA_N.str.contains(RX_JCP)].COD_CTA)
    fin = set(contas[contas.CTA_N.str.contains(RX_FIN) & ~contas.CTA_N.str.contains(RX_FORA)].COD_CTA) - jcp
    gen = set(contas[contas.CTA_N.str.contains(RX_GENERICA)].COD_CTA) & fin
    fin -= gen
    if not fin and not jcp and not gen:
        papel['estado'] = 'sem_ocorrencia'
        papel['universo'] = {'descricao': 'Nenhuma conta de resultado com nome de receita financeira na ECD.', 'linhas': 0,
                             'competencias': []}
        papel['motivo'] = 'Sem conta de receita financeira identificável no plano de contas.'
        return c.gravar(ctx, papel)
    lista = ', '.join("'" + str(k).replace("'", "''") + "'" for k in fin | jcp | gen)
    s = c.df(con, 'SELECT s.arquivo, s.linha, s.COD_CTA, s.VL_DEB, s.VL_CRED, p.DT_INI FROM ecd_i155 s JOIN ecd_i150 p '
                  f'ON p.arquivo = s.arquivo AND p.linha = s.pai_linha WHERE s.COD_CTA IN ({lista})')
    s['competencia'] = s.DT_INI.astype(str).str[:7]
    # crédito bruto do mês: o débito de encerramento das contas de resultado (fim do exercício) zeraria o líquido
    s['receita'] = S._num(s.VL_CRED)
    s = s[s.competencia.isin(nc)]
    papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050']), ('ecd_i150', ['I150']), ('ecd_i155', ['I155']),
                                        ('efd_contrib_m210', ['M210']), ('efd_contrib_0110', ['0110'])])
    n_univ = c.universo_add(papel, s, 'saldos periódicos das contas de receita financeira')
    ofer = {}
    if c.tem(con, 'efd_contrib_m210'):
        m = c.df(con, 'SELECT competencia, ALIQ_PIS, VL_BC_CONT FROM efd_contrib_m210')
        m = m[(S._num(m.ALIQ_PIS) - 0.65).abs() < 0.001]
        ofer = S._num(m.VL_BC_CONT).groupby(m.competencia.astype(str).str[:7]).sum().to_dict()
    # por ano: a ECD pode ter período mensal ou anual (I150); somar os dois lados no ano evita comparar um ano da ECD
    # com um mês da EFD. Só entram os meses do regime não cumulativo dos dois lados.
    rf = s[s.COD_CTA.isin(fin)].groupby(s.competencia.str[:4]).receita.sum()
    of_ano = {}
    for k, v in ofer.items():
        if k in nc:
            of_ano[k[:4]] = of_ano.get(k[:4], 0.0) + v
    linhas = [{'competencia': f'{k}-12', 'ano': k, 'receita_financeira_ecd': round(float(v), 2),
               'base_oferecida_065': round(of_ano.get(k, 0.0), 2), 'falta': round(float(v) - of_ano.get(k, 0.0), 2)}
              for k, v in rf.items() if float(v) - of_ano.get(k, 0.0) > c.TOL]
    papel['universo'] = {'descricao': f'{len(fin)} conta(s) de receita financeira, {len(gen)} de nome genérico e {len(jcp)} de JCP na ECD; {len(nc)} mês(es) '
                                      'no regime não cumulativo.', 'linhas': int(n_univ), 'competencias': sorted(set(s.competencia))}
    indicios = []
    if linhas:
        d = pd.DataFrame(linhas)
        tot = float(d.falta.sum()) * 0.0465
        if tot > c.TOL:
            ind = c.indicio('RECEITA-FINANCEIRA-SEM-PIS-COFINS', 'PIS/COFINS', d.competencia, tot,
                            f'{len(d)} ano(s) com receita financeira na ECD maior que a base oferecida a 0,65%/4% no M210: '
                            f'{c.brl(d.falta.sum())} de base, {c.brl(tot)} de PIS e COFINS (Decreto 8.426/2015, art. 1º).',
                            'Conferir as contas (receita de atividade-fim, variação cambial de exportação e hedge têm outro '
                            'tratamento) e se a receita foi oferecida em outro registro (F100 com outra alíquota).', len(d))
            ind.update(categoria='B', regra='D8426-A1', natureza='indicio')
            indicios.append(ind)
    rj = s[s.COD_CTA.isin(jcp)].groupby('competencia').receita.sum()
    if not rj.empty and float(rj.clip(lower=0).sum()) > c.TOL:
        ind = c.indicio('JCP-RECEBIDO-A-CONFERIR', 'PIS/COFINS', rj.index, float(rj.clip(lower=0).sum()) * 0.0925,
                        f'JCP recebido na ECD de {c.brl(rj.clip(lower=0).sum())}: tributado às alíquotas cheias (Decreto '
                        '8.426/2015, art. 1º, § 2º); conferir se foi oferecido.',
                        'Conferir no M210/F100 a base de JCP com 1,65% e 7,6%.', int(len(rj)))
        ind.update(categoria='B', regra='D8426-A1-P2', natureza='indicio')
        indicios.append(ind)
    rg = s[s.COD_CTA.isin(gen)]
    if not rg.empty and float(rg.receita.sum()) > c.TOL:
        nomes = '; '.join(sorted(set(contas[contas.COD_CTA.isin(gen)].CTA.astype(str))))
        ind = c.indicio('RECEITA-FINANCEIRA-CONTA-GENERICA', 'PIS/COFINS', rg.competencia, float(rg.receita.sum()) * 0.0465,
                        f'Conta(s) de nome genérico ({nomes}) com {c.brl(rg.receita.sum())} de crédito no período: pode ser '
                        'receita financeira (Decreto 8.426/2015) ou outra receita; fora do valor principal.',
                        'Ler o histórico dos lançamentos (I250) e classificar; só somar o que for juros, rendimento ou '
                        'desconto condicional.', int(len(rg)))
        ind.update(categoria='B', regra='D8426-A1', natureza='heuristica')
        indicios.append(ind)
    if not indicios:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Receita financeira da ECD oferecida a 0,65%/4% no M210.'
        return c.gravar(ctx, papel)
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(indicios)} indício(s) de receita financeira sem PIS/COFINS.'
    return c.gravar(ctx, papel, s.assign(conta_jcp=s.COD_CTA.isin(jcp)),
                    extras={'Meses': pd.DataFrame(linhas)} if linhas else None)
