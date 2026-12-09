# -*- coding: utf-8 -*-
"""IR e CSLL retidos na fonte (informes e DIRF no e-CAC) e não deduzidos na ECF (29/11/2026; caso de referência: IR de aplicação
financeira não deduzido, R$ 55,8 mil; caso de referência: IRRF de aplicações em anos de prejuízo).

Reaproveita o motor da Central (retencoes_fonte_run, consulta 098), que compara por fonte pagadora e ano o informado nos
informes e na DIRF com o deduzido na ECF (Y570) e grava as ações em `1. Documentos/Dados/retencoes_fonte.json`. A rotina
só converte as ações em indícios, com o prazo:
- Lei 9.430/1996, art. 6º, § 1º, II (retenção compõe o saldo negativo) e Lei 8.981/1995, art. 76 (IR retido sobre
  rendimento de aplicação é antecipação do devido na PJ do lucro real ou presumido);
- condição: Súmula CARF 80 — a dedução exige que a receita que gerou o IR esteja na ECF/ECD; sem a receita, a
  retificação também a inclui (classe B);
- prazo: 5 anos contados do fim do ano-calendário (CTN, art. 168, I); ano fora do prazo fica sem valor, na memória.
Ação do tipo Risco segue como risco (classe B).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import _comum as c

ROTINA = 'retencoes_nao_deduzidas'
PONTOS = ['IRPJ_PREJUIZO']
FAMILIAS = ['RET_IRRF', 'IRPJ_SALDO_NEGATIVO']


def executar(base, contexto=None):
    ctx = c.garantir(base, contexto)
    papel = c.novo_papel(ROTINA, PONTOS, FAMILIAS)
    cli = ctx.get('cliente')
    arq = Path(cli) / '1. Documentos' / 'Dados' / 'retencoes_fonte.json' if cli else None
    if not arq or not arq.is_file():
        papel['motivo'] = 'Sem retencoes_fonte.json da Central (consulta 098): retenções não verificadas.'
        return c.gravar(ctx, papel)
    try:
        d = json.loads(arq.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        papel['motivo'] = f'retencoes_fonte.json ilegível: {e}'
        return c.gravar(ctx, papel)
    papel['fontes'] = [c.fonte_arquivo(ctx, arq, ['informes', 'DIRF', 'ECF Y570'])]
    acoes = (d.get('resumo') or {}).get('acoes') or []
    hoje = str(ctx['hoje'])
    linhas = []
    for a in acoes:
        try:
            ano, v = str(a.get('ano')), float(a.get('valor') or 0)
        except (TypeError, ValueError):
            continue
        if v <= 0 or not ano.isdigit():
            continue
        limite = f'{int(ano) + 5}-12-31'
        linhas.append({'acao': a.get('n'), 'tipo': a.get('tipo'), 'tema': a.get('tema'), 'tributo': a.get('tributo'), 'ano': ano,
                       'competencia': f'{ano}-12', 'valor': round(v, 2), 'prazo_ate': limite, 'dentro_do_prazo': hoje <= limite,
                       'condicao': a.get('fazer') or ''})
    papel['universo'] = {'descricao': f"{len(d.get('fontes') or [])} fonte(s) pagadora(s) por ano comparadas pela Central; "
                                      f'{len(acoes)} ação(ões).', 'linhas': len(linhas), 'competencias': sorted({x['competencia'] for x in linhas})}
    vivos = [x for x in linhas if x['dentro_do_prazo']]
    if not vivos:
        papel['estado'] = 'sem_ocorrencia'
        papel['motivo'] = 'Sem retenção não deduzida dentro do prazo.'
        return c.gravar(ctx, papel)
    df = pd.DataFrame(vivos)
    for tipo, g in df.groupby('tipo'):
        risco = str(tipo).lower().startswith('risco')
        ind = c.indicio('RETENCAO-NAO-DEDUZIDA' if not risco else 'RETENCAO-RISCO', 'IRPJ/CSLL', g.competencia, float(g.valor.sum()),
                        f'{len(g)} ação(ões) da Central ({"; ".join(dict.fromkeys(g.tema.astype(str)))}): '
                        + '; '.join(f'{x.tributo} {x.ano} {c.brl(x.valor)}' for x in g.itertuples())
                        + '. Prazo: 5 anos do fim de cada ano (CTN, art. 168, I).',
                        str(g.condicao.iloc[0]) or 'Conferir o informe e a receita correspondente na ECF (Súmula CARF 80).', len(g))
        ind.update(categoria='B', regra='L9430-A6-P1-II;SUMULA-CARF-80')
        papel['indicios'].append(ind)
    papel['estado'] = 'com_indicio'
    papel['motivo'] = f'{len(vivos)} retenção(ões) não deduzida(s) dentro do prazo.'
    return c.gravar(ctx, papel)
