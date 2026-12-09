"""Projeção e conferência do Termo administrativo nos modelos comerciais com essa aba."""
from decimal import Decimal

from layout_auto import termo_sk
from montagem_spec import autorizacao_do_termo


def _centavos(valor):
    return Decimal(str(valor or 0)).quantize(Decimal('0.01'))


def plano(lista, carteira, layout):
    """Cruza somente a seleção final com o registro de autorização do mesmo conjunto de origens."""
    itens = {item['id']: item for item in carteira['itens']}
    por_origens = {}
    for linha in layout.get('linhas', []):
        origens = frozenset(linha.get('componentes', []))
        if origens and linha.get('autorizacao_termo') == 'Sim':
            por_origens.setdefault(origens, []).append(linha)
    resultado = []
    for ponto in lista:
        origens = ponto['origens']
        tipo = ponto['type']
        if (not ponto['totalizar'] or ponto['v'] is None or ponto.get('abatimento')
                or ponto.get('pendente_aceite') or ponto.get('referencia')
                or (tipo == 'Oportunidade' and (ponto['jur'] != 'Pacificado'
                    or str(ponto.get('grade', '')).casefold() in ('alto', 'muito alto')))):
            continue
        parcelas = {}
        for origem, selecionadas in origens.items():
            item = itens[origem]
            parcelas[origem] = [p for p in item['parcelas'] if p['id'] in selecionadas]
        if any(not pp or {p['id'] for p in pp} != set(origens[k])
               or itens[k].get('impedida') or itens[k].get('economia_futura')
               or any(p.get('classe') != 'confirmada' or p.get('valor') is None for p in pp)
               for k, pp in parcelas.items()):
            continue
        autorizacao = {'autorizacao_termo': 'Não', 'decisao_autorizacao': None}
        anteriores = por_origens.get(frozenset(origens), [])
        if len(anteriores) > 1:
            raise ValueError('Termo com autorizações duplicadas para a mesma origem')
        if anteriores and all(set(ids) == {p['id'] for p in itens[k]['parcelas']}
                              and not itens[k].get('revisao_material') for k, ids in origens.items()):
            registro = {**anteriores[0], 'grau': ponto.get('grade'), 'classificacao': ponto['jur']}
            autorizacao = autorizacao_do_termo(registro, tipo)
        resultado.append(dict(id=ponto['id'], numero=ponto['ordem'], tipo=tipo,
                              titulo=ponto['title'], escopo=ponto['rec'], grau=ponto.get('grade'),
                              valor=ponto['v'], **autorizacao))
    return resultado


def configurar(fonte, lista, carteira, layout, modelo):
    try:
        cfg = termo_sk(fonte)
    except KeyError as e:
        if str(modelo).casefold() in ('sk', 'jp') or fonte.suffix.lower() == '.xlsm':
            raise ValueError('Termo ausente no modelo comercial SK/JP') from e
        return {'aplicavel': False}
    return {'aplicavel': True, **cfg, 'linhas': plano(lista, carteira, layout)}


def _colunas(bloco):
    return tuple(bloco[k] for k in ('coluna_cabecalho', 'coluna_total',
                                    'coluna_autorizacao', 'coluna_valor'))


def _blocos(ws, cfg):
    valores = ws.Range('C1:D300').Value2
    resultado = []
    for bloco in cfg['blocos']:
        if _colunas(bloco) != ('D', 'C', 'G', 'H'):
            raise ValueError('Colunas desconhecidas no Termo')
        cab = [n for n, (_, d) in enumerate(valores, 1)
               if str(d or '').strip() == bloco['texto_cabecalho']]
        if len(cab) != 1:
            raise ValueError('Cabeçalho do Termo ausente ou duplicado para ' + bloco['tipo'])
        fim = next((n for n in range(cab[0]+1, len(valores)+1)
                    if str(valores[n-1][0] or '').startswith(bloco['texto_total'])), None)
        if fim is None or fim <= cab[0]+1:
            raise ValueError('Área de preenchimento do Termo inválida para ' + bloco['tipo'])
        resultado.append((cab[0], fim, bloco['tipo']))
    if len({x[1] for x in resultado}) != len(resultado):
        raise ValueError('Blocos sobrepostos no modelo do Termo')
    return sorted(resultado, reverse=True)


