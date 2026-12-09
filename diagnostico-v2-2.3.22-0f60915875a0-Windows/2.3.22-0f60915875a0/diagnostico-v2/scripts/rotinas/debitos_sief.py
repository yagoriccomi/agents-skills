"""Débitos exigíveis no SIEF pelo Relatório de Situação Fiscal (RSF), separados dos com exigibilidade suspensa.

Por que existe (homologação de 24/11/2026): o papel 101 da Central soma em "Em aberto cobrado no SIEF" débitos que o RSF
lista com exigibilidade suspensa, e a análise deixou o débito exigível fora da carteira. Regra da skill: "débito exigível
no SIEF só vale contra a Situação Fiscal" — esta rotina lê o próprio RSF (`1. Documentos/Dados/situacao_fiscal.json`)
e entrega a base por débito (`AP_debitos_sief.xlsx`, aba Base) para o recorte registrar o risco pelo valor original.
Não decide classe nem materialidade; multa por atraso de obrigação acessória vai listada à parte no papel.
"""
from __future__ import annotations

import pandas as pd

from . import _comum as c
from .pagamentos import _ler, localizar

ROTINA = 'debitos_sief'
PONTOS = ['SITUACAO_FISCAL']
FAMILIAS = []


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    p = localizar(ctx, 'situacao_fiscal.json')
    if not p:
        papel['motivo'] = 'RSF processado (situacao_fiscal.json) não encontrado no acervo.'
        return c.gravar(ctx, papel)
    dados = _ler(p) or {}
    fonte = c.fonte_arquivo(ctx, p, ['secoes SIEF'])
    linhas = []
    for n, s in enumerate(dados.get('secoes') or []):
        titulo = str(s.get('titulo') or '')
        if s.get('sistema') != 'SIEF' or not titulo.startswith(('Pendência - Débito', 'Débito com Exigibilidade Suspensa')):
            continue
        exig = 'Exigível' if s.get('exigivel') and titulo.startswith('Pendência') else 'Suspensa'
        for k, i in enumerate(s.get('itens') or []):
            pa = str(i.get('pa') or '')
            comp = (pa[3:7] + '-' + pa[:2]) if len(pa) == 7 and pa[2] == '/' else None
            venc = str(i.get('vencimento') or '')
            if comp is None and len(venc) == 10 and venc[2] == '/':
                comp = venc[6:10] + '-' + venc[3:5]     # obrigação acessória: competência pelo vencimento
            linhas.append({'arquivo': fonte['arquivo'], 'linha': n * 1000 + k, 'competencia': comp,
                           'exigibilidade': exig, 'codigo': i.get('codigo'), 'receita': i.get('receita'), 'pa': pa,
                           'vencimento': i.get('vencimento'), 'valor_original': float(i.get('valor_original') or 0),
                           'saldo_devedor': float(i.get('saldo_devedor') or 0), 'multa': float(i.get('multa') or 0),
                           'juros': float(i.get('juros') or 0),
                           'acessoria': not pa[:2].isdigit()})       # ex.: multa por atraso de entrega (PA = nome da obrigação)
    papel['fontes'] = [fonte]
    df = pd.DataFrame(linhas)
    n = c.universo_add(papel, df, 'rsf_sief')
    papel['universo'] = {'descricao': 'Débitos do SIEF no RSF processado (exigíveis e com exigibilidade suspensa).',
                         'linhas': n, 'competencias': sorted({x for x in df.get('competencia', []) if x}) if n else []}
    if not n:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'RSF sem débito no SIEF.'
        return c.gravar(ctx, papel)
    ex = df[(df.exigibilidade == 'Exigível') & (~df.acessoria)]
    ac = df[(df.exigibilidade == 'Exigível') & (df.acessoria)]
    su = df[df.exigibilidade == 'Suspensa']
    if ex.empty:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = f'Nenhum débito de tributo exigível no SIEF; suspensos: {len(su)}; obrigação acessória: {len(ac)}.'
        return c.gravar(ctx, papel)
    papel['estado'] = 'com_indicio'
    papel['motivo'] = 'Débito exigível no SIEF conferido no RSF.'
    papel['indicios'] = [c.indicio(
        'SF-SIEF-EXIGIVEL', 'federal', sorted({x for x in ex.competencia if x}), float(ex.valor_original.sum()),
        f'{len(ex)} débito(s) de tributo exigível(is) no SIEF, valor original {c.brl(ex.valor_original.sum())} '
        f'(saldo consolidado com multa e juros {c.brl((ex.saldo_devedor + ex.multa + ex.juros).sum())}). '
        f'Fora do valor: {len(su)} com exigibilidade suspensa ({c.brl(su.valor_original.sum())}) e {len(ac)} de obrigação '
        f'acessória ({c.brl(ac.valor_original.sum())}). Por receita: '
        + '; '.join(f'{k} {c.brl(v)}' for k, v in ex.groupby('codigo').valor_original.sum().items()) + '.',
        'Conferir no RSF mais recente se o débito continua exigível e se não há pagamento, compensação ou parcelamento '
        'posterior à emissão do relatório.', len(ex))]
    return c.gravar(ctx, papel, df.drop(columns=['acessoria']).assign(conta=df.acessoria.map({True: 'acessória', False: 'tributo'})))
