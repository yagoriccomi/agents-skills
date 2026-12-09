# -*- coding: utf-8 -*-
"""IT14 · Prazos: corte de 5 anos pela competência (regra da skill: em 02/11/2026, 10/2021 sai).

Para cada competência presente nos papéis das outras rotinas (indícios e universo), data-limite = último dia do mês
da competência + 60 meses. Lista o que já saiu, o que vence nos próximos 6 meses e o que segue no prazo.
Sinaliza competências em regime diferente do principal (0110 da EFD-Contribuições; ECF 0010) e meses sem
EFD-Contribuições dentro do intervalo escriturado (possível Simples ou não entrega).
Roda por último: lê `_base/papeis/*.json`.
"""
from __future__ import annotations

from collections import Counter

import pandas as pd

from . import _comum as c

ROTINA = 'prazos'
PONTOS = ['REG_MENSAL', 'REG_TRANSICAO', 'PERIODOS_COMUNS', 'PER_COBERTURA']
FAMILIAS = []
JANELA_ALERTA = 6
REGIME = {'1': 'não cumulativo', '2': 'cumulativo', '3': 'não cumulativo e cumulativo'}


def limite(comp):
    return c.ultimo_dia(c.mes_seguinte(comp, 60))


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con, hoje = ctx['con'], ctx['hoje']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    papeis = c.ler_papeis(ctx['base'], exceto={ROTINA})
    por_comp = {}
    for nome, p in papeis.items():
        for i in p.get('indicios', []):
            for comp in i.get('competencias', []):
                por_comp.setdefault(comp, set()).add(f"{nome}:{i['id']}")
        for comp in p.get('universo', {}).get('competencias', []):
            por_comp.setdefault(comp, set())
    por_comp = {k: v for k, v in por_comp.items() if isinstance(k, str) and len(k) == 7 and k[4] == '-'}
    if not por_comp:
        papel['motivo'] = 'Nenhum papel de rotina com competência em _base/papeis (rode as demais rotinas antes).'
        return c.gravar(ctx, papel)
    ate = c.mes_seguinte(f'{hoje.year:04d}-{hoje.month:02d}', JANELA_ALERTA)
    rows = []
    for comp, ids in sorted(por_comp.items()):
        lim = limite(comp)
        sit = 'fora do prazo' if lim < hoje else ('vence em até 6 meses' if lim <= c.ultimo_dia(ate) else 'no prazo')
        rows.append({'competencia': comp, 'data_limite': lim.isoformat(), 'situacao': sit, 'indicios': ', '.join(sorted(ids))})
    t = pd.DataFrame(rows)
    indicios = []
    vence = t[(t.situacao == 'vence em até 6 meses') & (t.indicios != '')]
    if len(vence):
        indicios.append(c.indicio(
            'PZ-VENCE-6M', 'todos', list(vence.competencia), None,
            f'{len(vence)} competência(s) com indício vencem o corte de 5 anos até {c.ultimo_dia(ate).isoformat()}: ' +
            '; '.join(f'{r.competencia} (limite {r.data_limite}: {r.indicios[:80]})' for r in vence.head(8).itertuples()) + '.',
            'Confirmar a data do pedido/retificação possível antes do limite; a data-limite segue a regra da skill '
            '(competência + 5 anos), não a data de pagamento.', len(vence)))
    fora = t[(t.situacao == 'fora do prazo') & (t.indicios != '')]
    if len(fora):
        indicios.append(c.indicio(
            'PZ-FORA-PRAZO', 'todos', list(fora.competencia), None,
            f'{len(fora)} competência(s) com indício já fora do corte de 5 anos: {", ".join(fora.competencia)}.',
            'Excluir da quantificação de oportunidade e de risco, salvo marco interruptivo documentado.', len(fora)))
    # regime por competência
    reg = {}
    if c.tem(con, 'efd_contrib_0110'):
        reg = dict(con.execute('SELECT competencia, max(COD_INC_TRIB) FROM efd_contrib_0110 GROUP BY 1').fetchall())
    if reg:
        principal = Counter(reg.values()).most_common(1)[0][0]
        dif = sorted(k for k, v in reg.items() if v != principal)
        if dif:
            indicios.append(c.indicio(
                'PZ-REGIME-DIFERENTE', 'PIS/COFINS', dif, None,
                f'Regime principal {REGIME.get(principal, principal)}; {len(dif)} competência(s) em outro regime: ' +
                ', '.join(f'{k} ({REGIME.get(reg[k], reg[k])})' for k in dif[:12]) + '.',
                'Conferir 0110 com ECF e DCTF; achados dessas competências seguem a regra do regime do mês.', len(dif)))
        todos = c.meses_entre(min(reg), max(reg))
        falt = [m for m in todos if m not in reg]
        if falt:
            indicios.append(c.indicio(
                'PZ-MES-SEM-EFD', 'PIS/COFINS', falt, None,
                f'{len(falt)} mês(es) sem EFD-Contribuições entre {min(reg)} e {max(reg)}: {", ".join(falt[:12])}.',
                'Conferir se houve opção pelo Simples, inatividade ou não entrega (ReceitaNet) antes de aplicar regra do regime.',
                len(falt)))
    if c.tem(con, 'ecf_0010'):
        f = c.df(con, "SELECT competencia, CASE WHEN regexp_matches(FORMA_TRIB, '^[1-9]$') THEN FORMA_TRIB "
                     "ELSE OPT_PAES END FORMA_TRIB FROM ecf_0010")  # leiautes sem OPT_PAES deslocam o campo
        if len(f.FORMA_TRIB.unique()) > 1:
            indicios.append(c.indicio(
                'PZ-ECF-FORMA', 'IRPJ/CSLL', list(f.competencia), None,
                'Forma de tributação da ECF muda entre anos: ' + '; '.join(f'{r.competencia[:4]} {r.FORMA_TRIB}' for r in f.itertuples()) + '.',
                'Aplicar a cada ano a regra da forma de tributação declarada.', len(f)))
    papel['fontes'] = [{'arquivo': f'papeis/{n}.json', 'sha256': None, 'registros': ['indicios', 'universo']} for n in papeis] + \
        c.fontes_de(ctx, [('efd_contrib_0110', ['0110']), ('ecf_0010', ['0010'])])
    papel['universo'] = {'descricao': f'Competências dos papéis de {len(papeis)} rotina(s); corte de 5 anos em {hoje.isoformat()}.',
                         'linhas': c.universo_add(papel, t, 'competencias'), 'competencias': sorted(por_comp)}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} alerta(s) de prazo ou regime.' if indicios else 'Nenhuma competência vencendo nem regime divergente.')
    papel['prazos'] = rows
    t['arquivo'] = t.indicios.map(lambda s: ('papeis/' + s.split(':')[0] + '.json') if s else '')
    t['linha'] = 0
    return c.gravar(ctx, papel, t)
