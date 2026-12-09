"""Totalização única com sobreposição demonstrada (2.3.0; 112: R$ 43,7 mi de riscos somando o R24 contido no R1).

Uma só regra para o motor (resumo e totais), a carteira, o painel [PF], a estratégia (81), o Sumário e o e-mail:
bruto (soma por achado) → ajustes de sobreposição demonstrados (par, tipo, valor, regra) → líquido.

`apresentacao.sobreposicao` aceita id (forma antiga: "a conciliar") ou objeto {"id", "tipo", "valor_ajuste"?, "nota"?}:

  integral            este achado está contido no outro: o menor sai do líquido
  parcial             parte comum de valor conhecido: `valor_ajuste` sai uma vez
  alternativas        hipóteses alternativas sobre a mesma base: só a maior entra
  mesmo_fato_gerador  riscos do mesmo fato gerador: só o maior entra
  saldo_alimenta      saldo × oportunidade que o alimenta: só o maior entra
  ja_aproveitado      crédito já escriturado/aproveitado em parte: `valor_ajuste` (ou o menor) sai
  complementares      somam (não há parte comum)
  periodos_distintos  somam (mesma tese em períodos diferentes)
  a_conciliar         (id sem tipo) tratado como alternativas — só o maior entra — e listado para conciliação

O id pode ser de outro ticket (resolvido na junção). Oportunidade × risco não se compensam: a relação é só informada.
"""
from __future__ import annotations

from decimal import Decimal

TIPOS = ('integral', 'parcial', 'alternativas', 'mesmo_fato_gerador', 'saldo_alimenta', 'ja_aproveitado',
         'complementares', 'periodos_distintos', 'a_conciliar')
EXCLUSIVOS = ('integral', 'alternativas', 'mesmo_fato_gerador', 'saldo_alimenta', 'a_conciliar')
SOMAM = ('complementares', 'periodos_distintos')


def forma(achado) -> list:
    """2.3.4 (112, frente 26): `apresentacao.sobreposicao` gravada como texto ('periodos_distintos') passou no aceite e
    no teste por ticket e o motor do 94 a percorreu letra por letra ("achado inexistente p | e | r ..."). Formato
    aceito: lista de {"id", "tipo"} com tipo de TIPOS (id solto na lista continua valendo, forma antiga "a conciliar")."""
    sob = (achado.get('apresentacao') or {}).get('sobreposicao')
    if sob in (None, [], '', {}):
        return []
    aid = achado.get('id')
    modelo = 'lista de {"id": "<achado>", "tipo": "<' + ' ou '.join(TIPOS) + '>"}'
    if not isinstance(sob, list):
        return [f"SOBREPOSICAO_FORMATO: {aid}: apresentacao.sobreposicao deve ser {modelo}; recebido "
                f"{type(sob).__name__} {str(sob)[:60]!r}"]
    erros = []
    for s in sob:
        if isinstance(s, str):
            if s in TIPOS:
                erros.append(f"SOBREPOSICAO_FORMATO: {aid}: '{s}' é tipo, não id de achado; use {modelo}")
        elif not isinstance(s, dict) or not s.get('id'):
            erros.append(f"SOBREPOSICAO_FORMATO: {aid}: elemento {str(s)[:60]!r} sem id; use {modelo}")
        elif s.get('tipo') not in TIPOS:
            erros.append(f"SOBREPOSICAO_FORMATO: {aid}: sobreposição com {s['id']}: tipo {s.get('tipo')!r} fora de "
                         f"{', '.join(TIPOS)}")
    return erros


def relacoes(achado) -> list:
    """[{'id', 'tipo', 'valor_ajuste'}] de `apresentacao.sobreposicao` (aceita id solto, forma antiga). Fora do formato
    (texto, dict) não vira relação: quem valida é `forma`."""
    out = []
    sob = (achado.get('apresentacao') or {}).get('sobreposicao') or []
    for s in (sob if isinstance(sob, list) else []):
        if isinstance(s, str):
            out.append({'id': s, 'tipo': 'a_conciliar', 'valor_ajuste': None})
        elif isinstance(s, dict) and s.get('id'):
            out.append({'id': str(s['id']), 'tipo': s.get('tipo') or 'a_conciliar', 'valor_ajuste': s.get('valor_ajuste'),
                        'nota': s.get('nota') or ''})
    return out


MIN_MOTIVO_SEM_EXPOSICAO = 40


def sem_exposicao(achado) -> bool:
    """P1-25 (449, R20_PER2024): risco sem exposição de caixa (ex.: PER sem DCOMP, cujo indeferimento não gera débito
    nem multa isolada, Tema 736) fica fora da soma dos riscos, listado à parte com o motivo. Só em risco, com
    `apresentacao.sem_exposicao.motivo` de pelo menos MIN_MOTIVO_SEM_EXPOSICAO caracteres."""
    s = (achado.get('apresentacao') or {}).get('sem_exposicao')
    return (achado.get('tipo') == 'Risco' and isinstance(s, dict)
            and len(str(s.get('motivo') or '').strip()) >= MIN_MOTIVO_SEM_EXPOSICAO)


def ids(achado) -> list:
    """Só os ids (para quem precisa da lista simples: painel, Sumário, carteira)."""
    return [r['id'] for r in relacoes(achado)]


