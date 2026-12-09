"""Contrato estrutural das saídas dos tickets (2.3.10; CLIENTE_910 119: as frentes 13, 14 e 27 gravaram `frentes` como objeto, o
aceite delas passou e o aceite da 27 — lendo a saída da 14 — derrubou o supervisor).

O que o motor espera de `saidas/NN/julgamento.json` e `saidas/NN/checklist.json`: tipo de cada campo, tipo dos elementos
e campos obrigatórios dos objetos (levantado dos consumidores: tickets._juntar_julgamento, montar_especificacao, frentes,
carteira, familias, checklist_execucao; e conferido contra 442 saídas reais das empresas homologadas). Três usos:

- `validar_saida(pasta, nn)`: itens estruturados (tipo CONTRATO_SAIDA, arquivo, campo, produtor) da própria saída —
  o aceite do produtor reprova e a junção (90) recusa citando o ticket dono;
- `higienizar(julgamento)`: o que outro ticket lê de uma saída alheia — só as partes que cumprem o contrato, para que uma
  saída inválida de outra frente nunca derrube o aceite de quem não a produziu (quem responde é o dono, no aceite dele);
- `invalidas(tr)`: {ticket: itens} de todas as saídas abaixo de 90 (diagnóstico do supervisor e da junção).

Valor vazio (None, [], {}) vale como ausente: `consultas: []` é o mesmo que não gravar.
"""
from __future__ import annotations

import json
from pathlib import Path

NUM = (int, float)


def _tipo(v) -> str:
    return {dict: 'objeto', list: 'lista', str: 'texto', bool: 'booleano', int: 'número', float: 'número',
            type(None): 'nulo'}.get(type(v), type(v).__name__)


# campo -> (tipo do campo, regra dos elementos/valores, campos obrigatórios do elemento, tipos opcionais por campo do elemento)
# 'objeto*' = dict de id -> elemento; 'lista' = lista de elementos
ESQUEMA = {
    'frentes': ('lista', dict, {'chave': str}, {'achado_id': (str, type(None)), 'destino': (str,), 'titulo': (str,),
                                               'consulta': (str, type(None)), 'sobreposicao': (list,),
                                               'valor_preliminar': NUM + (type(None),), 'motivo': (str, dict),
                                               'elegibilidade_juridica': (dict,), 'detalhe': (str,)}),
    'limitacoes': ('lista', str, {}, {}),
    'arquivos_analise': ('lista', (str, dict), {}, {}),
    'arquivos_triagem_por_linha': ('lista', (str, dict), {}, {}),
    'consultas_esperadas': ('lista', str, {}, {}),
    'triagens_por_linha': ('lista', dict, {'arquivo': str, 'aba': str}, {}),
    'consultas': ('objeto*', dict, {'arquivo': str}, {'aba_base': (str,), 'coluna_periodo': (str, type(None))}),
    'consultas_inventario': ('objeto*', dict, {'estado': str}, {'frentes': (list,), 'achados': (list,), 'achado': (str,),
                                                               'motivo': (dict, str), 'verificacao': (dict,)}),
    'consultas_nao_analisadas': ('objeto*', str, {}, {}),
    'familias': ('objeto*', dict, {}, {}),
    'carteira': ('objeto*', dict, {}, {}),
    'indicios_descartados': ('objeto*', dict, {}, {}),
    'indicios_pendentes': ('objeto*', dict, {}, {}),
    'processos_judiciais': ('objeto*', dict, {}, {}),
    'resultados_checklist': ('objeto*', (dict, str, list), {}, {}),
    'painel': ('objeto*', (list, dict), {}, {}),
    'parametros_uf': ('objeto*', (list, dict), {}, {}),
    'perfil': ('objeto', None, {}, {}),
    'escopo': ('livre', None, {}, {}),
    'materialidade': ('livre', None, {}, {}),
    'descoberta_consultas': ('livre', None, {}, {}),
}
ESQUEMA_CHECKLIST = {
    'pontos': ('objeto*', dict, {}, {}),
    'trilhas': ('objeto*', str, {}, {}),
    'transferencias': ('lista', (dict, str), {}, {}),
}
VAZIOS = (None, [], {}, '')


def _amostra(v) -> str:
    try:
        t = json.dumps(v, ensure_ascii=False)
    except (TypeError, ValueError):
        t = str(v)
    return t if len(t) <= 90 else t[:87] + '...'


