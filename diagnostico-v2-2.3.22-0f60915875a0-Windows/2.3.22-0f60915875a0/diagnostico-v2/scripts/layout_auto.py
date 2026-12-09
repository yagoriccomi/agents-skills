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
POOL_SCRIPTS = AQUI.parent / 'sumario' / 'scripts'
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
    """('Pool' | 'SK' | None, arquivo do modelo ou None) — 2.2.13: modelos.resolver. O modelo da pasta do cliente
    quando serve; senão o oficial central do escritório com evidência (materializado em _base/modelo_oficial). Sem
    evidência do escritório: (None, None) e o motivo em _base/modelo_sumario.json — nunca palpite pelo nome da pasta."""
    import modelos
    r = modelos.resolver(raiz)
    return r.get('formato'), (Path(r['arquivo']) if r.get('arquivo') else None)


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


def _fonte_tem_dinamica(a):
    """A consulta de origem do achado tem tabela dinâmica? Com dinâmica, a evidência é a aba dela (tipo consulta)."""
    arq = (a.get('fonte') or {}).get('arquivo')
    if not arq or not Path(arq).exists():
        return True                      # sem como conferir: não inventa evidência
    # 2.2.13: a dinâmica é parte do pacote (xl/pivotTables/*); ler o nome das partes dá a mesma resposta que abrir a
    # pasta inteira no openpyxl (que levava ~2 min numa base de 24 mil linhas da 460).
    # 2.3.16 (caso de referência): pelas relações de cada aba, não pela existência da parte: parte de dinâmica órfã (que
    # nenhuma aba referencia) dava True aqui e False no openpyxl. Ilegível continua True (não inventa evidência).
    try:
        st = Path(arq).stat()
        k = (str(Path(arq).resolve()), st.st_mtime_ns, st.st_size)
        if k not in _CACHE_ABAS:
            _CACHE_ABAS[k] = _abas_com_dinamica_zip(*k)
        abas = _CACHE_ABAS[k]
    except OSError:
        abas = None
    return True if abas is None else any(abas.values())


def _abas_com_dinamica_zip(caminho, mtime_ns, tamanho):
    """{aba: tem dinâmica} pelas relações do pacote (workbook.xml, workbook.xml.rels e a rels de cada aba), sem carregar
    a consulta. None quando o zip não se lê como .xlsx: quem chama cai no openpyxl (mesmo resultado e mesma exceção de
    antes). Proposta da caso de referência (2.3.16): mesmo resultado do openpyxl em todas as abas de 45 arquivos; 0,013 s em
    vez da carga inteira na 011 (40 MB)."""
    import posixpath
    import zipfile
    from xml.etree import ElementTree as ET

    def tag(e):
        return e.tag.rsplit('}', 1)[-1]
    try:
        with zipfile.ZipFile(caminho) as z:
            nomes = set(z.namelist())
            if 'xl/workbook.xml' not in nomes or 'xl/_rels/workbook.xml.rels' not in nomes:
                return None
            wb = ET.fromstring(z.read('xl/workbook.xml'))
            rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
                    if tag(r) == 'Relationship'}
            out = {}
            for sh in wb.iter():
                if tag(sh) != 'sheet':
                    continue
                rid = next((v for k, v in sh.attrib.items() if k.endswith('}id')), None)
                alvo = rels.get(rid) or ''
                alvo = alvo.lstrip('/') if alvo.startswith('/') else posixpath.normpath(posixpath.join('xl', alvo))
                rp = posixpath.join(posixpath.dirname(alvo), '_rels', posixpath.basename(alvo) + '.rels')
                out[sh.get('name')] = rp in nomes and any(
                    tag(r) == 'Relationship' and (r.get('Type') or '').endswith('/relationships/pivotTable')
                    for r in ET.fromstring(z.read(rp)))
            return out
    except Exception as erro:                          # noqa: BLE001 — qualquer leitura falha: o openpyxl decide
        print(f'[AVISO] leitura das dinâmicas indisponível; aplicando leitor alternativo: {type(erro).__name__}', file=sys.stderr)
        return None


_CACHE_ABAS = {}


def _aba_tem_dinamica(arquivo, aba) -> bool:
    """A aba de origem da evidência tem tabela dinâmica? Pelo zip (cache por caminho, data e tamanho); aba que o zip não
    mostra ou zip ilegível: openpyxl, como antes."""
    p = Path(arquivo)
    try:
        st = p.stat()
        k = (str(p.resolve()), st.st_mtime_ns, st.st_size)
        if k not in _CACHE_ABAS:
            _CACHE_ABAS[k] = _abas_com_dinamica_zip(*k)
        abas = _CACHE_ABAS[k]
    except OSError:
        abas = None
    if abas is not None and aba in abas:
        return abas[aba]
    import openpyxl
    wb = openpyxl.load_workbook(arquivo, read_only=False, data_only=False)
    try:
        return bool(wb[aba]._pivots)
    finally:
        wb.close()


