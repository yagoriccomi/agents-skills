# -*- coding: utf-8 -*-
"""Roda a base (se desatualizada) e as rotinas determinísticas; grava `_base/papeis/indice.json`.

Uso:  python -I -X utf8 rodar_rotinas.py "<pasta do cliente>" [--saida <dir da _base>] [--so <rotina>] [--hoje AAAA-MM-DD]

Saída compacta: uma linha por rotina (estado, nº de indícios, tempo). Erro em qualquer etapa: linha `[ERRO]` e código 1.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import base_dados  # noqa: E402
import rotinas  # noqa: E402
from rotinas import _comum  # noqa: E402


def rodar(cliente, saida=None, so=None, hoje=None, imprimir=print):
    base = base_dados.pasta_base(cliente, saida)
    erros = 0
    t0 = time.time()
    if base_dados.desatualizada(cliente, saida):
        r = base_dados.preparar(cliente, saida)
        imprimir(f"base atualizada {r['segundos']}s | SPED lidos {r['sped_lidos']} | consultas lidas {r['consultas_lidas']}"
                 f" | {r['tamanho_mb']} MB")
        for e in r['erros']:
            imprimir(f'[ERRO] base: {e[:180]}')
            erros += 1
    else:
        imprimir('base em dia')
    ctx = _comum.contexto(cliente=cliente, base=base, hoje=hoje)
    nomes = [so] if so else list(rotinas.ORDEM)
    idx_path = base / 'papeis' / 'indice.json'
    indice = {'rotinas': {}}
    if so and idx_path.exists():
        try:
            indice = json.loads(idx_path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as e:
            imprimir(f'[AVISO] indice.json ilegível, refeito: {e}')
    for nome in nomes:
        t1 = time.time()
        try:
            p = rotinas.modulo(nome).executar(base, ctx)
            dt = round(time.time() - t1, 2)
            indice['rotinas'][nome] = {'estado': p['estado'], 'indicios': len(p['indicios']), 'segundos': dt,
                                       'papel': f'papeis/{nome}.json', 'papel_xlsx': p['papel_xlsx'],
                                       'pontos_checklist': p['pontos_checklist'], 'familias': p['familias'],
                                       'motivo': p['motivo'], 'erro': None, 'resolucao': p.get('resolucao'),
                                       'residual': p.get('residual') or []}
            imprimir(f"{nome:<24} {p['estado']:<15} {len(p['indicios']):>3} ind {dt:>6.2f}s")
        except Exception as e:
            dt = round(time.time() - t1, 2)
            erros += 1
            indice['rotinas'][nome] = {'estado': None, 'indicios': None, 'segundos': dt, 'papel': None,
                                       'papel_xlsx': None, 'erro': f'{type(e).__name__}: {e}'[:300]}
            imprimir(f'[ERRO] {nome}: {type(e).__name__}: {str(e)[:160]}')
            sys.stderr.write(traceback.format_exc()[-1500:])
    res = [r.get('resolucao') for r in indice['rotinas'].values()]
    indice['resolucao'] = {k: res.count(k) for k in ('integral', 'parcial', 'nao_parametrizado', 'sem_fonte')}
    indice.update({'versao': '1', 'executado_em': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                   'hoje': ctx['hoje'].isoformat(), 'segundos': round(time.time() - t0, 2), 'erros': erros})
    (base / 'papeis').mkdir(parents=True, exist_ok=True)
    tmp = idx_path.with_suffix('.tmp')
    tmp.write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, idx_path)
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description='Rotinas determinísticas do diagnóstico')
    ap.add_argument('cliente')
    ap.add_argument('--saida')
    ap.add_argument('--so', choices=rotinas.ORDEM)
    ap.add_argument('--hoje')
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if not Path(a.cliente).is_dir():
        print(f'[ERRO] pasta do cliente não encontrada: {a.cliente}')
        return 2
    try:
        hoje = date.fromisoformat(a.hoje) if a.hoje else None
        erros = rodar(a.cliente, a.saida, a.so, hoje)
    except Exception as e:
        print(f'[ERRO] rodar_rotinas: {type(e).__name__}: {e}')
        return 1
    return 1 if erros else 0


if __name__ == '__main__':
    sys.exit(main())
