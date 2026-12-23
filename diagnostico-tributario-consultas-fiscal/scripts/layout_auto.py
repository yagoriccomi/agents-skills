"""Layout de apresentação montado pela skill, sem preparação manual por cliente (usado pelo botão do painel final [PF]).

- `detectar_modelo(raiz)`: modelo do Sumário do cliente em `2. Diagnóstico`. Pool: a "Planilha de Cálculo das
  Oportunidades e Riscos" com a grade vazia (o montador recusa modelo com achados excedentes). SK: "Sumário Executivo*.xlsm".
- `layout_do_cliente(raiz)`: layout feito à mão, quando existe (`2. Diagnóstico/_Análise das consultas/layout.json`).
- `montar(...)`: layout da versão. Entram na grade (ou na tabela do SK) as linhas do layout do cliente cujos achados
  continuam ativos e, sem layout manual para o achado, todo achado aprovado ou estimado que tenha evidência registrada no
  recorte (`ctx.registrar(evidencia=...)`) e, no Pool, item do Catálogo do modelo. No Pool, toda outra frente vai para a
  aba "Frentes fora da grade" (montar.ps1, piloto 6bbaca0) com valor ou "a apurar", motivo e o que falta: nenhuma frente
  fica sem destino e nada entra no total confirmado sem aprovação. No SK, as pendentes seguem no quadro de pendentes.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
POOL_SCRIPTS = next((AQUI.parents[1] / n / 'scripts' for n in ('montar-sumario-evidencias', 'montar-sumario-evidencias-fiscal') if (AQUI.parents[1] / n / 'scripts').is_dir()), AQUI.parents[1] / 'montar-sumario-evidencias' / 'scripts')
PASTA_DIAG = '2. Diagnóstico'
SK_SUMARIO = {'aba': 'Sumário Executivo', 'tabelas': [
    {'tipo': 'Oportunidade', 'nome': 'TabOportunidades', 'colunas': {'item': 2, 'situacao': 4, 'valor': 5, 'grau': 7, 'base_legal': 8}},
    {'tipo': 'Risco', 'nome': 'TabRiscos', 'colunas': {'item': 2, 'situacao': 4, 'valor': 5, 'grau': 7, 'base_legal': 8}}]}
SK_TERMO = {'aba': 'Termo de Autorização', 'blocos': [
    {'tipo': 'Oportunidade', 'coluna_cabecalho': 'D', 'texto_cabecalho': 'Oportunidade', 'coluna_total': 'C',
     'texto_total': 'TOTAL ESTIMADO AUTORIZADO', 'coluna_autorizacao': 'G', 'coluna_valor': 'H'},
    {'tipo': 'Risco', 'coluna_cabecalho': 'D', 'texto_cabecalho': 'Risco / Item', 'coluna_total': 'C',
     'texto_total': 'TOTAL ESTIMADO AUTORIZADO', 'coluna_autorizacao': 'G', 'coluna_valor': 'H'}]}
NOTA_FORA = ('Frentes do diagnóstico sem linha na grade do Pool (sem item no Catálogo, sem valor defensável ou sem evidência '
             'montada). Não entram no total confirmado, no Termo nem na importação; seguem para validação.')


def termo_sk(modelo):
    """Reconhece os dois cabeçalhos publicados do modelo SK sem alterar seu conteúdo."""
    import copy, openpyxl
    cfg = copy.deepcopy(SK_TERMO)
    wb = openpyxl.load_workbook(modelo, read_only=True, data_only=False)
    try:
        ws = wb[cfg['aba']]
        cabecalhos = {str(r[0] or '').strip() for r in ws.iter_rows(min_col=4, max_col=4, max_row=300, values_only=True)}
        for bloco in cfg['blocos']:
            opcoes = [bloco['texto_cabecalho']] + (['Risco'] if bloco['tipo'] == 'Risco' else [])
            bloco['texto_cabecalho'] = next((x for x in opcoes if x in cabecalhos), bloco['texto_cabecalho'])
    finally:
        wb.close()
    return cfg


def _pool():
    if str(POOL_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(POOL_SCRIPTS))
    import pool
    return pool


def _grade_vazia(arquivo, pool):
    from contextlib import closing
    from openpyxl import load_workbook
    with closing(load_workbook(arquivo, read_only=True)) as wb:
        for r in wb[pool.GRADE].iter_rows(min_row=6, values_only=True):
            if any(r[c - 1] is not None for c in pool.CAMPOS if c - 1 < len(r)):
                return False
    return True


def detectar_modelo(raiz):
    """('Pool' | 'SK', arquivo do modelo ou None)."""
    diag = Path(raiz) / PASTA_DIAG
    candidatos = sorted(p for p in diag.glob('*Planilha de Cálculo das Oportunidades e Riscos*.xlsx') if not p.name.startswith('~$'))
    if candidatos:
        pool = _pool()
        for p in sorted(candidatos, key=lambda x: len(x.name)):
            try:
                if pool.identificar(p) and _grade_vazia(p, pool):
                    return 'Pool', p
            except Exception as erro:          # noqa: BLE001 — modelo ilegível ou de outra versão: tenta o próximo
                print(f'[AVISO] modelo do Pool ignorado ({p.name}): {erro}', file=sys.stderr)
                continue
        return 'Pool', None
    sk = sorted(p for p in diag.glob('Sumário Executivo*.xlsm') if not p.name.startswith('~$'))
    if sk:
        return 'SK', sk[0]
    texto = str(Path(raiz)).casefold()
    return ('Pool' if ' - pool' in texto or re.search(r'projeto\s*\d+', texto) else 'SK'), None


def layout_do_cliente(raiz):
    for p in (Path(raiz) / PASTA_DIAG / '_Análise das consultas' / 'layout.json', Path(raiz) / 'layout.json'):
        if p.is_file():
            return p
    return None


def _catalogo(modelo):
    from contextlib import closing
    from openpyxl import load_workbook
    with closing(load_workbook(modelo, read_only=True)) as wb:
        return {r[0] for r in wb['Catálogo'].values if r and r[0]}


def _aba(nome, usados):
    base = re.sub(r'[\\/*?:\[\]]', '', nome).strip()[:31].rstrip()
    n, k = base, 2
    while n.casefold() in usados:
        sufixo = f' ({k})'
        n, k = base[:31 - len(sufixo)].rstrip() + sufixo, k + 1
    usados.add(n.casefold())
    return n


def montar(registro, raiz, tipo_modelo, modelo, destino, carteira_economica=None, layout_cliente=None):
    """Layout da versão (dict). `destino` é o arquivo final do Sumário (dentro da pasta do cliente)."""
    raiz = Path(raiz)
    econ = {x['id']: x for x in ((carteira_economica or {}).get('itens') or [])}
    ativos = {a['id']: a for a in registro['achados'] if a['status'] != 'cancelado'}
    elegiveis = {i for i, a in ativos.items() if a['status'] == 'aprovado' or (
        a['tipo'] == 'Oportunidade' and (a.get('apresentacao') or {}).get('classe') == 'estimada' and a.get('valor') is not None)}
    # frente pendente em monitoramento (triagem: registrar e seguir) não vai à grade, nem pelo layout manual
    monitor = {i for i, x in econ.items() if (x.get('perspectiva') or {}).get('esforco') == 'registrar_e_seguir'
               and i in ativos and ativos[i]['status'] != 'aprovado'}
    elegiveis -= monitor
    manual = json.loads(Path(layout_cliente).read_text(encoding='utf-8-sig')) if layout_cliente else {}
    catalogo = _catalogo(modelo) if tipo_modelo == 'Pool' and modelo else None
    rel = lambda p: Path(p).resolve().relative_to(raiz.resolve()).as_posix()
    linhas, evidencias, usados, abas, motivos = [], {}, set(), set(), {}
    def documental_revisada(c):
        ev = dict(ativos[c].get('evidencia') or {}, **((manual.get('evidencias') or {}).get(c) or {}))
        return ativos[c].get('revisao_painel') and ev.get('tipo') == 'documental'
    for l in manual.get('linhas') or []:
        revisadas = [c for c in l['componentes'] if c in elegiveis and documental_revisada(c)]
        for c in revisadas:                    # fórmula documental é fixa: com parcela descartada, não fecharia
            motivos[c] = 'Parcela descartada na revisão: a evidência documental não se recalcula; fica fora da grade'
        if revisadas:
            continue
        if all(c in elegiveis for c in l['componentes']):
            linhas.append(dict(l))
            usados.update(l['componentes'])
            abas.add(str(l.get('aba', '')).casefold())
            for c in l['componentes']:
                if c in (manual.get('evidencias') or {}):
                    evidencias[c] = manual['evidencias'][c]
    for i in sorted(elegiveis - usados):
        a, ap = ativos[i], ativos[i].get('apresentacao') or {}
        ev = a.get('evidencia') or {}
        item = ap.get('catalogo') or ap.get('item')
        if i in motivos:
            continue
        if ev.get('tipo') == 'documental' and a.get('revisao_painel'):
            motivos[i] = 'Parcela descartada na revisão: a evidência documental não se recalcula; fica fora da grade'
            continue
        if ev.get('tipo') not in ('consulta', 'documental') or ev.get('aba_origem') not in (a.get('fonte') or {}).get('abas', []):
            motivos[i] = 'Evidência própria desta frente ainda não registrada no recorte'
            continue
        if a['status'] != 'aprovado' and ev.get('tipo') == 'consulta':
            # Papel sem dinâmica: o quadro de pendentes recebe a base filtrada
            # e sua própria aba de evidência. Não inventar uma dinâmica de origem.
            import openpyxl
            wb = openpyxl.load_workbook(a['fonte']['arquivo'], read_only=False, data_only=False)
            try:
                tem_dinamica = bool(wb[ev['aba_origem']]._pivots)
            finally:
                wb.close()
            if not tem_dinamica:
                motivos[i] = 'Evidência documental pela base filtrada, no quadro de pendentes'
                continue
        if tipo_modelo == 'Pool' and (not item or item not in catalogo):
            motivos[i] = 'Sem item correspondente no Catálogo do Pool'
            continue
        titulo = ap.get('titulo') or i
        aba = _aba(f'{i} - {titulo}', abas)
        ev = dict(ev, aba_destino=aba)
        evidencias[i] = ev
        linhas.append({'componentes': [i], 'aba': aba, 'item': item or titulo, 'grau': ap.get('grau') or 'Médio',
                       'esfera': 'Judicial' if (econ.get(i) or {}).get('natureza') == 'nao_pacificado' else 'Administrativo',
                       'situacao': ' '.join(x for x in (titulo + '.', ap.get('premissa') or '') if x).strip(),
                       'recomendacao': ap.get('pendencia') or 'Validar tecnicamente e executar pela via indicada.'})
        usados.add(i)
    for l in linhas:                      # aba da linha simples = aba da evidência (preparar_layout exige)
        c = l['componentes'][0]
        if len(l['componentes']) == 1 and not (evidencias.get(c) or {}).get('aba_destino'):
            evidencias[c] = dict(evidencias.get(c) or {}, aba_destino=l['aba'])
    aprovados_sem_linha = sorted(i for i, a in ativos.items() if a['status'] == 'aprovado' and i not in usados)
    if aprovados_sem_linha:
        raise ValueError('Achado aprovado sem evidência registrada nem linha no layout do cliente: ' + ', '.join(aprovados_sem_linha)
                         + '. Registre a evidência no recorte (ctx.registrar(evidencia=...)) ou a linha no layout do cliente.')
    layout = {'versao': 1, 'modelo': rel(modelo) if modelo else '', 'destino': rel(destino), 'linhas': linhas,
              'evidencias': evidencias}
    if tipo_modelo == 'Pool':
        fora = []
        for i, a in ativos.items():
            if i in usados:
                continue
            ap, e = a.get('apresentacao') or {}, econ.get(i) or {}
            persp = e.get('perspectiva') or {}
            classe = 'a_apurar' if a.get('valor') is None or ap.get('classe') == 'a_apurar' else 'estimada'
            situacao = ('Risco ' + ('estimado' if classe == 'estimada' else 'a apurar') + ' — fora do total confirmado') if a['tipo'] == 'Risco' \
                else ('Identificada — valor a apurar' if classe == 'a_apurar' else 'Oportunidade estimada — fora do total confirmado')
            from carteira_automatica import titulo_de
            fora.append({'id': i, 'tipo': a['tipo'], 'titulo': titulo_de(a, e), 'valor': a.get('valor'),
                         'situacao': situacao,
                         'classificacao': e.get('classificacao') or ('Risco (sem classificação de monetização)' if a['tipo'] == 'Risco' else ''),
                         'via': ' · '.join(x for x in (e.get('como') or ap.get('efeito') or '', persp.get('rotulo_monetizacao') or '',
                                                       persp.get('prazo_texto') or '') if x),
                         'motivo': motivos.get(i) or ('Em monitoramento: prazo não demonstrado; fica fora da grade até a condição de retomada'
                                                      if i in monitor else
                                                      'Sem valor defensável: não há linha com valor na grade' if classe == 'a_apurar'
                                                      else 'Pendente de validação técnica (fora do total confirmado)'),
                         'falta': ap.get('pendencia') or e.get('pendencia_documental') or ''})
        layout.update(frentes_fora_da_grade=fora, nota_frentes_fora_da_grade=NOTA_FORA)
    else:
        layout.update(sumario=manual.get('sumario') or SK_SUMARIO, termo=manual.get('termo') or termo_sk(modelo),
                      abas_remover=manual.get('abas_remover') or [], abas_muito_ocultas=manual.get('abas_muito_ocultas') or [])
    return layout
