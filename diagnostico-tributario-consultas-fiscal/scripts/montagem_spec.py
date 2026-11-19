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
        sobre = list(ap.get('sobreposicao') or []) + ([ap['sobreposicao_externa']] if ap.get('sobreposicao_externa') else [])
        linhas.append({'id': a['id'], 'tipo': a['tipo'], 'classe': ap['classe'], 'rotulo_classe': ROTULO_CLASSE[ap['classe']],
                       'titulo': ap['titulo'], 'periodo': ap['periodo'], 'valor': a['valor'], 'valor_texto': valor_txt,
                       'grau': ap['grau'], 'premissa': ap['premissa'], 'pendencia': ap['pendencia'], 'documentos': docs,
                       'efeito': ap.get('efeito', ''),
                       'sobreposicao': ('Possível sobreposição com ' + ', '.join(sobre) + ': fora de qualquer subtotal conjunto até a conciliação') if sobre else '',
                       'referencia': ap.get('catalogo') or ('Papel de trabalho: ' + ap['papel_trabalho'] + ' (mapeamento no catálogo pendente)')})
    ordem = {'Oportunidade': 0, 'Risco': 1}
    linhas.sort(key=lambda l: (ordem[l['tipo']], l['classe'] != 'estimada', -(l['valor'] or 0)))
    return linhas


def preparar_layout(spec, raiz, saida, registro, especificacao, pacote=None):
    ativos = {a['id']: a for a in registro['achados'] if a['status'] == 'aprovado'}
    cancelados = spec.get('cancelados', [])
    if len(set(cancelados)) != len(cancelados) or not set(cancelados) <= ativos.keys():
        raise ValueError('Cancelamento deve identificar componentes aprovados distintos')
    for id in cancelados:
        del ativos[id]
    linhas, usados, nomes = [], set(), set()
    fontes_verificadas = set()
    numeros = {'Oportunidade': 0, 'Risco': 0}
    for layout in spec['linhas']:
        ids = layout['componentes']
        if not ids or len(ids) != len(set(ids)) or set(ids) & usados: raise ValueError('Componente duplicado')
        componentes = []
        for id in ids:
            if id not in ativos: raise ValueError(f'{id}: pendente, cancelado ou ausente; não pode integrar o total')
            a = dict(ativos[id])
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
        valor = dinheiro(sum(Decimal(str(c['valor'])) for c in componentes))
        nova = dict(layout, tipo=tipo, numero=numeros[tipo], valor=valor, componentes=componentes)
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
    if usados != set(ativos): raise ValueError(f'Achados aprovados sem linha: {sorted(set(ativos)-usados)}')
    totais = {t: dinheiro(sum(Decimal(str(l['valor'])) for l in linhas if l['tipo'] == t)) for t in numeros}
    for tipo in numeros:
        retirado = sum(Decimal(str(a['valor'])) for a in registro['achados'] if a['id'] in cancelados and a['tipo'] == tipo)
        if dinheiro(Decimal(str(totais[tipo])) + retirado) != registro['totais'][tipo]:
            raise ValueError('Totais de layout diferentes do registro')
    tipos = {l['tipo'] for l in linhas}
    tabelas = spec['sumario']['tabelas']
    if len(tabelas) != len(tipos) or {t['tipo'] for t in tabelas} != tipos or len({t['nome'].casefold() for t in tabelas}) != len(tabelas):
        raise ValueError('Sumário exige uma tabela distinta por tipo ativo')
    if spec.get('termo'):
        blocos = [b['tipo'] for b in spec['termo']['blocos']]
        if not tipos <= set(blocos) or len(blocos) != len(set(blocos)):
            raise ValueError('Termo exige um bloco por tipo ativo')
    pendentes = pendentes_validacao(registro)
    montagem = {'versao': 1, 'cancelados': cancelados, 'especificacao': str(Path(especificacao).resolve()),
        'pendentes_validacao': pendentes, 'quadro_pendentes': dict({'titulo': TITULO_PENDENTES}, **spec['sumario'].get('pendentes', {})),
        'modelo': str(caminho(raiz, spec['modelo'])), 'destino': str(caminho(raiz, spec['destino'])),
        'candidato': str(saida / ('candidato' + Path(spec['destino']).suffix)), 'registro': str((pacote or saida) / 'achados.json'),
        'conferencia': str(saida / 'conferencia.json'), 'sumario': spec['sumario'], 'termo': spec.get('termo'),
        'abas_remover': spec.get('abas_remover', []), 'abas_muito_ocultas': spec.get('abas_muito_ocultas', []),
        'linhas': linhas, 'totais': totais}
    if Path(montagem['modelo']) == Path(montagem['candidato']) or Path(montagem['destino']) == Path(montagem['candidato']):
        raise ValueError('Candidato deve ser diferente do modelo e do destino')
    salvar_json(saida / 'montagem.json', montagem)
    return montagem


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('especificacao'); args = p.parse_args()
    m = montar_spec(args.especificacao)
    print(json.dumps({'totais': m['totais'], 'linhas': len(m['linhas'])}, ensure_ascii=False))
