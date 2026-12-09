# -*- coding: utf-8 -*-
"""IT22 · Cadeia do saldo credor.

PIS/COFINS: saldo final do mês m = Σ 1100/1500 SLD_CRED_FIM de m (+ M100/M500 SLD_CRED quando o 1100/1500 de m não traz
o crédito do próprio período). Tem de reaparecer no mês seguinte como Σ SD_CRED_DISP_EFD dos créditos de períodos
anteriores (PER_APU_CRED < m+1). Queda = saldo não transportado (quebra); aumento = saldo sem origem na cadeia.
ICMS: E110 VL_SLD_CREDOR_TRANSPORTAR de m × VL_SLD_CREDOR_ANT de m+1, por estabelecimento.
Mês ausente no meio da cadeia com saldo antes dele é sinalizado.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c

ROTINA = 'saldo_credor'
PONTOS = ['PIS_APURACAO', 'COF_APURACAO', 'ICMS_APURACAO', 'PER_SALDO', 'SPED_ENTREGAS']
FAMILIAS = ['SALDO_CREDITOS_FISCAIS', 'CRED_PISCOFINS_NC', 'CRED_ICMS']
TRIB = {'PIS': ('1100', 'm100'), 'COFINS': ('1500', 'm500')}
CHAVE = ['PER_APU_CRED', 'ORIG_CRED', 'COD_CRED']


def _ord(mmaaaa):
    x = str(mmaaaa or '')
    return x[2:6] + x[:2] if len(x) == 6 else ''


def _cadeia_piscofins(ctx, base_rows):
    con = ctx['con']
    out, comps_all = [], set()
    comps = sorted(x for (x,) in con.execute('SELECT DISTINCT competencia FROM efd_contrib_0000').fetchall() if x)
    comps_all |= set(comps)
    for trib, (r1100, rm) in TRIB.items():
        v1100, vm = f'efd_contrib_{r1100}', f'efd_contrib_{rm}'
        det = c.df(con, f'SELECT competencia, PER_APU_CRED, ORIG_CRED, COD_CRED, SD_CRED_DISP_EFD disp, '
                        f'SLD_CRED_FIM fim, arquivo, linha FROM "{v1100}"') if c.tem(con, v1100) else \
            pd.DataFrame(columns=['competencia'] + CHAVE + ['disp', 'fim', 'arquivo', 'linha'])
        prop = c.df(con, f'SELECT competencia, sum(SLD_CRED) v FROM "{vm}" GROUP BY 1') if c.tem(con, vm) else \
            pd.DataFrame(columns=['competencia', 'v'])
        prop = dict(zip(prop.competencia, prop.v))
        if det.empty and not prop:
            continue
        det['proprio'] = det.PER_APU_CRED == det.competencia.map(lambda x: c.mmaaaa(x) if x else '')

        def saldo_final(m):
            g = det[det.competencia == m]
            s = float(g.fim.fillna(0).sum())
            m100 = float(prop.get(m) or 0.0)
            return s + (m100 if not g.proprio.any() else 0.0), s, m100

        for i, m in enumerate(comps):
            seg = c.mes_seguinte(m)
            saldo_m, s1100, m100 = saldo_final(m)
            if seg not in comps:
                if i + 1 < len(comps) and saldo_m > c.TOL:
                    out.append(c.indicio(
                        f'SC-{trib}-{seg}-AUSENTE', trib, [m, seg], saldo_m,
                        f'Saldo final {c.brl(saldo_m)} em {m} e sem EFD-Contribuições em {seg}; a cadeia continua em '
                        f'{comps[i + 1]}.',
                        f'Localizar a EFD-Contribuições de {seg} ou confirmar a não entrega; conferir o {r1100} de '
                        f'{comps[i + 1]}.', 0))
                    prox = comps[i + 1]
                    lim = c.mmaaaa(m)
                    g3 = det[(det.competencia == prox) & det.PER_APU_CRED.map(lambda x: _ord(x) <= _ord(lim))]
                    d3 = float(g3.disp.fillna(0).sum())
                    if saldo_m - d3 > c.TOL:
                        out.append(c.indicio(
                            f'SC-{trib}-{m}-{prox}', trib, [m, seg, prox], saldo_m - d3,
                            f'QUEBRA através do mês ausente: saldo final de {m} {c.brl(saldo_m)}; em {prox} os créditos '
                            f'apurados até {m} somam SD_CRED_DISP_EFD {c.brl(d3)}; diferença {c.brl(d3 - saldo_m)}.',
                            f'Conferir {r1100} de {prox} e o uso do saldo em {seg} (EFD ausente, PER/DCOMP, retificação).',
                            int(len(g3))))
                continue
            g2 = det[(det.competencia == seg) & ~det.proprio]
            disp_seg = float(g2.disp.fillna(0).sum())
            dif = disp_seg - saldo_m
            if abs(dif) <= c.TOL:
                continue
            a = det[det.competencia == m].groupby(CHAVE, dropna=False).fim.sum()
            b = g2.groupby(CHAVE, dropna=False).disp.sum()
            caiu = [f'{k[0]}/{k[2]}: {c.brl(v)} -> {c.brl(float(b.get(k, 0.0)))}'
                    for k, v in a.items() if v - float(b.get(k, 0.0)) > c.TOL]
            linhas = det[det.competencia.isin([m, seg])]
            out.append(c.indicio(
                f'SC-{trib}-{m}-{seg}', trib, [m, seg], abs(dif),
                f'{"QUEBRA" if dif < 0 else "AUMENTO"} da cadeia: saldo final de {m} = {r1100} SLD_CRED_FIM '
                f'{c.brl(s1100)}' + (f' + {rm.upper()} SLD_CRED {c.brl(m100)}' if saldo_m != s1100 else '') +
                f' = {c.brl(saldo_m)}; disponível em {seg} (soma SD_CRED_DISP_EFD de períodos anteriores) = '
                f'{c.brl(disp_seg)}; diferença {c.brl(dif)}.' + (f' Créditos que caíram: {"; ".join(caiu[:6])}.' if caiu else ''),
                f'Conferir {r1100} e {rm.upper()} de {m} e {seg}; procurar PER/DCOMP, ressarcimento ou retificação que '
                f'explique a {"redução" if dif < 0 else "inclusão"}; sem explicação, a cadeia precisa ser retificada.',
                len(linhas)))
            if len(linhas):
                base_rows.append(linhas.drop(columns=['proprio']).assign(tributo=trib, verificacao=f'{m}->{seg}'))
    return _juntar_pares(out), comps_all


def _juntar_pares(ind):
    """QUEBRA m->s seguida de AUMENTO s->s2 do mesmo valor (±1%) = saldo omitido só no mês s e restabelecido."""
    out, i = [], 0
    while i < len(ind):
        a = ind[i]
        b = ind[i + 1] if i + 1 < len(ind) else None
        if b and a['tributo'] == b['tributo'] and a['memoria'].startswith('QUEBRA') and b['memoria'].startswith('AUMENTO')                 and a['competencias'][-1] == b['competencias'][0] and a['valor_referencia']                 and abs(a['valor_referencia'] - b['valor_referencia']) <= max(c.TOL, 0.01 * a['valor_referencia']):
            s = a['competencias'][-1]
            out.append(c.indicio(a['id'].rsplit('-', 2)[0] + f'-{s}-OMITIDO', a['tributo'], a['competencias'] + b['competencias'],
                                 a['valor_referencia'],
                                 f'Saldo omitido no 1100/1500 de {s} e restabelecido no mês seguinte. ' + a['memoria'] + ' ' + b['memoria'],
                                 a['contraprova'], a['linhas'] + b['linhas']))
            i += 2
        else:
            out.append(a)
            i += 1
    return out


def _cadeia_icms(ctx, base_rows):
    con = ctx['con']
    if not c.tem(con, 'efd_icms_e110'):
        return [], set(), 0
    d = c.df(con, 'SELECT cnpj_estab, competencia, VL_SLD_CREDOR_ANT ant, VL_SLD_CREDOR_TRANSPORTAR transp, '
                  'VL_ICMS_RECOLHER rec, arquivo, linha FROM efd_icms_e110 ORDER BY 1, 2')
    out = []
    for est, g in d.groupby('cnpj_estab'):
        por = g.groupby('competencia').agg(ant=('ant', 'sum'), transp=('transp', 'sum'))
        comps = list(por.index)
        for i, m in enumerate(comps):
            seg = c.mes_seguinte(m)
            t = float(por.loc[m, 'transp'] or 0)
            if seg not in por.index:
                if i + 1 < len(comps) and t > c.TOL:
                    out.append(c.indicio(f'SC-ICMS-{str(est)[-6:]}-{seg}-AUSENTE', 'ICMS', [m, seg], t,
                                         f'Estabelecimento final {str(est)[-6:]}: saldo credor a transportar {c.brl(t)} em '
                                         f'{m} e sem EFD ICMS-IPI em {seg}.',
                                         f'Localizar a EFD ICMS-IPI de {seg} ou confirmar a inexistência da entrega.', 1))
                continue
            a = float(por.loc[seg, 'ant'] or 0)
            if abs(a - t) > c.TOL:
                out.append(c.indicio(
                    f'SC-ICMS-{str(est)[-6:]}-{m}-{seg}', 'ICMS', [m, seg], abs(a - t),
                    f'{"QUEBRA" if a < t else "AUMENTO"}: E110 {m} VL_SLD_CREDOR_TRANSPORTAR {c.brl(t)} x E110 {seg} '
                    f'VL_SLD_CREDOR_ANT {c.brl(a)} (estabelecimento final {str(est)[-6:]}); diferença {c.brl(a - t)}.',
                    f'Conferir E110/E111 de {m} e {seg} (estorno, transferência de saldo, ajuste com documento) antes de '
                    f'tratar a diferença como saldo perdido.', 2))
                base_rows.append(d[(d.cnpj_estab == est) & d.competencia.isin([m, seg])]
                                 .assign(tributo='ICMS', verificacao=f'{m}->{seg}'))
    return out, set(d.competencia), len(d)


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    tem_contrib, tem_icms = c.tem(con, 'efd_contrib_0000'), c.tem(con, 'efd_icms_e110')
    if not tem_contrib and not tem_icms:
        papel['motivo'] = 'Sem EFD-Contribuições nem E110 da EFD ICMS-IPI na base.'
        return c.gravar(ctx, papel)
    base_rows = []
    ind_pc, comps_pc = _cadeia_piscofins(ctx, base_rows) if tem_contrib else ([], set())
    ind_ic, comps_ic, n_ic = _cadeia_icms(ctx, base_rows)
    if n_ic:
        c.universo_add(papel, c.df(con, 'SELECT arquivo, linha, competencia FROM efd_icms_e110'), 'E110')
    n_pc = sum(c.universo_add(papel, c.df(con, f'SELECT arquivo, linha, competencia FROM "{v}"'), v.split('_')[-1].upper())
               for v in ('efd_contrib_1100', 'efd_contrib_1500', 'efd_contrib_m100', 'efd_contrib_m500') if c.tem(con, v))
    papel['fontes'] = c.fontes_de(ctx, [('efd_contrib_1100', ['1100']), ('efd_contrib_1500', ['1500']),
                                        ('efd_contrib_m100', ['M100']), ('efd_contrib_m500', ['M500']),
                                        ('efd_icms_e110', ['E110'])])
    papel['universo'] = {'descricao': 'Linhas 1100/1500/M100/M500 (PIS/COFINS) e E110 (ICMS) das últimas transmissões; '
                                      'cadeia mês a mês.', 'linhas': int(n_pc + n_ic),
                         'competencias': sorted(comps_pc | comps_ic)}
    papel['indicios'] = ind_pc + ind_ic
    if papel['indicios']:
        papel['estado'] = 'com_indicio'
        papel['motivo'] = f"{len(papel['indicios'])} ponto(s) em que o saldo não passa ao mês seguinte."
    else:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Cadeia do saldo íntegra nas competências presentes.'
    return c.gravar(ctx, papel, pd.concat(base_rows, ignore_index=True) if base_rows else None)