def _linhas(config, tipo):
    return [linha for linha in config['linhas'] if linha['tipo'] == tipo]


def _celulas(item):
    colunas = ((item['escopo'], item['grau']) if item['tipo'] == 'Oportunidade'
               else (None, item['escopo']))
    return item['numero'], item['titulo'], *colunas, item['autorizacao_termo']


def montar(b, config, moeda):
    if not config['aplicavel']:
        return
    ws = b.Worksheets(config['aba'])
    for cab, fim, tipo in _blocos(ws, config):
        linhas = _linhas(config, tipo)
        vagas = max(1, len(linhas))
        inicio = cab + 1
        atual = fim - inicio
        # Apaga inclusive os "Sim" e as fórmulas de modelo que usam as tabelas antigas.
        ws.Range(f'C{inicio}:H{fim-1}').ClearContents()
        if atual > vagas:
            ws.Rows(f'{inicio+vagas}:{fim-1}').Delete()
        elif atual < vagas:
            for linha in range(fim, inicio + vagas):
                ws.Rows(f'{linha-1}:{linha-1}').Copy()
                ws.Rows(f'{linha}:{linha}').Insert(Shift=-4121)
            b.Application.CutCopyMode = False
        for n, item in enumerate(linhas, inicio):
            ws.Range(f'C{n}:G{n}').Value2 = (_celulas(item),)
            ws.Range(f'H{n}').Formula = f'=IF($G{n}="Sim",\'Sumário Executivo\'!F{item["numero"]+6},"")'
            campo = ws.Range(f'G{n}')
            campo.Locked = False
        ultima = inicio + vagas
        ws.Range(f'H{ultima}').Formula = f'=SUM(H{inicio}:H{ultima-1})'
        ws.Range(f'H{inicio}:H{ultima}').NumberFormat = moeda
        ws.Range(f'C{inicio}:G{ultima-1}').Rows.AutoFit()


def conferir(b, config):
    if not config['aplicavel']:
        return {'aplicavel': False}
    ws = b.Worksheets(config['aba'])
    relatorio = {'aplicavel': True, 'itens': [], 'totais_autorizados': {}}
    for cab, fim, tipo in _blocos(ws, config):
        linhas = _linhas(config, tipo)
        dados = ws.Range(f'C{cab+1}:H{fim-1}').Value2
        if len(dados) != max(len(linhas), 1) or (not linhas and any(x not in ('', None) for x in dados[0])):
            raise ValueError('Termo com linhas residuais ou ausentes em ' + tipo)
        total = Decimal('0.00')
        for r, (linha, item) in enumerate(zip(dados, linhas), cab+1):
            aut = item['autorizacao_termo']
            formula = ws.Range(f'H{r}').Formula
            if (linha[:5] != _celulas(item) or ws.Range(f'G{r}').Validation.Type != 3
                    or not isinstance(formula, str) or f'!F{item["numero"]+6}' not in formula
                    or f'$G{r}="Sim"' not in formula):
                raise ValueError('Linha do Termo diverge da seleção ou autorização de ' + item['id'])
            autorizado = aut == 'Sim'
            if autorizado and _centavos(linha[5]) == _centavos(item['valor']):
                total += _centavos(item['valor'])
            elif autorizado or linha[5] not in ('', None):
                raise ValueError('Valor indevido no Termo para ' + item['id'])
            relatorio['itens'].append(dict(id=item['id'], numero=item['numero'], tipo=tipo,
                                           autorizacao=aut, decisao=item['decisao_autorizacao']))
        if not ws.Range(f'H{fim}').HasFormula or _centavos(ws.Range(f'H{fim}').Value2) != total:
            raise ValueError('Total autorizado no Termo não confere para ' + tipo)
        relatorio['totais_autorizados'][tipo] = float(total)
    relatorio['itens'].sort(key=lambda i: i['numero'])
    return relatorio
