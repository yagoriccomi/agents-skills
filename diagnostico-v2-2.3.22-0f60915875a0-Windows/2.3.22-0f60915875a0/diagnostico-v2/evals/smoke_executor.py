"""Executa uma única chamada sintética Codex em pasta temporária e modo somente leitura."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import executores as EX


def conferir(saida, codigo, segundos):
    uso = EX.uso_codex(saida, codigo, segundos, False)
    mensagens, ferramentas, avisos, erros = [], 0, [], []
    for linha in saida.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        if e.get('type') == 'item.completed':
            item = e.get('item') or {}
            tipo = item.get('type')
            if tipo == 'agent_message':
                mensagens.append(item.get('text'))
            elif tipo == 'error':
                mensagem = str(item.get('message') or '')
                destino = avisos if mensagem.startswith('Exceeded skills context budget.') else erros
                destino.append(mensagem)
            elif tipo != 'reasoning':
                ferramentas += 1
    ok = uso['ok'] and mensagens == ['P0_OK'] and ferramentas == 0 and not erros and bool(uso['uso'])
    return {'fornecedor': 'codex', 'ferramentas': ferramentas, 'avisos': avisos, 'erros_itens': erros,
            **uso, 'smoke_ok': ok}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('saida', type=Path, help='nome novo para o JSONL da chamada')
    a = ap.parse_args()
    executor = EX.selecionar(esperado='codex')
    comando = executor.comando()
    comando[comando.index('workspace-write')] = 'read-only'
    comando[-1:-1] = ['-c', 'web_search="disabled"']
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='diagnostico-p0-smoke-') as cwd:
        with a.saida.open('xb') as log:
            r = subprocess.run(comando, input=b'Responda somente P0_OK. Nao use ferramentas.\n', stdout=log,
                               stderr=subprocess.STDOUT, env=EX.ambiente_worker('codex', os.environ),
                               cwd=cwd, timeout=60, check=False)
    resultado = conferir(a.saida, r.returncode, time.monotonic() - t0)
    print(json.dumps(resultado, ensure_ascii=False))
    return 0 if resultado['smoke_ok'] else 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
