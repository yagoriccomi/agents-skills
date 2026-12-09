"""Medição separada (2.3.16): o que cada execução gastou e onde, sem misturar trabalho do agente com espera.

Cada evento vai, em uma linha JSON, para o arquivo indicado em DIAG_V2_METRICAS (o supervisor aponta para
`.scratch/diagnostico/supervisor/metricas.jsonl`; os subprocessos herdam). Sem a variável, nada é gravado.

Tipos:
- `leitura_fonte`: planilha ou parquet lido pela conferência de origem da memória (arquivo, segundos, cache hit|miss);
- `leitura_consulta`: consulta lida pelo motor (codigo, cache hit|miss, segundos);
- `motor`: execução do levantamento (segundos, achados);
- `testar`: teste do recorte no aceite (ticket, segundos, cache hit|miss);
- `validador`: validação do contrato do motor no aceite (ticket, segundos, cache hit|miss, motivo da invalidação);
- `aceite`: aceite de um ticket (ticket, segundos, ok, falhas, aninhado);
- `execucao`: worker (real, modelo, ferramentas, espera até o recolhimento), gravado pelo supervisor;
- `ociosidade`: vaga livre com ticket pronto (segundos) e validação pendente, por volta do supervisor.
"""
from __future__ import annotations

import json
import os
import threading
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path


def destino():
    p = os.environ.get('DIAG_V2_METRICAS')
    return Path(p) if p else None


_TRAVA = threading.Lock()          # o supervisor valida em fila (thread) e despacha na volta principal


def registrar(tipo: str, **dados):
    arq = destino()
    if arq is None:
        return
    try:
        arq.parent.mkdir(parents=True, exist_ok=True)
        with _TRAVA, open(arq, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'ts': datetime.now().isoformat(timespec='milliseconds'), 'tipo': tipo, 'pid': os.getpid(),
                                **dados}, ensure_ascii=False, default=str) + '\n')
    except OSError:
        pass                                   # medição nunca derruba a execução


@contextmanager
def medir(tipo: str, **dados):
    ini = time.perf_counter()
    extra = {}
    try:
        yield extra
    finally:
        registrar(tipo, segundos=round(time.perf_counter() - ini, 3), **dados, **extra)


def ler(arq) -> list:
    p = Path(arq)
    if not p.is_file():
        return []
    out = []
    for l in p.read_text(encoding='utf-8').splitlines():
        try:
            out.append(json.loads(l))
        except ValueError:
            continue
    return out


def resumo(eventos: list) -> dict:
    """Contagens e tempos por tipo (para a homologação antes × depois)."""
    r = {}
    for e in eventos:
        k = e['tipo'] + (f':{e["cache"]}' if e.get('cache') else '')
        x = r.setdefault(k, {'n': 0, 'segundos': 0.0})
        x['n'] += 1
        x['segundos'] = round(x['segundos'] + float(e.get('segundos') or 0), 3)
    return r
