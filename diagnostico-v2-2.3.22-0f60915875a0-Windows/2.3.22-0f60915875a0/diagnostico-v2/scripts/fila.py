# -*- coding: utf-8 -*-
"""Fila de empresas (2.3.17, Diego, 04/12/2026): roda o diagnóstico completo de várias empresas, uma após a outra (ou N
ao mesmo tempo), cada uma pelo supervisor, até o painel. Retoma de onde parou e mostra o andamento.

Uso:
  python -I -X utf8 fila.py rodar   "<pasta do pool>" [--projetos 146,213,...] [--lista empresas.txt]
                                    [--empresas-paralelas 1] [--paralelo 3] [--alcance pf] [--modelo opus]
                                    [--esforco low] [--refazer] [--estado <arquivo>]
  python -I -X utf8 fila.py estado  "<pasta do pool>" [--estado <arquivo>]
  python -I -X utf8 fila.py paineis "<pasta do pool>" [--estado <arquivo>]

- Empresa = subpasta do pool com "2. Diagnóstico" (filtro pelo número do projeto no fim do nome, --projetos) ou as
  pastas de --lista (uma por linha).
- Para cada empresa: `tickets.py iniciar` se ainda não há tickets; depois `supervisor.py vigiar` (relança se cair).
  Com --alcance pf (padrão) o supervisor para no painel: você aprova ou descarta e gera evidências e e-mail pelo painel.
- Empresa já concluída (situação sem trabalho local nem decisão pendente) é pulada, salvo --refazer.
- Estado e logs ficam fora do pool, em ~/.claude/diagnostico-v2-fila/ (o pool não recebe arquivo da fila).
- A fila não abre painel sozinha (seriam centenas de janelas): `paineis` lista as empresas prontas para aprovação e o
  `abrir_pf.cmd` de cada uma.
- Uma falha de empresa não para a fila: fica registrada e a próxima começa.
Código de saída: 0 todas concluídas; 2 alguma parou (esgotada, à espera do Diego, ocupada ou com falha).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import controle_execucao as CTRL
import executores as EX

RESULTADO = {0: 'pronta_para_aprovacao', 2: 'parou', 3: 'caiu', 4: 'ocupada', 5: 'bloqueada',
             6: 'orcamento', 7: 'cota', 8: 'pausada'}
TRAVA = threading.Lock()


def agora():
    return datetime.now().replace(microsecond=0).isoformat()


def empresas(pool: Path, projetos: set, lista: Path | None):
    if lista:
        for linha in lista.read_text(encoding='utf-8').splitlines():
            p = Path(linha.strip().strip('"'))
            if linha.strip() and (p / '2. Diagnóstico').is_dir():
                yield p
        return
    for p in sorted(pool.iterdir()):
        if not p.is_dir() or not (p / '2. Diagnóstico').is_dir():
            continue
        m = re.search(r'(\d+)\s*$', p.name)
        if projetos and not (m and m.group(1) in projetos):
            continue
        yield p


def arquivo_estado(pool: Path, explicito: str = '') -> Path:
    if explicito:
        return Path(explicito)
    return CTRL.diretorio() / 'fila.json'


def ler(arq: Path) -> dict:
    try:
        return json.loads(arq.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {'empresas': {}}


def gravar(arq: Path, est: dict):
    with TRAVA:
        arq.parent.mkdir(parents=True, exist_ok=True)
        tmp = arq.with_suffix('.tmp')
        tmp.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding='utf-8')
        os.replace(tmp, arq)


def situacao(cliente: Path) -> dict:
    sys.path.insert(0, str(AQUI))
    import tickets as T
    try:
        return T.situacao(str(cliente))
    except Exception as e:          # noqa: BLE001 — sem tracker ou tracker ilegível: começa do zero
        print(f'[AVISO] estado do tracker indisponível: {type(e).__name__}', file=sys.stderr)
        return {'concluido': False, 'erro': f'{type(e).__name__}: {e}'[:200], 'total': 0}


def py():
    exe = Path(sys.executable)
    return str(exe.with_name('python.exe')) if exe.name.lower() == 'pythonw.exe' else str(exe)


def rodar_empresa(cliente: Path, o, est: dict, arq: Path, comando_supervisor=None):
    chave = str(cliente)
    reg = est['empresas'].setdefault(chave, {'nome': cliente.name})
    s = situacao(cliente)
    if s.get('concluido') and not o.refazer:
        reg.update(estado='pronta_para_aprovacao', situacao=s, pulada_em=agora())
        gravar(arq, est)
        return 0
    log = arq.parent / 'logs' / (re.sub(r'[^A-Za-z0-9 -]+', '_', cliente.name) + '.log')
    log.parent.mkdir(parents=True, exist_ok=True)
    reg.update(estado='rodando', inicio=agora(), log=str(log), fim=None, codigo=None)
    gravar(arq, est)
    t0 = time.time()
    with log.open('a', encoding='utf-8') as f:
        f.write(f'\n===== {agora()} fila: {cliente}\n')
        f.flush()
        cmd = comando_supervisor(cliente) if comando_supervisor else [
            py(), '-I', '-X', 'utf8', str(AQUI / 'supervisor.py'), 'vigiar', str(cliente), '--alcance', o.alcance,
            '--paralelo', str(o.paralelo), '--modelo', o.modelo, '--esforco', o.esforco,
            '--executor', o.fornecedor, '--tokens', str(o.tokens), '--chamadas', str(o.chamadas),
            '--tentativas', str(o.tentativas), '--segundos', str(o.segundos), '--segundos-worker', str(o.segundos_worker)]
        if not comando_supervisor and o.migrar_versao:
            cmd += ['--migrar-versao', o.migrar_versao]
        cod = subprocess.call(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    s = situacao(cliente)
    estado = RESULTADO.get(cod, 'falhou')
    if cod == 0 and not s.get('concluido'):
        estado = 'parou'
    reg.update(estado=estado, codigo=cod, fim=agora(), minutos=round((time.time() - t0) / 60, 1),
               situacao={k: s.get(k) for k in ('concluido', 'trabalho_local', 'aguardando_diego', 'done', 'total')})
    gravar(arq, est)
    print(f"{agora()}  {cliente.name:<45} {estado:<22} {reg['minutos']:>6} min", flush=True)
    return cod


def cmd_rodar(o, comando_supervisor=None) -> int:
    pool = Path(o.pool)
    projetos = {x.strip() for x in (o.projetos or '').split(',') if x.strip()}
    lista = [p for p in empresas(pool, projetos, Path(o.lista) if o.lista else None)]
    lista = list({os.path.normcase(os.path.realpath(p)): p for p in reversed(lista)}.values())[::-1]
    arq = arquivo_estado(pool, o.estado)
    est = ler(arq)
    est.update(pool=str(pool), iniciada=est.get('iniciada') or agora(), atualizada=agora(), total=len(lista))
    for c in lista:
        reg = est['empresas'].setdefault(str(c), {'nome': c.name})
        if reg.get('estado') == 'rodando':          # fila anterior caiu no meio: o supervisor retoma pelo tracker
            reg['estado'] = 'retomar'
        reg.setdefault('estado', 'na_fila')
    gravar(arq, est)
    print(f'Fila: {len(lista)} empresa(s); uma por vez; estado em {arq}', flush=True)
    codigos = []
    for c in lista:
        if not comando_supervisor:
            CTRL.verificar_pausa(o.fornecedor)
        cod = rodar_empresa(c, o, est, arq, comando_supervisor)
        codigos.append(cod)
        if cod in (4, 5, 7, 8):
            break
    est['atualizada'] = agora()
    gravar(arq, est)
    imprimir_estado(est)
    return codigos[-1] if codigos and codigos[-1] in (4, 5, 7, 8) else (0 if not any(codigos) else 2)


def imprimir_estado(est: dict):
    from collections import Counter
    regs = est.get('empresas') or {}
    print(f"\nPool: {est.get('pool')}  ·  {len(regs)} empresa(s)  ·  " +
          ', '.join(f'{k}: {v}' for k, v in sorted(Counter(r.get('estado') for r in regs.values()).items())))
    for r in sorted(regs.values(), key=lambda x: (x.get('estado') or '', x.get('nome') or '')):
        s = r.get('situacao') or {}
        extra = ('aguardando o Diego: ' + ','.join(s.get('aguardando_diego') or [])) if s.get('aguardando_diego') else \
                ('local pendente: ' + ','.join(s.get('trabalho_local') or [])) if s.get('trabalho_local') else ''
        print(f"  {r.get('estado') or '':<22} {r.get('nome') or '':<45} {str(r.get('minutos') or ''):>6}  {extra}")


def cmd_paineis(o) -> int:
    est = ler(arquivo_estado(Path(o.pool), o.estado))
    prontas = [(k, r) for k, r in (est.get('empresas') or {}).items() if r.get('estado') == 'pronta_para_aprovacao']
    print(f'{len(prontas)} empresa(s) prontas para aprovação no painel:')
    for k, _r in sorted(prontas):
        cmd = Path(k) / '2. Diagnóstico' / '_Análise das consultas' / 'abrir_pf.cmd'
        print(f'  {Path(k).name}: ' + (f'"{cmd}"' if cmd.is_file() else '(abrir_pf.cmd ausente)'))
    return 0


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Fila de empresas do diagnostico-v2')
    ap.add_argument('comando', choices=('rodar', 'estado', 'paineis', 'pausar', 'liberar'))
    ap.add_argument('pool', nargs='?', default='.')
    ap.add_argument('--projetos', default='')
    ap.add_argument('--lista', default='')
    ap.add_argument('--empresas-paralelas', type=int, choices=(1,), default=1)
    ap.add_argument('--paralelo', type=int, choices=(1, 2), default=2, help='workers por empresa (supervisor)')
    ap.add_argument('--alcance', choices=('pf', 'sumario'), default='pf')
    ap.add_argument('--modelo', default='')
    ap.add_argument('--esforco', default='low')
    ap.add_argument('--executor', choices=('codex', 'claude'))
    ap.add_argument('--tokens', type=int, default=400000)
    ap.add_argument('--chamadas', type=int, default=10)
    ap.add_argument('--tentativas', type=int, default=2)
    ap.add_argument('--segundos', type=int, default=1800)
    ap.add_argument('--segundos-worker', type=int, default=300)
    ap.add_argument('--migrar-versao', default='')
    ap.add_argument('--refazer', action='store_true')
    ap.add_argument('--estado', default='')
    o = ap.parse_args(argv)
    if o.comando == 'pausar':
        CTRL.gravar(CTRL.diretorio() / 'pausado.json', {'em': agora()})
        return 0
    if o.comando == 'liberar':
        (CTRL.diretorio() / 'pausado.json').unlink(missing_ok=True)
        return 0
    if o.comando == 'rodar':
        try:
            o.fornecedor = EX.selecionar(o.modelo, o.esforco, o.executor).fornecedor
            with CTRL.exclusao('fila'):
                CTRL.verificar_pausa(o.fornecedor)
                return cmd_rodar(o)
        except (CTRL.Parada, EX.SemExecutor) as erro:
            print(f'[ERRO] {erro}', file=sys.stderr)
            return getattr(erro, 'codigo', 5)
    if o.comando == 'paineis':
        return cmd_paineis(o)
    imprimir_estado(ler(arquivo_estado(Path(o.pool), o.estado)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
