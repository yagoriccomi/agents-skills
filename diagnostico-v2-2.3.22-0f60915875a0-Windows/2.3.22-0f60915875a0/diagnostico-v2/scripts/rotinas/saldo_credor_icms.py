# -*- coding: utf-8 -*-
"""IT · Saldo credor de ICMS parado (E110) e a causa da acumulação.

Por que existe (444, 26/11/2026): o E110 trazia R$ 19.123,25 de saldo credor a transportar em 09/2026, acumulado porque
o débito era pago na ocorrência do fato gerador (ajuste RS020120 no E111); a frente citou o saldo só no texto de outro
item e ninguém registrou. Saldo credor sem uso é oportunidade de realização condicionada (transferência, compensação
com débito próprio, ressarcimento ou mudança da forma de pagamento), e não pode sumir no texto.

Mede, por estabelecimento: série do VL_SLD_CREDOR_TRANSPORTAR, último saldo, meses seguidos com saldo, débitos
pagos/ajustados no E111 (códigos e somas) e o ICMS a recolher no mesmo período.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'saldo_credor_icms'
PONTOS = ['ICMS_SALDO_CREDOR']
FAMILIAS = ['CRED_ICMS']
MESES_MINIMO = 3          # saldo credor em pelo menos 3 meses seguidos até o último: acumulação, não oscilação
MINIMO = 1000.0


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'efd_icms_e110'):
        papel['motivo'] = 'Sem E110 na base: saldo credor de ICMS não medido.'
        return c.gravar(ctx, papel)
    e = c.df(con, '''SELECT arquivo, linha, competencia, cnpj_estab, VL_TOT_DEBITOS, VL_TOT_CREDITOS, VL_TOT_AJ_DEBITOS,
                            VL_TOT_AJ_CREDITOS, VL_SLD_CREDOR_ANT, VL_ICMS_RECOLHER, VL_SLD_CREDOR_TRANSPORTAR
                     FROM efd_icms_e110 ORDER BY cnpj_estab, competencia''')
    for col in e.columns[4:]:
        e[col] = pd.to_numeric(e[col], errors='coerce').fillna(0.0)
    indicios, linhas = [], []
    for estab, g in e.groupby('cnpj_estab'):
        g = g.sort_values('competencia')
        ult = g.iloc[-1]
        seguidos = 0
        for v in reversed(list(g.VL_SLD_CREDOR_TRANSPORTAR)):
            if v > 0:
                seguidos += 1
            else:
                break
        if ult.VL_SLD_CREDOR_TRANSPORTAR < MINIMO or seguidos < MESES_MINIMO:
            continue
        ajustes = ''
        if c.tem(con, 'efd_icms_e111'):
            aj = c.df(con, 'SELECT competencia, COD_AJ_APUR, DESCR_COMPL_AJ, VL_AJ_APUR FROM efd_icms_e111 WHERE arquivo IN '
                           '(SELECT arquivo FROM efd_icms_e110 WHERE cnpj_estab = ?)', [estab])
            aj['VL_AJ_APUR'] = pd.to_numeric(aj.VL_AJ_APUR, errors='coerce').fillna(0)
            top = aj.groupby('COD_AJ_APUR').VL_AJ_APUR.sum().sort_values(ascending=False).head(5)
            ajustes = '; '.join(f'{k} {c.brl(v)}' for k, v in top.items())
        rec = g.tail(seguidos)
        ind = c.indicio(
            f'ICMS-SALDO-CREDOR-{str(estab)[-6:]}', 'ICMS', list(rec.competencia), float(ult.VL_SLD_CREDOR_TRANSPORTAR),
            f'Estabelecimento {estab}: saldo credor a transportar de {c.brl(ult.VL_SLD_CREDOR_TRANSPORTAR)} em '
            f'{ult.competencia}, com saldo em {seguidos} mês(es) seguidos; ICMS a recolher no período '
            f'{c.brl(rec.VL_ICMS_RECOLHER.sum())}. Maiores ajustes do E111: {ajustes or "sem E111"}.',
            'Explicar por que o saldo não é consumido (débito pago no fato gerador, regime de pagamento antecipado, '
            'crédito presumido, saídas isentas) e a via de uso (transferência, compensação, ressarcimento, mudança da '
            'forma de pagamento). Registrar com realização condicionada e sobreposição declarada com os créditos que '
            'alimentam o mesmo saldo.', len(rec))
        indicios.append(ind)
        linhas.append(rec.assign(verificacao='saldo credor seguido'))
    papel['fontes'] = c.fontes_de(ctx, [('efd_icms_e110', ['E110']), ('efd_icms_e111', ['E111'])])
    papel['universo'] = {'descricao': f'{len(e)} apuração(ões) E110 em {e.cnpj_estab.nunique()} estabelecimento(s).',
                         'linhas': c.universo_add(papel, e, 'e110'), 'competencias': sorted(set(e.competencia.dropna()))}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} estabelecimento(s) com saldo credor de ICMS parado.' if indicios
                       else 'Sem saldo credor de ICMS acumulado no fim do período.')
    return c.gravar(ctx, papel, pd.concat(linhas, ignore_index=True) if linhas else None)
