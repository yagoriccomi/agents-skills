"""Etapa B/C: transforma o registro e as decisões de layout em montagem.json.

Não lê consultas nem recalcula tributos. IDs de origem permanecem estáveis;
numeração de apresentação e agrupamentos pertencem à especificação do cliente.
"""
import argparse
import hashlib
from decimal import Decimal
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato import carregar_spec, caminho, dinheiro, salvar_json, parametros_analise, versao_arquivo, hash_base, origens_consulta
from frentes import estado_cobertura, faixa_cobertura


def montar_spec(especificacao):
    spec, raiz, saida = carregar_spec(especificacao)
    registro = json.loads((saida / 'achados.json').read_text(encoding='utf-8-sig'))
    if registro['especificacao'] != str(Path(especificacao).resolve()) or registro['data_analise'] != spec['data_analise']:
        raise ValueError('Registro pertence a outra especificação/data; executar a etapa A correta')
    if registro.get('parametros_analise') != parametros_analise(spec) or 'documentos' not in registro:
        raise ValueError('Parâmetros de análise alterados ou registro anterior ao controle: repetir etapa A')
    if not registro.get('motor_sha256'):
        raise ValueError('Registro sem identificação do motor de análise')
    for relativo, versao in registro['documentos'].items():
        arquivo = caminho(raiz, relativo)
        if not arquivo.is_file() or versao_arquivo(arquivo) != versao:
            raise ValueError(f'Documento alterado: {relativo}; repetir etapa A')
    if registro.get('recortes_sha256') and registro['recortes_sha256'] != hashlib.sha256(caminho(raiz, spec['recortes']).read_bytes()).hexdigest():
        raise ValueError('Recortes mudaram: repetir etapa A')
    for codigo, fonte in registro['fontes'].items():
        origens = [p.resolve() for p in origens_consulta(raiz, spec['consultas'][codigo]['arquivo'], saida)]
        if origens != [Path(fonte['arquivo'])]:
            raise ValueError('Seleção de origem mudou: repetir etapa A')
        st = origens[0].stat()
        identidade = [fonte['arquivo'], spec['consultas'][codigo]['aba_base'], st.st_size, st.st_mtime_ns]
        if hashlib.sha256(json.dumps(identidade).encode()).hexdigest() != fonte['versao']:
            raise ValueError('Consulta mudou: repetir etapa A')
    return preparar_layout(spec, raiz, saida, registro, Path(especificacao))


TITULO_PENDENTES = 'Oportunidades estimadas e identificadas — pendentes de validação (fora do total confirmado)'
ROTULO_CLASSE = {'estimada': 'Oportunidade estimada — pendente de validação',
                 'a_apurar': 'Oportunidade identificada — valor a apurar'}


def formatar_reais(v):
    s = f'{Decimal(str(v)):,.2f}'
    return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')


def pendentes_validacao(registro):
    """Linhas do quadro de pendentes do Sumário (regra de 16/11/2026).

    Inclusão automática: achado pendente com apresentacao.classe estimada ou a_apurar.
    Não somam ao total confirmado nem entre si quando houver sobreposição declarada.
    """
    linhas = []
    classificacao = classificacao_da_carteira(registro)
    perspectiva = perspectiva_da_carteira(registro)
    for a in registro['achados']:
        ap = a.get('apresentacao') or {}
        if a['status'] != 'pendente' or ap.get('classe') not in ROTULO_CLASSE:
            continue
        if ap['classe'] == 'a_apurar':
            valor_txt = 'A apurar — ' + ap['destrava']
        elif ap.get('faixa'):
            valor_txt = f"{formatar_reais(a['valor'])} (faixa {formatar_reais(ap['faixa'][0])} a {formatar_reais(ap['faixa'][1])})"
        else:
            valor_txt = formatar_reais(a['valor'])
        for s in ap.get('subtotais') or []:
            valor_txt += f"; {s['rotulo']}: {formatar_reais(s['valor'])}"
        docs = '; '.join(f"{d['documento']} (conferir: {d['conferir']})" for d in ap.get('documentos') or [])
        if len(docs) > 4000:
            docs = f"{len(ap.get('documentos') or [])} documentos identificados na Lista de documentos.xlsx desta versão, por chave/nota, parcela e condição. A base detalhada da evidência acompanha o Sumário."
        sobre = list(ap.get('sobreposicao') or []) + ([ap['sobreposicao_externa']] if ap.get('sobreposicao_externa') else [])
        linhas.append({'id': a['id'], 'tipo': a['tipo'], 'classe': ap['classe'], 'rotulo_classe': ('Risco estimado — fora do confirmado' if a['tipo'] == 'Risco' and ap['classe'] == 'estimada' else 'Risco a apurar' if a['tipo'] == 'Risco' else ROTULO_CLASSE[ap['classe']]),
                       'base_recortada': a['base'], 'calculo': a.get('calculo'), 'fonte_original': a.get('fonte'),
                       'titulo': ap['titulo'], 'periodo': ap['periodo'], 'valor': a['valor'], 'valor_texto': valor_txt,
                       'grau': classificacao.get(a['id']) or ap['grau'], 'premissa': ap['premissa'], 'pendencia': ap['pendencia'], 'documentos': docs,
                       # A perspectiva de monetização (19/11/2026) vai na coluna de efeito: é informação independente do estado técnico.
                       'efeito': ' '.join(x for x in (ap.get('efeito', ''), perspectiva.get(a['id'], {}).get('frase', '')) if x),
                       'monetizacao': perspectiva.get(a['id'], {}).get('monetizacao'), 'esforco': perspectiva.get(a['id'], {}).get('esforco'),
                       'sobreposicao': ('Possível sobreposição com ' + ', '.join(sobre) + ': fora de qualquer subtotal conjunto até a conciliação') if sobre else '',
                       'referencia': ap.get('catalogo') or ('Papel de trabalho: ' + ap['papel_trabalho'] + ' (mapeamento no catálogo pendente)')})
    ordem = {'Oportunidade': 0, 'Risco': 1}
    linhas.sort(key=lambda l: (ordem[l['tipo']], l['classe'] != 'estimada', -(l['valor'] or 0)))
    return linhas


