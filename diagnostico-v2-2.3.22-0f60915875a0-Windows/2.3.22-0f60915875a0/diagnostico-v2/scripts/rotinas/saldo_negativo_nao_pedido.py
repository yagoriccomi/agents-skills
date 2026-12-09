# -*- coding: utf-8 -*-
"""Saldo negativo de IRPJ/CSLL apurado na ECF e não pedido em PER/DCOMP (29/11/2026; omissão da caso de referência: AC 2021,
R$ 20.041,87 de IRPJ, prazo até 31/12/2026).

Fundamento: Lei 9.430/1996, art. 6º, § 1º, II (saldo negativo do imposto pago a maior no ajuste anual é restituível
ou compensável) e art. 74 (PER/DCOMP); Lei 8.383/1991, art. 66, e CTN, art. 168, I (5 anos). Prazo: 5 anos contados do
fim do período de apuração.

Por ano-calendário (última ECF transmitida do ano, pelo nome do arquivo): ECF N630 (IRPJ, "IMPOSTO DE RENDA A PAGAR")
e N670 (CSLL, "CONTRIBUIÇÃO SOCIAL ... A PAGAR") com valor negativo = saldo negativo. Pedido: créditos do e-CAC
(1. Documentos/Dados/perdcomp_saldo_credito.json) com tipo "Saldo Negativo de IRPJ/CSLL" do mesmo ano.
- sem pedido e dentro do prazo -> classe A (com a lista de PER/DCOMP do e-CAC no acervo) ou B (sem a lista);
- fora do prazo -> sem valor, registrado na memória.
O saldo é o declarado na ECF: a composição (estimativas pagas e retenções) é conferida pela frente (e-CAC, DCTF).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from . import _comum as c
from . import _saidas as S

ROTINA = 'saldo_negativo_nao_pedido'
PONTOS = ['IRPJ_PREJUIZO']
FAMILIAS = ['IRPJ_SALDO_NEGATIVO']
LINHAS = {'IRPJ': ('ecf_n630', re.compile(r'^IMPOSTO DE RENDA A PAGAR$')),
          'CSLL': ('ecf_n670', re.compile(r'^(?:CSLL|CONTRIBUI\w* SOCIAL(?: SOBRE O LUCRO LIQUIDO)?) A PAGAR$'))}


def _pedidos(cliente):
    """{(tributo, ano)} dos PER/DCOMP de saldo negativo no e-CAC; None sem o arquivo."""
    arq = Path(cliente) / '1. Documentos' / 'Dados' / 'perdcomp_saldo_credito.json' if cliente else None
    if not arq or not arq.is_file():
        return None
    try:
        cred = json.loads(arq.read_text(encoding='utf-8')).get('creditos') or []
    except (OSError, ValueError):
        return None
    out = set()
    for x in cred:
        t = c.sem_acento(x.get('tipo_credito'))
        m = re.search(r'(20\d\d)', str(x.get('periodo') or ''))
        if 'SALDO NEGATIVO' in t and m:
            out.add(('IRPJ' if 'IRPJ' in t else 'CSLL', m.group(1)))
    return out


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    con = ctx['con']
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    if not c.tem(con, 'ecf_n630') and not c.tem(con, 'ecf_n670'):
        papel['estado'] = 'inaplicavel' if c.tem(con, 'ecf_0000') else 'sem_fonte'
        papel['motivo'] = 'Sem N630/N670 na ECF (lucro real): saldo negativo não verificável.'
        return c.gravar(ctx, papel)
    hoje = ctx['hoje']
    pedidos = _pedidos(ctx.get('cliente'))
    linhas, univ = [], []
    for trib, (view, rx) in LINHAS.items():
        if not c.tem(con, view):
            continue
        d = c.df(con, f'SELECT arquivo, linha, competencia, campos FROM "{view}"')
        d['desc'] = d.campos.map(lambda v: c.sem_acento(list(v)[1]).strip() if v is not None and len(v) > 1 else '')
        d['valor'] = S._num(d.campos.map(lambda v: list(v)[2] if v is not None and len(v) > 2 else '0'))
        d = d[d.desc.str.match(rx)]
        d['ano'] = d.competencia.astype(str).str[:4]
        ult = d.groupby('ano').arquivo.max()                     # última ECF do ano (nome com a data de transmissão)
        d = d[d.arquivo == d.ano.map(ult)]
        univ.append(d)
        for r in d[d.valor < -c.TOL].itertuples():
            limite = f'{int(r.ano) + 5}-12-31'
            dentro = str(hoje) <= limite
            pedido = pedidos is not None and (trib, r.ano) in pedidos
            linhas.append({'tributo': trib, 'ano': r.ano, 'competencia': f'{r.ano}-12', 'saldo_negativo': round(-r.valor, 2),
                           'prazo_ate': limite, 'dentro_do_prazo': dentro, 'pedido_no_ecac': pedido,
                           'arquivo': r.arquivo, 'linha': r.linha})
    u = pd.concat(univ, ignore_index=True) if univ else pd.DataFrame()
    n_univ = c.universo_add(papel, u, 'linhas de imposto a pagar da ECF')
    papel['fontes'] = c.fontes_de(ctx, [('ecf_n630', ['N630']), ('ecf_n670', ['N670'])])
    if pedidos is not None and ctx.get('cliente'):
        papel['fontes'].append(c.fonte_arquivo(ctx, Path(ctx['cliente']) / '1. Documentos' / 'Dados' / 'perdcomp_saldo_credito.json',
                                               ['PER/DCOMP']))
    papel['universo'] = {'descricao': f'{len(u)} linha(s) de imposto a pagar (N630/N670) na última ECF de cada ano; lista de '
                                      f'PER/DCOMP do e-CAC {"lida" if pedidos is not None else "ausente"}.',
                         'linhas': int(n_univ), 'competencias': sorted(set(u.get('competencia', pd.Series(dtype=str)).astype(str)))}
    abertos = [x for x in linhas if x['dentro_do_prazo'] and not x['pedido_no_ecac']]
    if not abertos:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Saldo negativo pedido no e-CAC, fora do prazo ou inexistente.'
        return c.gravar(ctx, papel)
    d = pd.DataFrame(abertos)
    cat = 'A' if pedidos is not None else 'B'
    ind = c.indicio('SALDO-NEGATIVO-NAO-PEDIDO', 'IRPJ/CSLL', d.competencia, float(d.saldo_negativo.sum()),
                    'Saldo negativo na ECF sem PER/DCOMP' + (' no e-CAC' if pedidos is not None else ' (lista de PER/DCOMP ausente)')
                    + ': ' + '; '.join(f"{x.tributo} {x.ano} {c.brl(x.saldo_negativo)} até {x.prazo_ate[8:10]}/{x.prazo_ate[5:7]}/{x.prazo_ate[:4]}"
                                       for x in d.itertuples()) + '. Lei 9.430/1996, art. 6º, § 1º, II, e art. 74.',
                    'Conferir a composição (estimativas pagas, retenções com informe) e se o saldo foi usado em DCOMP de outro '
                    'tipo; pedir no prazo, com a ECF retificada se a composição mudar.', len(d))
    ind.update(categoria=cat, regra='L9430-A6-P1-II')
    papel['indicios'] = [ind]
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(d)} saldo(s) negativo(s) de IRPJ/CSLL sem pedido dentro do prazo.'
    return c.gravar(ctx, papel, pd.DataFrame(linhas))
