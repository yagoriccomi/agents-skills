# -*- coding: utf-8 -*-
"""Roda o fluxo completo [F1] do BAT "Processar NCM" sem interação, quando a pasta precisa (ticket 02 da diagnostico-v2).

Uso:  python -I -X utf8 rodar_f1.py "<pasta do cliente>" [--so-conferir] [--forcar] [--bat "<raiz do Processar NCM>"]

Por que existe (25/11/2026, TRANS NORTE FLUMINENSE - 414): o F1 tinha parado na etapa 5 de 25 e as consultas 010, 011,
017, 024 e 032 ficaram brutas (aba única "Planilha"); o diagnóstico começou sem elas. O motor do BAT
(versoes/<ATIVA>/src/motor/motor_fluxo.py) já roda as 25 etapas num processo só e aceita --nao-interativo, que repete as
respostas salvas do cliente (_controle_fluxo/respostas.json), escolhe [C]ontinuar e recusa REINICIAR. Esta rotina só
decide quando chamar o motor e confere o resultado; não altera nenhum script do BAT.

Roda o motor quando há consulta bruta, quando o último fluxo registrado não chegou à etapa 25, ou com --forcar. Código
96 do motor (pausado) é retomado uma vez com --retomar 1 (o [F2]). Grava o resultado em
`2. Diagnóstico/_Análise das consultas/_base/f1.json` (lido pelo aceite do ticket 02).

Saída: 0 = nenhuma consulta bruta no fim; 1 = sobrou consulta bruta ou o motor falhou; 2 = BAT não encontrado.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arquivos_producao import interna

ETAPAS_F1 = 25
# Consultas que o BAT processa (aba "Planilha" do MA vira Base e dinâmicas). As demais (001, 018, 085, 103...) têm aba
# única por natureza e não são brutas. Mesma lista do inventario.py, mais a 032 (947), que o Tema 69 lê processada.
PROCESSADAS_PELO_BAT = {'010', '011', '017', '024', '032', '073', '081'}
RAIZES_BAT = (r'T:\Script para Processar NCM', r'\\truenas.local\Tools\Script para Processar NCM')
PYTHON_BAT = r'C:\Python314\python.exe'


def pasta_diag(cliente: Path) -> Path:
    return Path(cliente) / '2. Diagnóstico'


def abas(xlsx: Path) -> list:
    """Nomes das abas lidos do workbook.xml (sem abrir a planilha: milissegundos mesmo em arquivo grande)."""
    try:
        with zipfile.ZipFile(xlsx) as z:
            xml = z.read('xl/workbook.xml').decode('utf-8', errors='replace')
    except (OSError, KeyError, zipfile.BadZipFile):
        return []
    return re.findall(r'<sheet\b[^>]*\bname="([^"]+)"', xml)


def consultas_brutas(cliente) -> list:
    """Códigos das consultas da pasta 2. Diagnóstico (nível de cima) com aba única 'Planilha': saída bruta do MA."""
    d = pasta_diag(cliente)
    out = []
    for p in sorted(d.glob('*.xlsx')):
        m = re.match(r'^(\d{3})\s*-', p.name)
        if m and m[1] in PROCESSADAS_PELO_BAT and abas(p) == ['Planilha']:
            out.append(m[1])
    return out


def ultimo_fluxo(cliente) -> dict:
    """{'arquivo', 'etapas': maior número de etapa registrado} do registro de fluxo mais recente do BAT."""
    logs = pasta_diag(cliente) / '_controle_fluxo' / 'logs'
    internos = interna(pasta_diag(cliente)) / '_controle_fluxo' / 'logs'
    regs = sorted([*logs.glob('fluxo_*.jsonl'), *internos.glob('fluxo_v2_*.jsonl')],
                  key=lambda p: p.stat().st_mtime)
    if not regs:
        return {'arquivo': None, 'etapas': 0}
    maior = 0
    for linha in regs[-1].read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if ev.get('tipo') == 'etapa' and isinstance(ev.get('numero'), int):
            maior = max(maior, ev['numero'])
    return {'arquivo': regs[-1].name, 'etapas': maior}


def localizar_motor(raiz_bat=None):
    for r in ([raiz_bat] if raiz_bat else []) + [os.environ.get('NCM_RAIZ', '')] + list(RAIZES_BAT):
        if not r:
            continue
        raiz = Path(r)
        ativa = raiz / 'versoes' / 'ATIVA.txt'
        if ativa.is_file():
            src = raiz / 'versoes' / ativa.read_text(encoding='utf-8').strip() / 'src'
            if (src / 'motor' / 'motor_fluxo.py').is_file():
                return src
    return None


def chamar_motor(src: Path, cliente, retomar: str, log):
    d = pasta_diag(cliente)
    registro = interna(d) / '_controle_fluxo' / 'logs' / f"fluxo_v2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    registro.parent.mkdir(parents=True, exist_ok=True)
    py = PYTHON_BAT if Path(PYTHON_BAT).is_file() else sys.executable
    cmd = [py, '-X', 'utf8', str(src / 'motor' / 'motor_fluxo.py'), '--pasta', str(d), '--scripts', str(src),
           '--registro', str(registro), '--retomar', retomar, '--nao-interativo']
    with open(log, 'a', encoding='utf-8') as f:
        f.write(f"\n=== {datetime.now().isoformat(timespec='seconds')} {' '.join(cmd)}\n")
        f.flush()
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=str(src))
    return r.returncode


def main(argv=None):
    for nome in ('stdout', 'stderr'):
        try:
            getattr(sys, nome).reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('cliente')
    ap.add_argument('--so-conferir', action='store_true')
    ap.add_argument('--forcar', action='store_true')
    ap.add_argument('--bat', default='')
    a = ap.parse_args(argv)
    cli = Path(a.cliente)
    base = cli / '2. Diagnóstico' / '_Análise das consultas' / '_base'
    base.mkdir(parents=True, exist_ok=True)
    antes, fluxo = consultas_brutas(cli), ultimo_fluxo(cli)
    # 2.3.5: o manifesto do BAT (válido, da rodada atual) decide; sem ele, vencido ou incompatível, o critério de antes
    import manifesto_bat
    lei = manifesto_bat.ler(cli)
    if lei.get('precisa_f1') is not None:
        precisa = a.forcar or bool(antes) or lei['precisa_f1']
        criterio = f"manifesto do BAT {lei['estado']}"
    else:
        precisa = a.forcar or bool(antes) or fluxo['etapas'] < ETAPAS_F1
        criterio = f"procedimento anterior (manifesto {lei['estado']})"
    res = {'em': datetime.now().isoformat(timespec='seconds'), 'brutas_antes': antes, 'fluxo_antes': fluxo,
           'precisou': precisa, 'rodou': False, 'codigos': [], 'brutas': antes, 'criterio': criterio,
           'manifesto': {k: lei.get(k) for k in ('estado', 'condicao', 'gerado_em', 'bat', 'motivos_f1', 'limitacoes')}}
    print(f"Consultas brutas: {', '.join(antes) or 'nenhuma'} · último fluxo do BAT: etapa {fluxo['etapas']} de {ETAPAS_F1}"
          f" · decisão pelo {criterio}: {'roda o F1' if precisa else 'F1 não é necessário (reaproveita o BAT)'}")
    for m in lei.get('motivos_f1') or []:
        print(f'  motivo do BAT: {m}')
    if precisa and not a.so_conferir:
        src = localizar_motor(a.bat or None)
        if not src:
            print('[ERRO] motor do BAT não encontrado (versoes/ATIVA.txt e src/motor/motor_fluxo.py)')
            res['erro'] = 'motor do BAT não encontrado'
            (base / 'f1.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
            return 2
        log = base / 'f1.log'
        print(f'Rodando o F1 sem interação ({src}); log em {log}')
        codigo = chamar_motor(src, cli, '0', log)
        res['codigos'].append(codigo)
        if codigo == 96:
            print('F1 pausado (96): retomando uma vez com --retomar 1')
            codigo = chamar_motor(src, cli, '1', log)
            res['codigos'].append(codigo)
        res['rodou'] = True
        res['brutas'] = consultas_brutas(cli)
        res['fluxo_depois'] = ultimo_fluxo(cli)
        print(f"Motor: código {codigo} · etapa {res['fluxo_depois']['etapas']} de {ETAPAS_F1} · brutas depois: "
              f"{', '.join(res['brutas']) or 'nenhuma'}")
    (base / 'f1.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    if res['brutas']:
        print('[AVISO] sobrou consulta bruta: registre cada uma como limitação no ticket 02, com o motivo')
        return 1
    return 0 if not res['codigos'] or res['codigos'][-1] in (0, 1) else 1


if __name__ == '__main__':
    sys.exit(main())