def validar(achados, todos_ids=None) -> list:
    """Erros de forma: tipo fora da lista, parcial sem valor de ajuste, ajuste maior que o menor dos dois, id ausente
    (só quando `todos_ids` é dado — na junção; no teste por ticket o id de outro ticket ainda não existe)."""
    erros = []
    val = {a['id']: a.get('valor') for a in achados}
    for a in achados:
        if (a.get('apresentacao') or {}).get('sem_exposicao') is not None and not sem_exposicao(a):
            erros.append(f"SEM_EXPOSICAO_FORMATO: {a['id']}: apresentacao.sem_exposicao vale só em risco, como "
                         f'{{"motivo": "<por que não há desembolso, com a fonte>"}} de pelo menos '
                         f'{MIN_MOTIVO_SEM_EXPOSICAO} caracteres')
        erros += forma(a)                  # formato e tipo; fora de lista, relacoes() fica vazia (nada letra por letra)
        for r in relacoes(a):
            if todos_ids is not None and r['id'] not in todos_ids:
                erros.append(f"SOBREPOSICAO_INEXISTENTE: {a['id']}: sobreposição com achado inexistente {r['id']}")
            if r['tipo'] == 'parcial':
                try:
                    v = Decimal(str(r['valor_ajuste']))
                except Exception:          # noqa: BLE001
                    v = None
                if v is None or v <= 0:
                    erros.append(f"{a['id']}: sobreposição parcial com {r['id']} exige valor_ajuste > 0")
                elif r['id'] in val and None not in (val[a['id']], val[r['id']]) and \
                        v > min(Decimal(str(val[a['id']])), Decimal(str(val[r['id']]))):
                    erros.append(f"{a['id']}: valor_ajuste da sobreposição com {r['id']} maior que o menor dos dois")
    return erros


def totalizar(achados) -> dict:
    """{'bruto', 'ajustes': [...], 'liquido', 'a_conciliar': [ids], 'quantidade'} sobre os achados dados (mesmo tipo e
    mesma classe: quem chama filtra). Cada par conta uma vez; grupo exclusivo (só o maior entra) é fechado por união."""
    sem_caixa = [{'id': a['id'], 'valor': float(a['valor']),
             'motivo': str(((a.get('apresentacao') or {}).get('sem_exposicao') or {}).get('motivo') or '')[:300]}
            for a in achados if a.get('valor') is not None and sem_exposicao(a)]
    sai = {x['id'] for x in sem_caixa}
    val = {a['id']: Decimal(str(a['valor'])) for a in achados if a.get('valor') is not None and a['id'] not in sai}
    bruto = sum(val.values(), Decimal(0))
    pai = {i: i for i in val}

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    ajustes, vistos, conciliar = [], set(), set()
    for a in achados:
        if a['id'] not in val:
            continue
        for r in relacoes(a):
            b = r['id']
            if b not in val:
                continue                    # outro tipo/classe ou fora do conjunto: só informada
            par = tuple(sorted((a['id'], b)))
            if r['tipo'] in EXCLUSIVOS:
                pai[raiz(a['id'])] = raiz(b)
                if r['tipo'] == 'a_conciliar':
                    conciliar |= set(par)
            elif r['tipo'] in ('parcial', 'ja_aproveitado') and (par, r['tipo']) not in vistos:
                vistos.add((par, r['tipo']))
                v = r.get('valor_ajuste')
                v = Decimal(str(v)) if v not in (None, '') else min(val[a['id']], val[b])
                v = min(v, val[a['id']], val[b])
                ajustes.append({'entre': list(par), 'tipo': r['tipo'], 'valor': float(v),
                                'regra': 'parte comum declarada sai uma vez'})
    # 2.3.16 (caso de referência, D7): R1 declarou "parcial" (valor_ajuste) com R24 e R24, "integral" com R1; os dois ajustes
    # saíam do total (577.640,96 duas vezes). Entre achados do mesmo grupo exclusivo, vale a regra do grupo (só o maior
    # entra) e o ajuste parcial não sai de novo.
    ajustes = [x for x in ajustes if raiz(x['entre'][0]) != raiz(x['entre'][1])]
    grupos = {}
    for i in val:
        grupos.setdefault(raiz(i), []).append(i)
    for g in grupos.values():
        if len(g) < 2:
            continue
        maior = max(g, key=lambda i: (val[i], i))
        fora = sorted(i for i in g if i != maior)
        v = sum((val[i] for i in fora), Decimal(0))
        ajustes.append({'entre': sorted(g), 'tipo': 'a_conciliar' if conciliar & set(g) else 'exclusivo',
                        'valor': float(v), 'mantido': maior, 'regra': f'só o maior entra ({maior}); saem {", ".join(fora)}'})
    total_aj = sum((Decimal(str(x['valor'])) for x in ajustes), Decimal(0))
    liquido = max(bruto - total_aj, max(val.values(), default=Decimal(0)))
    return {'quantidade': len(val), 'bruto': float(bruto), 'ajustes': ajustes, 'liquido': float(liquido),
            'a_conciliar': sorted(conciliar), 'fora_da_soma': sem_caixa}


def texto(t, rotulo='') -> str:
    """Linha única para resumo, entrega e e-mail (mesma conta em todo lugar)."""
    def r(v):
        s = f'{Decimal(str(v)):,.2f}'
        return 'R$ ' + s.replace(',', '_').replace('.', ',').replace('_', '.')
    aj = sum(x['valor'] for x in t['ajustes'])
    base = f"{rotulo + ': ' if rotulo else ''}bruto {r(t['bruto'])} · ajustes de sobreposição {r(aj)} ({len(t['ajustes'])}) · " \
           f"líquido {r(t['liquido'])}"
    if t['a_conciliar']:
        base += f" · a conciliar: {', '.join(t['a_conciliar'])}"
    if t.get('fora_da_soma'):
        base += (f" · fora da soma (sem exposição de caixa): {r(sum(x['valor'] for x in t['fora_da_soma']))} "
                 f"({', '.join(x['id'] for x in t['fora_da_soma'])})")
    return base