def _erros_campo(campo, v, regra) -> list:
    """[(caminho, mensagem)] do campo contra a regra; vazio = cumpre."""
    forma, elem, obrig, opc = regra
    if v in VAZIOS or forma == 'livre':
        return []
    if forma == 'objeto':
        return [] if isinstance(v, dict) else [(campo, f'esperado objeto, recebido {_tipo(v)} {_amostra(v)}')]
    if forma == 'lista':
        if not isinstance(v, list):
            dica = (' — grave lista de objetos [{"chave": ..., ...}], não um objeto indexado pela chave'
                    if isinstance(v, dict) else '')
            return [(campo, f'esperado lista, recebido {_tipo(v)} {_amostra(v)}{dica}')]
        itens = list(enumerate(v))
        rotulo = lambda i: f'{campo}[{i}]'
    else:                                                   # objeto*: id -> elemento
        if not isinstance(v, dict):
            return [(campo, f'esperado objeto {{id: ...}}, recebido {_tipo(v)} {_amostra(v)}')]
        itens = list(v.items())
        rotulo = lambda i: f'{campo}.{i}'
    out = []
    for i, x in itens:
        if elem is not None and not isinstance(x, elem):
            esperado = ' ou '.join(_tipo(t()) if t is not type(None) else 'nulo' for t in
                                   (elem if isinstance(elem, tuple) else (elem,)))
            out.append((rotulo(i), f'esperado {esperado}, recebido {_tipo(x)} {_amostra(x)}'))
            continue
        if isinstance(x, dict):
            for k, t in obrig.items():
                if not isinstance(x.get(k), t) or x.get(k) in VAZIOS:
                    out.append((f'{rotulo(i)}.{k}', f'campo obrigatório {k} ({_tipo(t())}) ausente ou inválido: '
                                                    f'{_amostra(x.get(k))}'))
            for k, ts in opc.items():
                if k in x and not isinstance(x[k], ts):
                    out.append((f'{rotulo(i)}.{k}', f'tipo {_tipo(x[k])} inválido em {k}: {_amostra(x[k])}'))
    return out


def erros_julgamento(j) -> list:
    if j in VAZIOS:
        return []
    if not isinstance(j, dict):
        return [('<raiz>', f'julgamento.json tem de ser um objeto, recebido {_tipo(j)}')]
    return [e for k, v in j.items() if k in ESQUEMA for e in _erros_campo(k, v, ESQUEMA[k])]


def erros_checklist(c) -> list:
    if c in VAZIOS:
        return []
    if not isinstance(c, dict):
        return [('<raiz>', f'checklist.json tem de ser um objeto, recebido {_tipo(c)}')]
    return [e for k, v in c.items() if k in ESQUEMA_CHECKLIST for e in _erros_campo(k, v, ESQUEMA_CHECKLIST[k])]


def _ler(p: Path):
    try:
        return json.loads(p.read_text(encoding='utf-8-sig')), None
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError) as erro:
        return None, f'{type(erro).__name__}: {erro}'


def validar_saida(pasta, nn) -> list:
    """Itens estruturados das violações de contrato da saída `pasta` do ticket `nn`."""
    pasta, nn = Path(pasta), str(nn).zfill(2)
    out = []
    for arq, fn in (('julgamento.json', erros_julgamento), ('checklist.json', erros_checklist)):
        dado, ilegivel = _ler(pasta / arq)
        erros = [('<arquivo>', f'ilegível ({ilegivel})')] if ilegivel else fn(dado)
        for campo, msg in erros:
            out.append({'nivel': 'erro', 'tipo': 'CONTRATO_SAIDA', 'chave': f'{nn}:{arq}:{campo}', 'produtor': nn,
                        'arquivo': f'saidas/{nn}/{arq}', 'campo': campo,
                        'mensagem': f'contrato da saída: ticket {nn}: saidas/{nn}/{arq}, campo {campo}: {msg}'})
    return out


def higienizar(j) -> dict:
    """Só o que cumpre o contrato: campo de tipo errado sai inteiro; elemento ou valor inválido sai da lista/objeto."""
    if not isinstance(j, dict):
        return {}
    out = {}
    for k, v in j.items():
        regra = ESQUEMA.get(k)
        if regra is None or regra[0] == 'livre' or v in VAZIOS:
            out[k] = v
            continue
        forma = regra[0]
        if forma == 'objeto':
            if isinstance(v, dict):
                out[k] = v
        elif forma == 'lista':
            if isinstance(v, list):
                out[k] = [x for i, x in enumerate(v) if not _erros_campo(k, [x], regra)]
        elif isinstance(v, dict):
            out[k] = {i: x for i, x in v.items() if not _erros_campo(k, {i: x}, regra)}
    return out


def julgamento_alheio(pasta) -> dict:
    """O julgamento.json de OUTRA saída, higienizado (ilegível ou ausente = {})."""
    dado, _ = _ler(Path(pasta) / 'julgamento.json')
    return higienizar(dado or {})


def invalidas(tr) -> dict:
    out = {}
    if not tr.saidas.is_dir():
        return out
    for s in sorted(tr.saidas.iterdir()):
        if s.is_dir() and s.name.isdigit() and int(s.name) < 90:
            e = validar_saida(s, s.name)
            if e:
                out[s.name] = e
    return out
