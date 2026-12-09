"""Aprendizado cumulativo (Diego, 24/11/2026): o que cada diagnóstico ensina fica registrado e é consolidado para revisão.

Uso:  python -I aprendizado.py validar "<pasta do cliente>"
      python -I aprendizado.py consolidar "<pasta do cliente>" ["<outra pasta>" ...] --saida <arquivo.json>

Cada diagnóstico grava `2. Diagnóstico/_Análise das consultas/aprendizado.json` (formato em references/contratos.md §13).
`consolidar` junta os itens reutilizáveis de várias empresas, agrupados por tipo e gatilho, com a contagem de empresas em
que apareceram — a base para o Diego decidir o que vira metodologia, regra ou rotina. Nada aqui altera regra compartilhada.
Itens `descoberta_cliente` ficam fora da consolidação (são do cliente). Erro: [ERRO] e código 1.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TIPOS = ('descoberta_cliente', 'hipotese_reutilizavel', 'metodologia_comprovada', 'regra_homologada', 'rotina_candidata')
CAMPOS = ('tipo', 'gatilho', 'verificacao', 'resultado')
REL = Path('2. Diagnóstico') / '_Análise das consultas' / 'aprendizado.json'


def validar(pasta: Path):
    arq = pasta / REL
    if not arq.exists():
        return None, [f'{arq.name} ausente: registre o que esta investigação ensinou (contratos.md §13)']
    d = json.loads(arq.read_text(encoding='utf-8'))
    erros = []
    for n, it in enumerate(d.get('itens') or [], 1):
        if it.get('tipo') not in TIPOS:
            erros.append(f'item {n}: tipo deve ser um de {TIPOS}')
        faltam = [c for c in CAMPOS if not str(it.get(c) or '').strip()]
        if faltam:
            erros.append(f'item {n}: faltam {faltam}')
    return d, erros


def consolidar(pastas):
    grupos = {}
    for p in pastas:
        d, erros = validar(Path(p))
        if d is None:
            continue
        for it in d.get('itens') or []:
            if it.get('tipo') == 'descoberta_cliente':
                continue
            chave = (it.get('tipo'), str(it.get('gatilho')).strip().casefold())
            g = grupos.setdefault(chave, dict(tipo=it.get('tipo'), gatilho=it.get('gatilho'), setores=set(), empresas=0,
                                              verificacoes=set(), fundamentos=set(), resultados=set()))
            g['empresas'] += 1
            g['setores'].add(str(it.get('setor') or ''))
            g['verificacoes'].add(str(it.get('verificacao') or ''))
            g['fundamentos'].add(str(it.get('fundamento') or ''))
            g['resultados'].add(str(it.get('resultado') or ''))
    saida = []
    for g in sorted(grupos.values(), key=lambda x: (-x['empresas'], x['tipo'])):
        saida.append({k: (sorted(x for x in v if x) if isinstance(v, set) else v) for k, v in g.items()})
    return saida


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    v = sub.add_parser('validar'); v.add_argument('pasta')
    c = sub.add_parser('consolidar'); c.add_argument('pastas', nargs='+'); c.add_argument('--saida', required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'validar':
            d, erros = validar(Path(a.pasta))
            for e in erros:
                print('[ERRO] ' + e)
            print(f"aprendizado: {len((d or {}).get('itens') or [])} item(ns)" if d else 'aprendizado: ausente')
            return 1 if erros else 0
        itens = consolidar(a.pastas)
        Path(a.saida).write_text(json.dumps({'versao': 1, 'grupos': itens}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{len(itens)} grupo(s) de aprendizado consolidados em {a.saida}')
        return 0
    except (OSError, ValueError) as erro:
        print(f'[ERRO] {type(erro).__name__}: {erro}')
        return 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