def _evidencia_automatica_inviavel(a, pacote):
    """Motivo quando a evidência pela base do achado não se monta (montagem_spec.evidencia_da_base); None se monta ou
    se não há pacote para conferir. 2.2.13 (460, rc3): estimada com cálculo em coluna derivada ausente da base gravada
    derrubava a montagem inteira no Excel."""
    if pacote is None or not a.get('base'):
        return None
    from montagem_spec import evidencia_da_base
    base = Path(a['base'])
    base = base if base.is_absolute() else Path(pacote) / base
    try:
        evidencia_da_base(a, base)
    except (ValueError, OSError, KeyError) as erro:
        return str(erro)
    return None


def _texto_interno_na_base(a, pacote, linhas=2000):
    """Trecho de texto de bastidor na base do achado (vai inteira à aba de evidência documental); None se limpa.
    2.2.16 (454): a coluna de localização da frente trazia "_Análise das consultas/_base/sped/ecd/I250.parquet"."""
    if pacote is None or not a.get('base'):
        return None
    base = Path(a['base'])
    base = base if base.is_absolute() else Path(pacote) / base
    if not base.is_file():
        return None
    from contextlib import closing
    from openpyxl import load_workbook
    from tickets import TEXTO_INTERNO
    try:
        with closing(load_workbook(base, read_only=True, data_only=True)) as wb:
            ws = wb['Base'] if 'Base' in wb.sheetnames else wb.worksheets[0]
            for k, linha in enumerate(ws.iter_rows(values_only=True)):
                if k > linhas:
                    break
                for v in linha:
                    if isinstance(v, str):
                        m = TEXTO_INTERNO.search(v)
                        if m:
                            return v[max(0, m.start() - 40):m.end() + 40]
    except Exception as erro:                             # noqa: BLE001 — base ilegível: a montagem acusa
        print(f'[AVISO] texto de bastidor indisponível na base: {type(erro).__name__}', file=sys.stderr)
        return None
    return None