def perspectiva_da_carteira(registro):
    """Perspectiva de monetização por achado (carteira do registro): frase ao cliente, estado e esforço decidido.
    Versão sem a triagem devolve vazio e o quadro sai como antes."""
    import monetizacao
    return {x['id']: {'frase': monetizacao.frase(x['perspectiva']), 'monetizacao': x['perspectiva']['monetizacao'],
                      'esforco': x['perspectiva']['esforco']}
            for x in (registro.get('carteira') or {}).get('itens', []) if x.get('perspectiva')}


NAO_PACIFICADO = 'Não pacificado'
MARCA_ESTIMADA = ' — estimada, fora do total'      # vai na coluna de classificação; montar.ps1 soma só o que não a traz


def classificacao_da_carteira(registro):
    """Rótulo que vai ao cliente por achado: "Pacificado" ou "Não pacificado" (regra de 18/11/2026). Vem da carteira gravada no
    registro; versão sem carteira devolve vazio e a montagem mantém o grau do layout, como antes."""
    return {x['id']: x['classificacao'] for x in (registro.get('carteira') or {}).get('itens', []) if x.get('classificacao')}


def autorizacao_do_termo(layout, tipo):
    """Autorização no Termo: NENHUMA linha nasce autorizada (nem por grau de risco, nem pelo padrão do modelo).

    O padrão é "Não" e significa "sem decisão expressa registrada" (provisório), não rejeição. "Sim" exige `autorizacao_termo: "Sim"` e
    `decisao_autorizacao {por, data (AAAA-MM-DD), referencia}` no layout. Tese judicial (grau Alto) não entra na autorização administrativa.
    """
    aut, dec = layout.get('autorizacao_termo'), layout.get('decisao_autorizacao')
    ident = layout.get('item') or layout.get('aba')
    if aut not in (None, 'Sim', 'Não'):
        raise ValueError(f"{ident}: autorizacao_termo deve ser 'Sim' ou 'Não', não {aut!r}")
    if aut != 'Sim':
        return {'autorizacao_termo': 'Não', 'decisao_autorizacao': None}
    if tipo == 'Oportunidade' and (layout.get('grau') in ('Alto', NAO_PACIFICADO) or layout.get('classificacao') == NAO_PACIFICADO):
        raise ValueError(f"TERMO-ALTO-NAO-AUTORIZAVEL: {ident} é tese judicial (grau Alto) e não entra na autorização administrativa")
    faltam = [c for c in ('por', 'data', 'referencia') if not str((dec or {}).get(c) or '').strip()]
    if faltam or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(dec['data'])):
        raise ValueError(f"TERMO-AUTORIZACAO-SEM-DECISAO: {ident} só vai 'Sim' com decisao_autorizacao {{por, data AAAA-MM-DD, referencia}} registrada; faltam/invalidos: {faltam or ['data']}")
    return {'autorizacao_termo': 'Sim', 'decisao_autorizacao': {c: str(dec[c]).strip() for c in ('por', 'data', 'referencia')}}


