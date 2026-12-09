# -*- coding: utf-8 -*-
"""Resumo de oportunidades e riscos no formato aprovado pelo Diego (caso de referência, 02/12/2026; regra de 04/12/2026).

Uma linha por ponto aprovado no painel (carteira efetiva do canal Sumário), oportunidades primeiro (O01...) e riscos depois
(R01...), com a classificação Pacificado / Não pacificado em todo ponto. Colunas:
Ponto | Oportunidade | Escopo | Risco ou Oportunidade | Pacificado / Não pacificado | Situação Identificada | Base Legal |
Valor R$ (principal)

O valor é o principal das parcelas ativas (sem juros nem Selic): o rótulo "atualizado" só com índice e data-base
(controle VALOR_ATUALIZADO_SEM_INDICE). Ponto sem valor (a apurar) fica com a célula vazia.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path

CABECALHO = ['Ponto', 'Oportunidade', 'Escopo', 'Risco ou Oportunidade', 'Pacificado / Não pacificado',
             'Situação Identificada', 'Base Legal', 'Valor R$ (principal)']
LARGURAS = [10, 42, 14, 18, 24, 67, 71, 22]


def classificacao(it):
    """'Pacificado' ou 'Não pacificado' para todo ponto, oportunidade ou risco."""
    c = str(it.get('classificacao') or '').strip()
    if c.casefold() in ('pacificado', 'não pacificado'):
        return c.capitalize()
    nat = str(it.get('natureza') or '').lower().replace('ã', 'a').replace(' ', '_')
    return {'pacificado': 'Pacificado', 'nao_pacificado': 'Não pacificado'}.get(nat, 'Classificação pendente')


def valor(it):
    vs = [Decimal(str(p['valor'])) for p in it.get('parcelas') or []
          if p.get('ativo', True) and not p.get('etapa_de') and p.get('valor') is not None]
    return float(sum(vs)) if vs else None


def linhas(ef):
    """[(ponto, titulo, escopo, tipo, classificação, situação, base legal, valor)] dos itens ativos."""
    out = []
    for tipo, pref in (('Oportunidade', 'O'), ('Risco', 'R')):
        n = 0
        for it in ef.get('itens') or []:
            if it.get('tipo') != tipo or not it.get('ativo', True):
                continue
            n += 1
            ex = it.get('executivo') or {}
            out.append((f'{pref}{n:02d}', ex.get('titulo') or it.get('titulo') or '', it.get('tributo') or '', tipo,
                        classificacao(it), ex.get('situacao') or it.get('o_que_aconteceu') or '',
                        it.get('fundamento') or '', valor(it)))
    return out


def gravar(ef, cliente, destino: Path, periodo='', cnpj=''):
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    if ef.get('atualizacao_incremental'):
        return _gravar_radar(ef, cliente, destino, periodo, cnpj)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Oportunidades e Riscos'
    for r, (rot, v) in enumerate((('Razão Social:', cliente), ('CNPJ:', cnpj), ('Período de Apuração:', periodo)), 1):
        ws.cell(r, 1, rot).font = Font(bold=True)
        ws.cell(r, 2, v)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    azul = PatternFill('solid', fgColor='FF1E3A5F')
    for c, (t, w) in enumerate(zip(CABECALHO, LARGURAS), 1):
        cel = ws.cell(5, c, t)
        cel.font, cel.fill = Font(bold=True, color='FFFFFFFF'), azul
        cel.alignment = Alignment(wrap_text=True, vertical='center')
        ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = w
    for r, lin in enumerate(linhas(ef), 6):
        for c, v in enumerate(lin, 1):
            cel = ws.cell(r, c, v)
            cel.alignment = Alignment(wrap_text=c < 8, vertical='top')
            if c == 8 and v is not None:
                cel.number_format = '#,##0.00'
    ws.freeze_panes = 'F6'
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    return destino

def projecao_radar(ef):
    """Preserva os IDs comerciais. Só agrega tese explícita com recortes identificados."""
    from conciliacao_evidencias import consolidar_radar
    grupos = {}
    for i in ef.get('itens', []):
        if not i.get('ativo', True):
            continue
        ex = i.get('executivo') or {}
        from estrategia_tributos import grupo_comercial
        trib = grupo_comercial(i) or 'Enquadramento pendente'
        situacao = ex.get('situacao') or i.get('o_que_aconteceu', '')
        chave = i.get('tese_consolidacao') or i['id']
        classe = classificacao(i)
        k = (i['tipo'], trib, chave, classe, i.get('escopo') or '')
        v = valor(i)
        parcelas = [p for p in i.get('parcelas', []) if p.get('ativo', True) and not p.get('etapa_de')]
        impedida = any(p.get('efeito') == 'impedido' or p.get('classe') in ('a_apurar', 'ja_aproveitada')
                       for p in parcelas)
        item = dict(id=i['id'], escopo=k[-1], natureza=i['tipo'], tributo=trib, tese=chave,
                    tratamento=classe, parcelas=i.get('recortes_consolidados') or [],
                    valor=v if v and v > 0 and not impedida else None)
        if not item['valor']:
            k += (i['id'],)
        grupos.setdefault(k, []).append((item, i, ex, situacao))
    saida = []
    for k, itens in grupos.items():
        item, i, ex, situacao = itens[0]
        v = item['valor']
        if len(itens) > 1:
            gs, pend = consolidar_radar([a[0] for a in itens])
            if len(gs) != 1 or pend:
                raise ValueError('Faltou conciliar a tese ' + str(k[2]))
            v = float(gs[0]['valor'])
        def unir(textos):
            return ' '.join(dict.fromkeys(x for x in textos if x))
        saida.append(dict(origens=[a[0]['id'] for a in itens], tipo=k[0], tributo=k[1],
            titulo=i.get('titulo_consolidado') or ex.get('titulo') or i['titulo'],
            situacao=unir(x[3] for x in itens), valor=v, classe=k[3],
            recomendacao=unir(x[2].get('recomendacao') or x[1].get('caminho') for x in itens),
            grau=i.get('grau'), lei=unir(x[1].get('fundamento') for x in itens)))
    return sorted(saida, key=lambda x: (x['tipo'] != 'Oportunidade', x['tributo'], -(x['valor'] or 0)))


def _gravar_radar(ef, cliente, destino, periodo, cnpj):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.comments import Comment
    dados = projecao_radar(ef)
    wb = Workbook()
    s = wb.active
    s.title = 'Sumário Executivo'
    s.sheet_view.showGridLines = False
    s.freeze_panes = 'D6'
    s.sheet_view.zoomScale = 75
    for j, largura in enumerate([8, 19, 20, 40, 62, 23, 23, 62], 1):
        s.column_dimensions[get_column_letter(j)].width = largura
    s['A1'] = 'Gestão de Ativos e Passivos | Levantamento de Oportunidades e Compliance'
    s['A1'].font = Font(bold=True, color='1E3A5F', size=16)
    s['A2'], s['D2'], s['D3'] = 'CNPJ ' + str(cnpj), cliente, periodo or ef.get('data_analise', '')
    s.row_dimensions[1].height = 29
    s.append([])
    s.append(['Nº', 'Tipo', 'Tributo', 'Apontamento', 'Situação identificada', 'Valor',
              'Pacificado/Não Pacificado', 'Recomendação'])
    for c in s[5]:
        c.fill = PatternFill('solid', fgColor='1E3A5F')
        c.font = Font(bold=True, color='FFFFFF')
        c.alignment = Alignment(wrap_text=True, vertical='center')
    s.row_dimensions[5].height = 32
    for j, x in enumerate(dados, 1):
        s.append([j] + [x[k] for k in ('tipo', 'tributo', 'titulo', 'situacao', 'valor', 'classe', 'recomendacao')])
        r = j + 5
        s.cell(r, 4).comment = Comment('Origem: ' + ', '.join(x['origens']), 'Diagnóstico')
        s.row_dimensions[r].height = min(405, 25 + 16 * max(len(x['situacao']) // 52, len(x['recomendacao']) // 52, 4))
        for c in s[r]:
            if c.data_type == 'f':
                c.data_type = 's'
            c.alignment = Alignment(wrap_text=True, vertical='center')
            c.fill = PatternFill('solid', fgColor='EDF4F7' if j % 2 else 'FFFFFF')
            c.font = Font(color='136957' if c.column in (4, 6) else '1E3A5F', bold=c.column in (4, 6))
        s.cell(r, 1).number_format = '00'
        s.cell(r, 6).number_format = '"R$" #,##0.00'
    fim = 5 + len(dados)
    s.auto_filter.ref = f'A5:H{fim}'
    s.print_area = f'A1:H{fim}'
    for tipo, titulo in [('Oportunidade', 'OPORTUNIDADES'), ('Risco', 'RISCOS IDENTIFICADOS')]:
        s.append([])
        s.append([titulo])
        s.append(['#', 'Item', 'Escopo', 'Situação Identificada', 'Valor (R$)', '% Total', 'Risco', 'Base Legal'])
        for j, x in enumerate(dados, 1):
            if any(it['id'] in x['origens'] and not (it.get('canais') or {}).get('radar', True)
                   for it in ef.get('itens', [])):
                continue
            if x['tipo'] != tipo or not x['valor'] or x['classe'] == 'Classificação pendente' or x['tributo'] == 'Enquadramento pendente':
                continue
            texto = ' '.join([x['titulo'], x['tributo'], x['situacao'], x['classe'], x['recomendacao']])
            s.append(['|'.join(x['origens']), x['titulo'], x['tributo'], texto, x['valor'], None, x['grau'], x['lei']])
            for c in s[s.max_row]:
                if c.data_type == 'f':
                    c.data_type = 's'
    for j in range(fim+1, s.max_row+1):
        s.row_dimensions[j].hidden = True
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    return destino
