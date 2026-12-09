# -*- coding: utf-8 -*-
"""IT · Serviços e bens de manutenção na ECD × crédito de PIS/COFINS na EFD-Contribuições.

Por que existe (444, 26/11/2026): a EFD-Contribuições não tinha nenhum A100, F100 nem D100 em todo o período, e a ECD
mostrava R$ 324,7 mil em manutenção, pneus, recapagem e pedágio (conta 3443). Ninguém confrontou a contabilidade com a
escrituração de créditos. Esta rotina mede a despesa contábil por grupo e o que existe de crédito escriturado; quem
decide essencialidade e relevância (REsp 1.221.170/STJ) é a frente.

Grupos (pelo nome da conta e do histórico): manutenção e reparo, peças, pneus e recapagem, serviços de terceiros PJ,
pedágio (controverso), frete de terceiros (crédito do art. 3º, IX). Base = débitos do ano; crédito de referência =
base × 9,25% só para os grupos não controversos, marcado como estimativa (sem nota fiscal nem fornecedor conferido).
"""
from __future__ import annotations

import re

import pandas as pd

from . import _comum as c

ROTINA = 'servicos_tomados'
PONTOS = ['SERVICOS']
FAMILIAS = ['CRED_PISCOFINS_NC']
GRUPOS = [('pedagio', re.compile(r'PEDAG|SEM PARAR|CONECTCAR|VELOE|MOVE MAIS|VIA FACIL|AUTOBAN|ECOVIAS|CONCESSIONARIA DE RODOVIA'), True),
          ('pneus_recapagem', re.compile(r'PNEU|RECAP|RECAUCH|BORRACH'), False),
          ('manutencao_reparo', re.compile(r'MANUTEN|CONSERV|REPARO|CONSERTO|OFICINA|MECANIC|LUBRIF'), False),
          ('pecas', re.compile(r'PECA|ACESSORIO|COMPONENT'), False),
          ('frete_terceiros', re.compile(r'FRETE.*TERC|SUBCONTRAT|AGREGAD|CARRETEIR'), False),
          ('servicos_pj', re.compile(r'SERVICOS? (DE )?TERCEIRO|SERV\.? ?TERC|PRESTAC.*SERV.*PJ|ASSESSORIA TECNICA'), False)]
