"""Preparação em lote: roda `preparar.py` em várias pastas de cliente, em paralelo, e resume o resultado.

Uso:  python -I -X utf8 preparar_lote.py "<pasta do pool>" [--projetos 444,451,...] [--processos 4] [--sem-central]
                                          [--saida <resumo.csv>]

Cada subpasta do pool com `2. Diagnóstico` é um cliente (filtrável pelo número do projeto no fim do nome, `--projetos`).
Cada cliente roda num processo próprio (`preparar.py`, com o cache dele: rodar de novo só refaz o que mudou). O lote
não decide nada fiscal: só deixa a base, as rotinas e os scripts obrigatórios prontos para a investigação de cada um.
Saída: uma linha por cliente (estado, segundos, etapas com erro) e `preparacao_lote.csv` na pasta do pool (ou `--saida`).
Código 0 se todos prepararam sem erro; 1 se algum teve etapa com erro (o detalhe fica no `_base/preparacao.json` dele).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def clientes(pool: Path, projetos: set[str]):
    for p in sorted(pool.iterdir()):
        if not (p / '2. Diagnóstico').is_dir():
            continue
        m = re.search(r'(\d+)\s*$', p.name)
        if projetos and not (m and m.group(1) in projetos):
            continue
        yield p


def preparar_um(pasta: Path, extra: list[str]):
    t = time.perf_counter()
    cmd = [sys.executable, '-I', '-X', 'utf8', str(AQUI / 'preparar.py'), str(pasta), *extra]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    seg = round(time.perf_counter() - t, 1)
    erros = []
    est = pasta / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'preparacao.json'
    if est.exists():
        try:
            erros = [e['etapa'] for e in json.loads(est.read_text(encoding='utf-8')).get('etapas', []) if e.get('estado') == 'erro']
        except (OSError, ValueError) as erro:
            erros = [f'preparacao.json ilegível ({erro})']
    elif r.returncode:
        erros = [(r.stdout + r.stderr).strip().splitlines()[-1][:200] if (r.stdout + r.stderr).strip() else 'sem saída']
    return dict(cliente=pasta.name, codigo=r.returncode, segundos=seg, etapas_com_erro=', '.join(erros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('pool')
    ap.add_argument('--projetos', default='')
    ap.add_argument('--processos', type=int, default=min(4, os.cpu_count() or 1))
    ap.add_argument('--sem-central', action='store_true')
    ap.add_argument('--saida', default='')
    a = ap.parse_args(argv)
    pool = Path(a.pool)
    lista = list(clientes(pool, {x.strip() for x in a.projetos.split(',') if x.strip()}))
    if not lista:
        print(f'[ERRO] nenhuma pasta de cliente (com "2. Diagnóstico") em {pool}')
        return 2
    extra = ['--sem-central'] if a.sem_central else []
    t = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max(1, a.processos)) as ex:
        res = list(ex.map(lambda p: preparar_um(p, extra), lista))
    for r in res:
        marca = '[ERRO] ' if r['codigo'] else ''
        print(f"{marca}{r['cliente'][:60]}: código {r['codigo']} · {r['segundos']} s" + (f" · erro em {r['etapas_com_erro']}" if r['etapas_com_erro'] else ''))
    destino = Path(a.saida) if a.saida else pool / 'preparacao_lote.csv'
    with open(destino, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]), delimiter=';')
        w.writeheader()
        w.writerows(res)
    print(f'{len(res)} cliente(s) em {round(time.perf_counter() - t, 1)} s com {a.processos} processo(s). Resumo: {destino}')
    return 1 if any(r['codigo'] for r in res) else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
