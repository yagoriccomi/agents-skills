"""Preparação única do diagnóstico: tudo o que é determinístico roda aqui, uma vez, antes da análise.

Uso:  python -I preparar.py "<pasta do cliente>" [--cnpj 00000000000000] [--razao "NOME"] [--central] [--sem-central]
                                                 [--forcar] [--so etapa1,etapa2]

Etapas (cada uma em processo próprio; código de saída, tempo e as últimas linhas de saída e de erro ficam em
`2. Diagnóstico/_Análise das consultas/_base/preparacao.json`):
  inventario      inventario.py → _Análise das consultas/inventario.md
  proposta        inventario_auto.py → _base/consultas_inventario.proposta.json
  central         central_analises.py (só se ainda não rodou para esta pasta, ou com --central)
  base            base_dados.py (parquet por registro SPED e por aba de consulta, com cache por arquivo)
  rotinas         rodar_rotinas.py (papéis das rotinas determinísticas em _base/papeis)
  iss             iss_base.py → _Análise das consultas/iss_avaliacao.json (obrigatório pelo motor)
  perfil_financeiro perfil_financeiro.py → _Análise das consultas/perfil_financeiro.json/.md (ECD; 25/11/2026)
  bloco_m         ajustes_bloco_m.py
  retencoes       retencoes_efd.py
  estoque         estoque_abertura.py
  tema69          tema69_desconto.py
  ecf_dctf_darf   ecf_dctf_darf.py
  icms_previa     icms_entradas_previa.py
  xml_st          xml_compras_st.py

Cache: a etapa só roda de novo se mudou o script, os argumentos ou alguma fonte do cliente (impressão digital do
manifesto da base). `--forcar` ignora o cache. Etapa com erro não interrompe as independentes: ela fica marcada
`[ERRO]` no resumo e o código de saída final é 1.

Saída para o analista: `_base/PREPARACAO.md` (curto, para ler de uma vez) e a lista dos papéis em `_base/papeis`.
Nada é escrito fora da pasta do cliente, exceto o que a própria Central grava na sua instalação.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

AQUI = Path(__file__).resolve().parent
ANALISE = Path('2. Diagnóstico') / '_Análise das consultas'


def _dv_cnpj(c):
    if len(c) != 14 or len(set(c)) == 1:
        return False
    def dv(base, pesos):
        s = sum(int(d) * p for d, p in zip(base, pesos)) % 11
        return '0' if s < 2 else str(11 - s)
    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    return c[12] == dv(c[:12], p1) and c[13] == dv(c[:13], [6] + p1)


def identificar_empresa(pasta: Path):
    """CNPJ e nome pelo registro 0000 da SPED mais recente (o campo anterior ao CNPJ é o nome nos dois leiautes)."""
    candidatos = sorted((pasta / '1. Documentos').rglob('*.txt'), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in candidatos[:40]:
        try:
            with open(p, encoding='latin-1') as f:
                linha = f.readline()
        except OSError as erro:
            print(f'[AVISO] não li {p.name}: {erro}')
            continue
        campos = linha.rstrip('\r\n').split('|')
        if len(campos) < 3 or campos[1] != '0000':
            continue
        for i, c in enumerate(campos):
            if c.isdigit() and _dv_cnpj(c):
                return c, (campos[i - 1].strip() if i > 0 else '')
    return '', ''


def sha_arquivo(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def impressao_fontes(base: Path) -> str:
    """Impressão digital das fontes: o manifesto da base (sha256 de cada fonte). Sem manifesto, tamanho e mtime."""
    m = base / 'manifesto.json'
    if m.exists():
        try:
            dados = json.loads(m.read_text(encoding='utf-8'))
            fontes = dados.get('fontes', dados)
            itens = sorted((k, (v or {}).get('sha256') if isinstance(v, dict) else str(v))
                           for k, v in (fontes.items() if isinstance(fontes, dict) else enumerate(fontes)))
            return hashlib.sha256(json.dumps(itens, default=str).encode()).hexdigest()
        except (OSError, ValueError) as erro:
            print(f'[AVISO] manifesto da base ilegível ({erro}); cache das etapas desligado nesta rodada')
    return 'sem-manifesto-' + datetime.now().isoformat()


def etapas(pasta: Path, a, base: Path):
    diag = pasta / '2. Diagnóstico'
    analise = pasta / ANALISE
    saidas = base / 'saidas'
    saidas.mkdir(parents=True, exist_ok=True)
    py = [sys.executable, '-I', '-X', 'utf8']   # -I ignora PYTHONIOENCODING; -X utf8 garante a saída em UTF-8
    s = lambda nome: str(AQUI / nome)
    # Ordem (homologação 24/11): Central (só se faltar) → base (0,3 s com cache; dá a impressão digital das fontes) →
    # demais etapas com cache por essa impressão. ISS antes do inventário (o inventário relata a avaliação do ISS).
    # 5º campo: arquivos que precisam existir para aceitar o cache.
    lista = [
        ('base', py + [s('base_dados.py'), str(pasta)], None, False, []),
        ('iss', py + [s('iss_base.py'), str(pasta)], None, True, [analise / 'iss_avaliacao.json']),
        ('perfil_financeiro', py + [s('perfil_financeiro.py'), str(pasta)], None, True, [analise / 'perfil_financeiro.json']),
        ('inventario', py + [s('inventario.py'), str(pasta)] + (['--cnpj', a.cnpj] if a.cnpj else [])
         + ['--saida', str(analise / 'inventario.md')], None, True, [analise / 'inventario.md']),
        ('proposta', py + [s('inventario_auto.py'), str(pasta)], base / 'consultas_inventario.proposta.json', True, []),
        ('rotinas', py + [s('rodar_rotinas.py'), str(pasta)], None, True, [base / 'papeis' / 'indice.json']),
        ('bloco_m', py + [s('ajustes_bloco_m.py'), str(pasta)], saidas / 'ajustes_bloco_m.txt', True, []),
        ('retencoes', py + [s('retencoes_efd.py'), str(pasta), '--saida', str(saidas / 'retencoes_efd.json')],
         None, True, [saidas / 'retencoes_efd.json']),
        ('estoque', py + [s('estoque_abertura.py'), str(pasta)], saidas / 'estoque_abertura.txt', True, []),
        ('tema69', py + [s('tema69_desconto.py'), str(diag), '--saida', str(saidas / 'tema69_desconto.csv')],
         None, True, []),
        ('ecf_dctf_darf', py + [s('ecf_dctf_darf.py'), str(diag)], saidas / 'ecf_dctf_darf.txt', True, []),
        ('c024', py + [s('consulta_024.py'), str(pasta)], None, True, [saidas / '024_principal_atualizado.json']),
        ('icms_previa', py + [s('icms_entradas_previa.py'), str(diag), '--saida', str(saidas / 'icms_entradas_previa.xlsx')],
         None, True, []),
        ('xml_st', py + [s('xml_compras_st.py'), str(pasta), '--saida', str(saidas / 'xml_compras_st.xlsx')],
         None, True, []),
    ]
    if not a.sem_central:
        central = analise / 'Central' / 'execucao_analises.json'
        if a.central or not central.exists():
            if a.cnpj:
                cmd = py + [s('central_analises.py'), str(pasta), a.cnpj] + (['--razao', a.razao] if a.razao else [])
                lista.insert(0, ('central', cmd, None, False, []))
            else:
                lista.insert(0, ('central', None, None, False, []))
    return lista


def rodar(nome, cmd, destino_stdout, cache_ok, estado_ant, impressao, a, esperados=()):
    if cmd is None:
        return dict(etapa=nome, codigo=2, estado='erro', segundos=0,
                    erro='[ERRO] CNPJ não identificado no 0000 das SPED; informe --cnpj (e --razao se a Central estiver fora)')
    chave = hashlib.sha256(json.dumps([cmd[1:], impressao,
                                       sha_arquivo(Path(cmd[2])) if Path(cmd[2]).exists() else '']).encode()).hexdigest()
    ant = estado_ant.get(nome) or {}
    faltam = [p for p in [*(esperados or []), *([destino_stdout] if destino_stdout else [])] if not Path(p).exists()]
    if cache_ok and not a.forcar and not faltam and ant.get('chave') == chave and ant.get('codigo') == 0:
        return dict(ant, estado='em_cache', segundos=0)
    t = time.perf_counter()
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env,
                           timeout=a.timeout)
        codigo, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as erro:
        codigo, out, err = 124, erro.stdout or '', f'[ERRO] tempo esgotado ({a.timeout} s)'
    except OSError as erro:
        codigo, out, err = 127, '', f'[ERRO] não executou: {erro}'
    seg = round(time.perf_counter() - t, 1)
    if destino_stdout is not None and codigo == 0:
        destino_stdout.parent.mkdir(parents=True, exist_ok=True)
        destino_stdout.write_text(out, encoding='utf-8')
    linhas = [l for l in (out or '').splitlines() if l.strip()]
    erros = [l for l in (out + '\n' + (err or '')).splitlines() if '[ERRO]' in l or 'Traceback' in l or 'Error' in l]
    return dict(etapa=nome, codigo=codigo, estado='ok' if codigo == 0 else 'erro', segundos=seg, chave=chave,
                ultimas=linhas[-3:], erros=erros[-5:], stderr=(err or '')[-1500:],
                saida=str(destino_stdout) if destino_stdout else None)


def resumo_md(pasta, resultados, cnpj, razao, base: Path):
    linhas = [f'# Preparação · {datetime.now():%d/%m/%Y %H:%M}', '',
              f'Empresa: CNPJ {cnpj or "não identificado"}' + (f' · {razao}' if razao else ''), '',
              '| Etapa | Estado | s | Destaque |', '|---|---|---|---|']
    for r in resultados:
        if r.get('erros') or not r.get('saida'):
            destaque = (r.get('erros') or r.get('ultimas') or [''])[-1][:140].replace('|', '/')
        else:
            destaque = 'saída: ' + Path(r['saida']).name
        linhas.append(f"| {r['etapa']} | {r['estado']} | {r.get('segundos', 0)} | {destaque} |")
    indice = base / 'papeis' / 'indice.json'
    if indice.exists():
        try:
            idx = json.loads(indice.read_text(encoding='utf-8'))
            rot = idx.get('rotinas', idx) if isinstance(idx, dict) else idx
            linhas += ['', '## Rotinas', '', '| Rotina | Estado | Indícios |', '|---|---|---|']
            itens = rot.items() if isinstance(rot, dict) else [(x.get('rotina'), x) for x in rot]
            for nome, v in itens:
                v = v or {}
                linhas.append(f"| {nome} | {v.get('estado', '?')} | {v.get('indicios', v.get('n_indicios', ''))} |")
        except (OSError, ValueError) as erro:
            linhas.append(f'[AVISO] índice das rotinas ilegível: {erro}')
    linhas += ['', 'Próximo passo: ler os papéis com indício (`_base/papeis/*.json`), registrar o contexto da atividade',
               'e investigar. Fechamento: `python -I scripts/fechar.py "<especificacao.json>"`.']
    return '\n'.join(linhas) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description='Preparação única e determinística do diagnóstico.')
    ap.add_argument('pasta')
    ap.add_argument('--cnpj', default='')
    ap.add_argument('--razao', default='')
    ap.add_argument('--central', action='store_true', help='roda a Central mesmo que já tenha rodado')
    ap.add_argument('--sem-central', action='store_true')
    ap.add_argument('--forcar', action='store_true', help='ignora o cache das etapas')
    ap.add_argument('--so', default='', help='etapas separadas por vírgula')
    ap.add_argument('--timeout', type=int, default=1800)
    a = ap.parse_args(argv)
    pasta = Path(a.pasta)
    if not (pasta / '2. Diagnóstico').is_dir():
        print(f'[ERRO] pasta do cliente sem "2. Diagnóstico": {pasta}')
        return 2
    cnpj, razao = identificar_empresa(pasta)
    a.cnpj = re.sub(r'\D', '', a.cnpj) or cnpj
    a.razao = a.razao or razao
    base = pasta / ANALISE / '_base'
    base.mkdir(parents=True, exist_ok=True)
    arq_estado = base / 'preparacao.json'
    estado_ant = {}
    if arq_estado.exists():
        try:
            estado_ant = {r['etapa']: r for r in json.loads(arq_estado.read_text(encoding='utf-8')).get('etapas', [])}
        except (OSError, ValueError, KeyError) as erro:
            print(f'[AVISO] preparacao.json anterior ilegível ({erro}); todas as etapas rodam de novo')
    so = {x.strip() for x in a.so.split(',') if x.strip()}
    resultados, inicio = [], time.perf_counter()
    impressao = None
    for nome, cmd, destino, cache_ok, esperados in etapas(pasta, a, base):
        if so and nome not in so:
            continue
        if cache_ok and impressao is None:
            impressao = impressao_fontes(base)
        r = rodar(nome, cmd, destino, cache_ok, estado_ant, impressao, a, esperados)
        resultados.append(r)
        print(f"{'[ERRO] ' if r['estado'] == 'erro' else ''}{nome}: {r['estado']} ({r.get('segundos', 0)} s)")
    total = round(time.perf_counter() - inicio, 1)
    estado = dict(em=datetime.now().isoformat(timespec='seconds'), cnpj=a.cnpj, segundos=total,
                  etapas=list({**estado_ant, **{r['etapa']: r for r in resultados}}.values()))
    arq_estado.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding='utf-8')
    (base / 'PREPARACAO.md').write_text(resumo_md(pasta, resultados, a.cnpj, a.razao, base), encoding='utf-8')
    falhas = [r['etapa'] for r in resultados if r['estado'] == 'erro']
    print(f'Total {total} s. Resumo: {base / "PREPARACAO.md"}')
    if falhas:
        print('[ERRO] etapas com erro: ' + ', '.join(falhas) + ' (detalhe em _base/preparacao.json)')
        return 1
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