ALIQ = 0.0925
MINIMO = 10000.0


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'ecd_i050', 'ecd_i250', 'ecd_i200'):
        papel['motivo'] = 'Sem ECD (I050/I200/I250) na base: despesa contábil de serviços não medida.'
        return c.gravar(ctx, papel)
    contas = c.df(con, 'SELECT DISTINCT COD_CTA, CTA, COD_NAT, IND_CTA FROM ecd_i050')
    contas = contas[(contas.IND_CTA.astype(str).str.upper() == 'A') & contas.COD_NAT.astype(str).str.zfill(2).isin(('04',))]
    grupo_conta = {}
    for r in contas.itertuples():
        nome = c.sem_acento(str(r.CTA)).upper()
        for g, rx, _ in GRUPOS:
            if rx.search(nome):
                grupo_conta[r.COD_CTA] = (g, r.CTA)
                break
    if not grupo_conta:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Nenhuma conta de resultado de manutenção, pneus, peças, pedágio ou serviços de terceiros na ECD.'
        papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050'])])
        return c.gravar(ctx, papel)
    con.register('_cts_serv', pd.DataFrame({'COD_CTA': list(grupo_conta)}))
    d = c.df(con, '''SELECT l.arquivo, l.linha, l.competencia, l.COD_CTA, l.VL_DC valor, l.HIST FROM ecd_i250 l
                     JOIN ecd_i200 h ON h.arquivo = l.arquivo AND h.linha = l.pai_linha
                     WHERE coalesce(h.IND_LCTO,'N') <> 'E' AND l.IND_DC = 'D' AND l.COD_CTA IN (SELECT COD_CTA FROM _cts_serv)''')
    # o histórico decide quando a conta é genérica (na 444 a conta "serviços de terceiros" tinha pedágio e manutenção)
    def _grupo(r):
        h = c.sem_acento(str(r.HIST)).upper()
        for g, rx, _ in GRUPOS:
            if rx.search(h):
                return g
        return grupo_conta[r.COD_CTA][0]
    d['grupo'] = [_grupo(r) for r in d.itertuples()]
    d['conta'] = d.COD_CTA.map(lambda k: grupo_conta[k][1])
    d['ano'] = d.competencia.astype(str).str[:4]
    escrit = {}
    for v, rotulo in (('efd_contrib_a100', 'A100'), ('efd_contrib_f100', 'F100'), ('efd_contrib_d100', 'D100'),
                      ('efd_contrib_c170', 'C170')):
        escrit[rotulo] = int(con.execute(f'SELECT count(*) FROM {v}').fetchone()[0]) if c.tem(con, v) else 0
    servicos_escriturados = escrit['A100'] + escrit['F100'] + escrit['D100']
    res = d.groupby(['grupo', 'ano']).valor.sum().reset_index()
    controversos = {g for g, _, ctrl in GRUPOS if ctrl}
    base_nc = float(d[~d.grupo.isin(controversos)].valor.sum())
    base_ctrl = float(d[d.grupo.isin(controversos)].valor.sum())
    indicios = []
    if base_nc >= MINIMO and servicos_escriturados == 0:
        indicios.append(c.indicio(
            'SERV-SEM-CREDITO', 'PIS/COFINS', list(d.competencia), base_nc * ALIQ,
            f'Despesa contábil de manutenção, peças, pneus/recapagem, frete de terceiros e serviços de PJ: '
            f'{c.brl(base_nc)} (' + '; '.join(f'{g} {c.brl(v)}' for g, v in d[~d.grupo.isin(controversos)]
                                              .groupby('grupo').valor.sum().items()) +
            f'). EFD-Contribuições sem A100/F100/D100 (C170 com {escrit["C170"]} linha(s)). Teto teórico '
            f'{c.brl(base_nc * ALIQ)} = base × 9,25% (não é estimativa: falta separar o que é insumo, fornecedor e nota).',
            'Separar o que é insumo da atividade (essencialidade e relevância, REsp 1.221.170/STJ), excluir fornecedor '
            'do Simples/pessoa física e o que já teve crédito por outro registro (C170 de peças), e conferir o prazo de '
            'cada competência (5 anos).', len(d[~d.grupo.isin(controversos)])))
    if base_ctrl >= MINIMO:
        indicios.append(c.indicio(
            'SERV-CONTROVERSO', 'PIS/COFINS', list(d[d.grupo.isin(controversos)].competencia), base_ctrl * ALIQ,
            f'Pedágio na ECD: {c.brl(base_ctrl)}; crédito teórico {c.brl(base_ctrl * ALIQ)}.',
            'Tese não pacificada: registrar como não pacificada (via judicial), fora do total, com a posição da RFB e '
            'dos tribunais citada.', len(d[d.grupo.isin(controversos)])))
    papel['fontes'] = c.fontes_de(ctx, [('ecd_i050', ['I050']), ('ecd_i200', ['I200']), ('ecd_i250', ['I250']),
                                        ('efd_contrib_a100', ['A100']), ('efd_contrib_f100', ['F100']),
                                        ('efd_contrib_d100', ['D100'])])
    papel['universo'] = {'descricao': f'{len(d)} lançamento(s) em {len(grupo_conta)} conta(s) de resultado de serviços e '
                                      f'manutenção; escrituração de créditos: {escrit}.',
                         'linhas': c.universo_add(papel, d, 'lancamentos'), 'competencias': sorted(set(d.competencia.dropna()))}
    papel['indicadores'] = {'escriturados': escrit, 'base_nao_controversa': round(base_nc, 2),
                            'base_controversa': round(base_ctrl, 2)}
    papel['indicios'] = indicios
    papel['estado'] = 'com_indicio' if indicios else 'sem_ocorrencia'
    papel['motivo'] = (f'{len(indicios)} indício(s) de serviço/manutenção sem crédito escriturado.' if indicios
                       else 'Despesas de serviço com crédito escriturado ou abaixo do mínimo.')
    return c.gravar(ctx, papel, d[['arquivo', 'linha', 'competencia', 'COD_CTA', 'conta', 'grupo', 'valor', 'HIST']],
                    extras={'Por grupo e ano': res})