def montar(registro, raiz, tipo_modelo, modelo, destino, carteira_economica=None, layout_cliente=None, pacote=None,
           excluir=None):
    """Layout da versão (dict). `destino` é o arquivo final do Sumário (dentro da pasta do cliente). Com `pacote`, a
    evidência automática é testada antes (o que não se monta não vai à grade: estimada fica fora, aprovado reprova)."""
    raiz = Path(raiz)
    econ = {x['id']: x for x in ((carteira_economica or {}).get('itens') or [])}
    ativos = {a['id']: a for a in registro['achados'] if a['status'] != 'cancelado'}
    elegiveis = {i for i, a in ativos.items() if a['status'] == 'aprovado' or (
        a['tipo'] == 'Oportunidade' and (a.get('apresentacao') or {}).get('classe') == 'estimada' and a.get('valor') is not None)}
    # frente pendente em monitoramento (triagem: registrar e seguir) não vai à grade, nem pelo layout manual
    monitor = {i for i, x in econ.items() if (x.get('perspectiva') or {}).get('esforco') == 'registrar_e_seguir'
               and i in ativos and ativos[i]['status'] != 'aprovado'}
    elegiveis -= monitor
    # hipótese juridicamente impedida (25/11/2026): valor teórico, nunca linha da grade (a grade soma o total confirmado);
    # quando o Diego a inclui, aparece no quadro fora do total (montagem_spec.pendentes_validacao)
    impedidas = {i for i, a in ativos.items() if (a.get('apresentacao') or {}).get('impedimento')}
    elegiveis -= impedidas
    manual =json.loads(Path(layout_cliente).read_text(encoding='utf-8-sig')) if layout_cliente else {}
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
    seq_abas = {}
    for i in sorted(elegiveis - usados):
        a, ap = ativos[i], ativos[i].get('apresentacao') or {}
        ev = a.get('evidencia') or {}
        if ev.get('origem') == 'base_do_achado':
            # 2.2.19 (453): a frente registrou {'tipo': 'consulta', 'origem': 'base_do_achado'}; a montagem
            # (montagem_spec) e o validador já a tratam como automática pela base: o layout faz o mesmo (documental)
            ev = {'tipo': 'documental', 'origem': 'base_do_achado', 'automatica': True}
        item = ap.get('catalogo') or ap.get('item')
        if item and tipo_modelo != 'Pool':
            from montagem_spec import rotulo_ao_cliente
            item = rotulo_ao_cliente(item) or None   # 2.3.9 (112): chave interna nunca vai à coluna Item do SK; vale o título
        if i in motivos:
            continue
        if excluir and i in excluir and a['status'] != 'aprovado':
            motivos[i] = str(excluir[i])          # evidência que não conferiu na montagem (sumario_pacote, 2.2.13)
            continue
        if ap.get('fora_da_grade') and a['status'] != 'aprovado':
            motivos[i] = str(ap['fora_da_grade'])      # destino declarado pela frente (2.2.13): preservada fora da grade
            continue
        if not ev and not _fonte_tem_dinamica(a):
            # Evidência documental padrão (24/11/2026): achado de papel sem dinâmica (rotina AP_*, apoio) usa a base do
            # próprio achado, refeita a cada versão. 2.2.13 (440): vale também para a estimada elegível (Oportunidade com
            # valor, fora do monitoramento e não impedida), que entra na grade como "estimada, fora do total"
            # (entrega-executiva.md); antes só o aprovado tinha a evidência e as 6 estimadas da 440 sumiam da grade.
            ev = {'tipo': 'documental', 'origem': 'base_do_achado', 'automatica': True}
        if ev.get('origem') == 'base_do_achado':   # automática ou registrada assim pela frente (460, O14_CST72)
            inviavel = _evidencia_automatica_inviavel(a, pacote)
            if inviavel:
                motivos[i] = f'Evidência pela base do achado não se monta ({inviavel}); validar e completar na frente'
                continue
            interno = _texto_interno_na_base(a, pacote)
            if interno:                          # a base iria inteira à aba do cliente com texto de bastidor
                motivos[i] = ('A base do achado traz referência interna de trabalho; a evidência é refeita na frente '
                              'antes de ir ao cliente')
                continue
        if ev.get('tipo') == 'documental' and a.get('revisao_painel') and not ev.get('automatica'):
            motivos[i] = 'Parcela descartada na revisão: a evidência documental não se recalcula; fica fora da grade'
            continue
        if ev.get('tipo') not in ('consulta', 'documental') or (not ev.get('automatica') and ev.get('aba_origem')
                                                                 not in (a.get('fonte') or {}).get('abas', [])):
            motivos[i] = 'Evidência própria desta frente ainda não registrada no recorte'
            continue
        if not ev.get('automatica'):
            from validar_especificacao import _evidencia_incompleta
            inc = _evidencia_incompleta(a, (manual.get('evidencias') or {}).get(i))
            if inc:                            # 2.2.13: o Excel falharia na montagem (440, rc1: sem celula_valor)
                motivos[i] = f'Evidência registrada incompleta ({inc}); validar e completar na frente'
                continue
        if a['status'] != 'aprovado' and ev.get('tipo') == 'consulta':
            # Papel sem dinâmica: o quadro de pendentes recebe a base filtrada
            # e sua própria aba de evidência. Não inventar uma dinâmica de origem.
            tem_dinamica = _aba_tem_dinamica(a['fonte']['arquivo'], ev['aba_origem'])
            if not tem_dinamica:
                motivos[i] = 'Evidência documental pela base filtrada, no quadro de pendentes'
                continue
        if tipo_modelo == 'Pool' and (not item or item not in catalogo):
            motivos[i] = 'Sem item correspondente no Catálogo do Pool'
            continue
        titulo = ap.get('titulo') or i
        # padrão WGM (09/12/2026): "01. Tema" (oportunidade) ou "R01. Tema" (risco), numeração contínua por tipo;
        # só numera a aba que entra na grade, então a oportunidade que o cliente não tem não deixa salto
        serie = 'R' if a['tipo'] == 'Risco' else ''
        seq_abas[serie] = seq_abas.get(serie, 0) + 1
        aba = _aba(f'{serie}{seq_abas[serie]:02d}. {titulo}', abas)
        ev = dict(ev, aba_destino=aba)
        evidencias[i] = ev
        import comunicacao as CO
        prazo_de = CO.prazo_de
        nat = (econ.get(i) or {}).get('natureza', '')
        claro = CO.valido(a)               # P1-28: Situação e Recomendação para o empresário; técnica na aba própria
        linhas.append({'componentes': [i], 'aba': aba, 'item': item or titulo, 'grau': ap.get('grau') or 'Médio',
                       'esfera': 'Judicial' if nat == 'nao_pacificado' else 'Administrativo',
                       'situacao': CO.situacao_sumario(a, nat) if claro else
                       ' '.join(x for x in (titulo + '.', ap.get('premissa') or '') if x).strip(),
                       'recomendacao': CO.recomendacao_sumario(a, prazo_de(econ.get(i))) if claro else
                       (ap.get('pendencia') or 'Validar tecnicamente e executar pela via indicada.'),
                       **({'impedida': True} if ap.get('impedimento') else {})})
        usados.add(i)
    for l in linhas:                      # aba da linha simples = aba da evidência (preparar_layout exige)
        c = l['componentes'][0]
        if len(l['componentes']) == 1 and not (evidencias.get(c) or {}).get('aba_destino'):
            evidencias[c] = dict(evidencias.get(c) or {}, aba_destino=l['aba'])
    aprovados_sem_linha = sorted(i for i, a in ativos.items() if a['status'] == 'aprovado' and i not in usados
                                 and i not in impedidas)     # impedida vai ao quadro fora do total, nunca à grade
    if aprovados_sem_linha:
        raise ValueError('Achado aprovado sem linha na grade: ' + '; '.join(
            f'{i} ({motivos.get(i) or "sem evidência registrada nem linha no layout do cliente"})' for i in aprovados_sem_linha)
            + '. Corrija na frente dona: Rótulo do Catálogo em apresentacao.catalogo, evidência no recorte '
              '(ctx.registrar(evidencia=...)) ou a linha no layout do cliente.')
    layout = {'versao': 1, 'modelo': rel(modelo) if modelo else '', 'destino': rel(destino), 'linhas': linhas,
              'evidencias': evidencias,
              # a montagem decide pelo formato: no SK a estimada vai ao quadro; no Pool fica na grade, marcada
              'formato_modelo': tipo_modelo or 'SK'}
    if tipo_modelo == 'Pool':
        fora = []
        for i, a in ativos.items():
            if i in usados:
                continue
            ap, e = a.get('apresentacao') or {}, econ.get(i) or {}
            persp = e.get('perspectiva') or {}
            classe = 'a_apurar' if a.get('valor') is None or ap.get('classe') == 'a_apurar' else 'estimada'
            situacao = ('Risco ' + ('estimado' if classe == 'estimada' else 'a apurar') + ' — fora do total confirmado') if a['tipo'] == 'Risco' \
                else ('Pendência documental excepcional — não é oportunidade; sem base para estimativa' if classe == 'a_apurar'
                      else 'Oportunidade estimada — fora do total confirmado')
            from carteira_automatica import titulo_de
            import comunicacao as CO
            prazo_de = CO.prazo_de
            claro = CO.valido(a)
            if claro:                              # P1-28: texto ao empresário; a premissa vai à fundamentação técnica
                situacao += '. ' + CO.situacao_sumario(a, e.get('natureza', ''))
            elif ap.get('premissa'):               # 2.2.13: a metodologia da estimativa acompanha a frente preservada
                situacao += '. Base da estimativa: ' + str(ap['premissa']).strip()
            fora.append({'id': i, 'tipo': ('Pendência documental' if classe == 'a_apurar' and a['tipo'] == 'Oportunidade' else a['tipo']),
                         'titulo': titulo_de(a, e), 'valor': a.get('valor'),
                         'situacao': situacao,
                         'classificacao': e.get('classificacao') or ('Risco (sem classificação de monetização)' if a['tipo'] == 'Risco' else ''),
                         'via': ' · '.join(x for x in (e.get('como') or ap.get('efeito') or '', persp.get('rotulo_monetizacao') or '',
                                                       persp.get('prazo_texto') or '') if x),
                         'motivo': motivos.get(i) or ('Em monitoramento: prazo não demonstrado; fica fora da grade até a condição de retomada'
                                                      if i in monitor else
                                                      ((ap.get('sem_base_de_calculo') or 'Sem base para estimativa') if a['tipo'] == 'Oportunidade'
                                                       else 'Sem valor defensável: não há linha com valor na grade') if classe == 'a_apurar'
                                                      else 'Pendente de validação técnica (fora do total confirmado)'),
                         'falta': (CO.recomendacao_sumario(a, prazo_de(e)) if claro else
                                   ap.get('pendencia') or e.get('pendencia_documental') or ''),
                         'fundamentacao': CO.fundamentacao_tecnica(a, fundamento=e.get('fundamento') or '',
                                                                   via=e.get('como') or '')})
        layout.update(frentes_fora_da_grade=fora, nota_frentes_fora_da_grade=NOTA_FORA)
        # P1-28: a fundamentação técnica de todos os itens fica numa aba própria, separada do texto ao empresário
        import comunicacao as CO
        layout['fundamentacao_tecnica'] = [
            {'id': i, 'tipo': a['tipo'], 'titulo': (a.get('apresentacao') or {}).get('titulo') or i,
             'texto': CO.fundamentacao_tecnica(a, fundamento=(econ.get(i) or {}).get('fundamento') or '',
                                               via=(econ.get(i) or {}).get('como') or '')}
            for i, a in ativos.items()]
    else:
        layout.update(sumario=manual.get('sumario') or SK_SUMARIO, termo=manual.get('termo') or termo_sk(modelo),
                      abas_remover=manual.get('abas_remover') or [], abas_muito_ocultas=manual.get('abas_muito_ocultas') or [])
    return layout