def preparar_layout(spec, raiz, saida, registro, especificacao, pacote=None):
    ativos = {a['id']: a for a in registro['achados'] if a['status'] == 'aprovado'}
    cancelados = spec.get('cancelados', [])
    if len(set(cancelados)) != len(cancelados) or not set(cancelados) <= ativos.keys():
        raise ValueError('Cancelamento deve identificar componentes aprovados distintos')
    for id in cancelados:
        del ativos[id]
    # Estimadas (18/11/2026): oportunidade pendente com valor entra na tabela principal quando o layout a lista, com aba de
    # evidência própria. Fica marcada, fora do total confirmado e fora do Termo. Sem linha no layout, segue no quadro inferior.
    estimaveis = {a['id']: a for a in registro['achados'] if a['status'] == 'pendente' and a['tipo'] == 'Oportunidade'
                  and (a.get('apresentacao') or {}).get('classe') == 'estimada' and a.get('valor') is not None}
    linhas, usados, nomes = [], set(), set()
    classificacao = classificacao_da_carteira(registro)
    frase_judicial = {x['id']: x['judicial_frase'] for x in (registro.get('carteira') or {}).get('itens', []) if x.get('judicial_frase')}
    perspectiva = perspectiva_da_carteira(registro)
    fontes_verificadas = set()
    numeros = {'Oportunidade': 0, 'Risco': 0}
    for layout in spec['linhas']:
        ids = layout['componentes']
        if not ids or len(ids) != len(set(ids)) or set(ids) & usados: raise ValueError('Componente duplicado')
        componentes = []
        for id in ids:
            origem = ativos if id in ativos else estimaveis
            if id not in origem: raise ValueError(f'{id}: pendente, cancelado ou ausente; não pode integrar o total')
            a = dict(origem[id])
            ev = dict(a.get('evidencia') or {})
            ev.update(spec.get('evidencias', {}).get(id, {}))
            if ev.get('tipo') not in ('consulta', 'documental') or ev.get('aba_origem') not in a['fonte']['abas']:
                raise ValueError(f'{id}: origem da evidência ausente ou inválida no layout')
            if pacote:
                fonte = caminho(pacote, a['fonte']['copia'])
                if a['consulta'] not in fontes_verificadas:
                    if hash_base(fonte) != a['fonte']['sha256']:
                        raise ValueError(f'{id}: cópia da consulta diverge da versão salva')
                    fontes_verificadas.add(a['consulta'])
                a['base'] = str(caminho(pacote, a['base']))
            else:
                fonte = Path(a['fonte']['arquivo'])
            if ev['tipo'] == 'consulta' and hash_base(caminho(raiz, a['base'])) != a.get('base_sha256'):
                raise ValueError(f'{id}: base recortada diferente do registro')
            ev['arquivo'] = str(fonte)
            a['evidencia'] = ev
            a['aba'] = ev['aba_destino']
            a['base_aba'] = 'Base ' + id
            a['tabela'] = 'Base_' + id
            componentes.append(a)
        tipos = {c['tipo'] for c in componentes}
        if len(tipos) != 1: raise ValueError('Não agrupar oportunidade e risco')
        tipo = tipos.pop(); numeros[tipo] += 1
        # Classificação que vai ao cliente: só "Pacificado" ou "Não pacificado", vinda da carteira. Vai em campo próprio
        # (`classificacao`); o `grau` do layout não muda de significado. montar.ps1 escreve a classificação quando ela existe.
        rotulos = {classificacao.get(c['id']) for c in componentes}
        rotulo = None
        if tipo == 'Oportunidade' and None not in rotulos:
            if len(rotulos) > 1:
                raise ValueError(f"{layout.get('item') or layout.get('aba')}: não agrupar pacificado com não pacificado na mesma linha")
            rotulo = rotulos.pop()
        estimada = {c['id'] in estimaveis for c in componentes}
        if len(estimada) != 1:
            raise ValueError(f"{layout.get('item') or layout.get('aba')}: não agrupar confirmada e estimada na mesma linha")
        estimada = estimada.pop()
        if estimada:
            if layout.get('autorizacao_termo') == 'Sim':
                raise ValueError(f"TERMO-ESTIMADA-NAO-AUTORIZAVEL: {layout.get('item') or layout.get('aba')} é estimada e não entra no Termo")
            rotulo = (rotulo or str(layout.get('grau') or '')) + MARCA_ESTIMADA
        valor = dinheiro(sum(Decimal(str(c['valor'])) for c in componentes))
        nova = dict(layout, tipo=tipo, numero=numeros[tipo], valor=valor, componentes=componentes, classificacao=rotulo, estimada=estimada)
        frases = []
        for c in componentes:        # verificação judicial da tese aparece sozinha na situação da linha
            f = frase_judicial.get(c['id'])
            if f and f not in frases:
                frases.append(f)
        for c in componentes:        # perspectiva de monetização (janela de 6 meses e prazo), também nas estimadas da tabela principal
            f = perspectiva.get(c['id'], {}).get('frase')
            if f and f not in frases:
                frases.append(f)
        if frases:
            nova['situacao'] = (str(layout.get('situacao') or '').rstrip() + ' ' + ' '.join(frases)).strip()
        nova.update({'autorizacao_termo': 'Não', 'decisao_autorizacao': None} if estimada
                    else autorizacao_do_termo(dict(layout, classificacao=rotulo), tipo))
        locais = [nova['aba']] + [c['aba'] for c in componentes] + [c['base_aba'] for c in componentes]
        if len(componentes) == 1 and nova['aba'] == componentes[0]['aba']: locais.pop(1)
        for nome in locais:
            if not nome or len(nome) > 31 or re.search(r'[\\/*?:\[\]]', nome): raise ValueError(f'Aba inválida: {nome}')
            # Linha simples usa a própria evidência; grupo ganha uma aba de soma.
            if nome in nomes: raise ValueError(f'Aba repetida: {nome}')
            nomes.add(nome)
        if len(componentes) == 1 and nova['aba'] != componentes[0]['aba']:
            raise ValueError('Linha simples deve apontar para a própria evidência')
        usados.update(ids); linhas.append(nova)
    # O Termo espelha as primeiras linhas da tabela do Sumário: as estimadas vão para o fim (ordem estável) e a numeração segue essa ordem.
    linhas.sort(key=lambda l: l['estimada'])
    contagem = {'Oportunidade': 0, 'Risco': 0}
    for l in linhas:
        contagem[l['tipo']] += 1
        l['numero'] = contagem[l['tipo']]
    if usados - set(estimaveis) != set(ativos): raise ValueError(f'Achados aprovados sem linha: {sorted(set(ativos)-usados)}')
    totais = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t and not l['estimada'])) for t in numeros}
    totais_tabela = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t)) for t in numeros}
    for tipo in numeros:
        retirado = sum(Decimal(str(a['valor'])) for a in registro['achados'] if a['id'] in cancelados and a['tipo'] == tipo)
        if dinheiro(Decimal(str(totais[tipo])) + retirado) != registro['totais'][tipo]:
            raise ValueError('Totais de layout diferentes do registro')
    tipos = {l['tipo'] for l in linhas}
    tabelas = spec['sumario']['tabelas']
    if not tipos <= {t['tipo'] for t in tabelas} or len({t['tipo'] for t in tabelas}) != len(tabelas) or len({t['nome'].casefold() for t in tabelas}) != len(tabelas):
        raise ValueError('Sumário exige uma tabela distinta por tipo ativo')
    if spec.get('termo'):
        blocos = [b['tipo'] for b in spec['termo']['blocos']]
        if not tipos <= set(blocos) or len(blocos) != len(set(blocos)):
            raise ValueError('Termo exige um bloco por tipo ativo')
    pendentes = [p for p in pendentes_validacao(registro) if p['id'] not in usados]     # a estimada que foi para a tabela não se repete no quadro
    for p in pendentes:
        if p.get('base_recortada'):
            base = caminho(pacote or raiz, p['base_recortada'])
            ach = next(a for a in registro['achados'] if a['id'] == p['id'])
            if not base.is_file() or hash_base(base) != ach.get('base_sha256'):
                raise ValueError(f"{p['id']}: base pendente ausente ou diferente do registro")
            p['base_recortada'] = str(base)
    montagem = {'versao': 1, 'raiz_cliente': str(raiz), 'cancelados': cancelados, 'especificacao': str(Path(especificacao).resolve()),
        'pendentes_validacao': pendentes, 'quadro_pendentes': dict({'titulo': TITULO_PENDENTES}, **spec['sumario'].get('pendentes', {})),
        'modelo': str(caminho(raiz, spec['modelo'])), 'destino': str(caminho(raiz, spec['destino'])),
        'candidato': str(saida / ('candidato' + Path(spec['destino']).suffix)), 'registro': str((pacote or saida) / 'achados.json'),
        'conferencia': str(saida / 'conferencia.json'), 'sumario': spec['sumario'], 'termo': spec.get('termo'),
        'abas_remover': spec.get('abas_remover', []), 'abas_muito_ocultas': spec.get('abas_muito_ocultas', []),
        'linhas': linhas, 'totais': totais, 'totais_tabela': totais_tabela,
        'cobertura': {'estado': estado_cobertura(registro), 'faixa': faixa_cobertura(registro)}}
    if Path(montagem['modelo']) == Path(montagem['candidato']) or Path(montagem['destino']) == Path(montagem['candidato']):
        raise ValueError('Candidato deve ser diferente do modelo e do destino')
    salvar_json(saida / 'montagem.json', montagem)
    return montagem


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('especificacao'); args = p.parse_args()
    m = montar_spec(args.especificacao)
    print(json.dumps({'totais': m['totais'], 'linhas': len(m['linhas'])}, ensure_ascii=False))
