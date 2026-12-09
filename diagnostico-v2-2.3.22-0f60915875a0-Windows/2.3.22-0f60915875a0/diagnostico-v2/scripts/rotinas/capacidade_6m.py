# -*- coding: utf-8 -*-
"""AO08 · Capacidade dos últimos 6 meses completos por tributo, no formato de `monetizacao.py`
(`perspectiva.futuro.competencias`: competencia, debito_apurado, creditos_utilizados, saldo_anterior,
saldo_transportado, a_recolher, pago_dinheiro, compensado, aberto, origem_compensacao).

PIS/COFINS pela EFD-Contribuições (M200/M600, 1100/1500, M100/M500); ICMS pelo E110 (soma dos estabelecimentos).
Pagamento, compensação e aberto vêm de `debitos_quitacao.json` (Central ou Dados); sem essa prova, ficam null.
Campo sem prova = null; nunca zero. `via` fica null: é decisão do analista.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c
from .pagamentos import COD_COFINS, COD_PIS, _ler, _n, localizar

ROTINA = 'capacidade_6m'
PONTOS = ['105_CAPACIDADE', 'CAPACIDADE', 'ECONOMIA_FUTURA']
FAMILIAS = ['ECONOMIA_FUTURA', 'SALDO_CREDITOS_FISCAIS']
JANELA = 6


def janela(comps, hoje, tamanho=JANELA):
    limite = c.mes_seguinte(f'{hoje.year:04d}-{hoje.month:02d}', -1)
    validas = sorted(x for x in comps if x and x <= limite)
    if not validas:
        return []
    fim = validas[-1]
    return [c.mes_seguinte(fim, -k) for k in range(tamanho - 1, -1, -1)]


def _quitacao(ctx):
    p = localizar(ctx, 'debitos_quitacao.json')
    if not p:
        return None, None
    q = pd.DataFrame((_ler(p) or {}).get('linhas') or [])
    if q.empty:
        return None, p
    q['trib'] = q.codigo.astype(str).map(lambda k: 'PIS' if k in COD_PIS else 'COFINS' if k in COD_COFINS else None)
    for k in ('pago', 'compensado', 'aberto', 'declarado'):
        q[k] = q.get(k, 0.0)
        q[k] = q[k].map(_n)
    q['dcomps'] = q.get('dcomps', '').fillna('').astype(str)
    q['darfs'] = q.get('darfs', '').fillna('').astype(str)
    q['fonte'] = q.get('fonte', '').fillna('').astype(str)
    return q.dropna(subset=['trib']), p


def _prova(q, comp, trib, pago):
    """prova_pagamento (IT05) quando o pago vem com o número do DARF na coleta do e-CAC; sem número, sem prova."""
    if q is None or not pago:
        return {}
    g = q[(q.pa == comp) & (q.trib == trib)]
    darfs = sorted({d for x in g.darfs for d in str(x).replace(';', ',').split(',') if d.strip()})
    if not darfs:
        return {}
    return {'prova_pagamento': {'tipo': 'DARF', 'referencia': 'DARF ' + ', '.join(darfs[:4])
                                + (f' e mais {len(darfs) - 4}' if len(darfs) > 4 else '') + ' (pagamentos do e-CAC, debitos_quitacao.json)'}}


def _alternativa(q, comp, trib):
    """Competência sem EFD: o que DCTF/DCTFWeb e DARF provam (a recolher declarado, pago, compensado, aberto)."""
    if q is None:
        return {'fonte_alternativa': None}
    g = q[(q.pa == comp) & (q.trib == trib)]
    if g.empty:
        return {'fonte_alternativa': 'sem EFD e sem declaração/pagamento na coleta do e-CAC'}
    pago = round(float(g.pago.sum()), 2)
    comp_ = round(float(g.compensado.sum()), 2)
    out = {'a_recolher': round(float(g.declarado.sum()), 2), 'pago_dinheiro': pago, 'compensado': comp_,
           'aberto': round(max(float(g.aberto.sum()), 0.0), 2),
           'fonte_alternativa': 'sem EFD: ' + '/'.join(sorted({f for f in g.fonte if f})) + ' e DARF (debitos_quitacao.json); '
                                'débito apurado, créditos e saldos desconhecidos',
           'origem_compensacao': ('PER/DCOMP ' + ', '.join(sorted({x for x in g.dcomps if x}))[:120]) if comp_ > 0 else None}
    out.update(_prova(q, comp, trib, pago))
    return out


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    blocos, linhas, comps_all = [], 0, set()
    q, pq = _quitacao(ctx)
    if c.tem(con, 'efd_contrib_m200'):
        for trib, vm2, v11, vm1 in (('PIS', 'efd_contrib_m200', 'efd_contrib_1100', 'efd_contrib_m100'),
                                    ('COFINS', 'efd_contrib_m600', 'efd_contrib_1500', 'efd_contrib_m500')):
            if not c.tem(con, vm2):
                continue
            m = c.df(con, f'SELECT competencia, sum(VL_TOT_CONT_NC_PER + VL_TOT_CONT_CUM_PER) deb, '
                          f'sum(VL_TOT_CRED_DESC + VL_TOT_CRED_DESC_ANT) cred, sum(VL_TOT_CONT_REC) rec FROM {vm2} GROUP BY 1') \
                .set_index('competencia')
            s11 = c.df(con, f'SELECT competencia, sum(SD_CRED_DISP_EFD) ant, sum(SLD_CRED_FIM) fim, '
                            f"sum(CASE WHEN PER_APU_CRED = substr(competencia,6,2)||substr(competencia,1,4) THEN 1 ELSE 0 END) prop "
                            f'FROM {v11} GROUP BY 1').set_index('competencia') if c.tem(con, v11) else pd.DataFrame()
            sm1 = c.df(con, f'SELECT competencia, sum(SLD_CRED) s FROM {vm1} GROUP BY 1').set_index('competencia') \
                if c.tem(con, vm1) else pd.DataFrame()
            jan = janela(m.index, ctx['hoje'], 12)
            comps = []
            for comp in jan:
                if comp not in m.index:
                    # Sem EFD (Diego, 24/11/2026): fontes alternativas (DCTF/DCTFWeb e DARF da coleta do e-CAC) preenchem o
                    # que elas provam; débito apurado, créditos e saldos ficam desconhecidos (null), nunca zero, e a
                    # competência não fica "integralmente comprovada".
                    vazio = {k: None for k in ('debito_apurado', 'creditos_utilizados', 'saldo_anterior', 'saldo_transportado',
                                                'a_recolher', 'pago_dinheiro', 'compensado', 'aberto')}
                    alt = _alternativa(q, comp, trib)
                    comps.append({'competencia': comp, **vazio, **alt, 'origem_compensacao': alt.get('origem_compensacao')})
                    continue
                r = m.loc[comp]
                ant = fim = 0.0
                prop = 0
                if comp in s11.index:
                    ant, fim, prop = float(s11.loc[comp, 'ant'] or 0), float(s11.loc[comp, 'fim'] or 0), int(s11.loc[comp, 'prop'] or 0)
                if not prop and comp in sm1.index:
                    fim += float(sm1.loc[comp, 's'] or 0)
                pago = comp_ = aberto = None
                origem = None
                if q is not None:
                    g = q[(q.pa == comp) & (q.trib == trib)]
                    pago, comp_ = round(float(g.pago.sum()), 2), round(float(g.compensado.sum()), 2)
                    aberto = round(max(float(g.aberto.sum()), 0.0), 2)
                    if comp_ > 0:
                        origem = 'PER/DCOMP ' + (', '.join(sorted({x for x in g.dcomps if x}))[:120] or 'informado em debitos_quitacao')
                comps.append({'competencia': comp, 'debito_apurado': c.r2(max(r.deb or 0, 0)),
                              'creditos_utilizados': c.r2(max(r.cred or 0, 0)), 'saldo_anterior': c.r2(max(ant, 0)),
                              'saldo_transportado': c.r2(max(fim, 0)), 'a_recolher': c.r2(max(r.rec or 0, 0)),
                              'pago_dinheiro': pago, 'compensado': comp_, 'aberto': aberto, 'origem_compensacao': origem,
                              **_prova(q, comp, trib, pago)})
            linhas += c.universo_add(papel, m, 'capacidade')
            comps_all |= set(jan)
            ult = comps[-1] if comps else {}
            blocos.append({'tributo': trib, 'via': None, 'periodicidade': 'mensal',
                           'competencias': comps[-JANELA:], 'competencias_12': comps,
                           'creditos_existentes': ult.get('saldo_transportado')})
    if c.tem(con, 'efd_icms_e110'):
        e = c.df(con, '''SELECT competencia,
                 sum(coalesce(VL_TOT_DEBITOS,0)+coalesce(VL_AJ_DEBITOS,0)+coalesce(VL_TOT_AJ_DEBITOS,0)+coalesce(VL_ESTORNOS_CRED,0)) deb,
                 sum(coalesce(VL_TOT_CREDITOS,0)+coalesce(VL_AJ_CREDITOS,0)+coalesce(VL_TOT_AJ_CREDITOS,0)+coalesce(VL_ESTORNOS_DEB,0)) cred,
                 sum(VL_SLD_CREDOR_ANT) ant, sum(VL_SLD_CREDOR_TRANSPORTAR) fim, sum(VL_ICMS_RECOLHER) rec
                 FROM efd_icms_e110 GROUP BY 1''').set_index('competencia')
        jan = janela(e.index, ctx['hoje'], 12)
        comps = []
        for comp in jan:
            r = e.loc[comp] if comp in e.index else None
            comps.append({'competencia': comp,
                          'debito_apurado': c.r2(r.deb) if r is not None else None,
                          'creditos_utilizados': c.r2(min(r.cred, r.deb)) if r is not None else None,
                          'saldo_anterior': c.r2(r.ant) if r is not None else None,
                          'saldo_transportado': c.r2(r.fim) if r is not None else None,
                          'a_recolher': c.r2(r.rec) if r is not None else None,
                          'pago_dinheiro': None, 'compensado': None, 'aberto': None, 'origem_compensacao': None})
        linhas += c.universo_add(papel, e, 'capacidade_icms')
        comps_all |= set(jan)
        blocos.append({'tributo': 'ICMS', 'via': None, 'periodicidade': 'mensal',
                           'competencias': comps[-JANELA:], 'competencias_12': comps,
                       'creditos_existentes': comps[-1]['saldo_transportado'] if comps else None})
    if not blocos:
        papel['motivo'] = 'Sem M200/M600 nem E110 na base.'
        return c.gravar(ctx, papel)
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_m200', ['M200']), ('efd_contrib_m600', ['M600']),
                                        ('efd_contrib_1100', ['1100']), ('efd_contrib_1500', ['1500']),
                                        ('efd_contrib_m100', ['M100']), ('efd_contrib_m500', ['M500']),
                                        ('efd_icms_e110', ['E110'])]) + ([c.fonte_arquivo(ctx, pq, ['linhas'])] if pq else [])
    papel['universo'] = {'descricao': 'Até 12 meses fechados por tributo (PIS, COFINS, ICMS). Pagamento '
                                      + ('de debitos_quitacao.json.' if q is not None else 'sem prova: null.'),
                         'linhas': int(linhas), 'competencias': sorted(comps_all)}
    papel['estado'] = 'sem_ocorrencia'
    papel['motivo'] = 'Capacidade levantada (informação para perspectiva.futuro; não é indício).'
    papel['perspectiva_futuro'] = blocos
    return c.gravar(ctx, papel)
