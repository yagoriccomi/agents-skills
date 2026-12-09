"""Reaproveita validação de produtor quando a assinatura completa cabe na leitura local."""
from __future__ import annotations

import datetime as dt
import hashlib
import os
import re
from functools import lru_cache
from itertools import chain
from pathlib import Path

import controle_execucao as CTRL

MAX_BYTES = 48 * 1024 * 1024
MAX_ARQUIVOS = 1800
IGNORAR = {'_teste', '__pycache__', '.pytest_cache', 'cache_fontes', 'cache_universo.json'}


def _arvore(pasta):
    for raiz, dirs, nomes in os.walk(pasta):
        dirs[:] = sorted(n for n in dirs if n not in IGNORAR)
        for nome in sorted(nomes):
            if nome not in IGNORAR and not nome.startswith('~$'):
                yield Path(raiz) / nome


@lru_cache(maxsize=32)
def _acervo_excede(cli, diag, base):
    """Pula o cache caro em acervos grandes antes de abrir as fontes. A decisão vale para a rodada."""
    import inventario

    consultas = inventario.reconhecer_consultas(diag)
    abas = (Path(n) for por_codigo in consultas.values() for nomes in por_codigo.values() for n in nomes)
    bytes_vistos, quantidade = 0, 0
    for p in chain(abas, _arvore(cli / '1. Documentos'), _arvore(base)):
        bytes_vistos += p.stat().st_size
        quantidade += 1
        if bytes_vistos > MAX_BYTES or quantidade > MAX_ARQUIVOS:
            return True
    return False


def _hashes(paths, limite=True):
    h, bytes_lidos, quantidade = hashlib.sha256(), 0, 0
    try:
        for p in sorted(set(paths)):
            h.update(str(p).encode('utf-8') + b'\0')
            if not p.is_file():
                h.update(b'ausente\0')
                continue
            st = p.stat()
            bytes_lidos += st.st_size
            quantidade += 1
            if limite and (bytes_lidos > MAX_BYTES or quantidade > MAX_ARQUIVOS):
                return None
            with p.open('rb') as f:
                h.update(hashlib.file_digest(f, 'sha256').digest())
            fim = p.stat()
            if (st.st_size, st.st_mtime_ns) != (fim.st_size, fim.st_mtime_ns):
                return None
    except OSError:
        return None
    return h.hexdigest()


def assinatura(tr, t):
    import inventario

    if _acervo_excede(tr.cli, tr.d, tr.base):
        return None
    pasta = Path(__file__).resolve().parent
    fontes = [tr.raiz / n for n in ('plano.md', 'decisoes.md', 'revisao.md', 'versao.json')]
    fontes += [tr.raiz.parent.parent / 'GLOSSARY.md', tr.an / 'contexto.md', tr.an / 'especificacao.json']
    fontes += list(_arvore(tr.base)) + list(_arvore(tr.cli / '1. Documentos'))
    fontes += list(_arvore(tr.raiz / 'contraprova')) + list(_arvore(tr.raiz.parent.parent / 'docs'))
    fontes += [p for p in tr.d.iterdir() if p.is_file()]
    fontes += [p for p in tr.an.iterdir() if p.is_file()] if tr.an.is_dir() else []
    for por_codigo in inventario.reconhecer_consultas(tr.d).values():
        for nomes in por_codigo.values():
            fontes.extend(Path(n) for n in nomes)
    regras = _hashes(list(_arvore(pasta)) + list(_arvore(pasta.parent / 'references')))
    entrada = _hashes(fontes)
    # As frentes compartilham várias verificações de unicidade e escopo. O resultado depende desses contratos.
    grafo = {p.name: re.sub(r'^\*\*(?:Status|Agente):\*\*.*\n?', '', p.read_text(encoding='utf-8'), flags=re.M)
             for p in tr.issues.glob('*.md')}
    dependencias = []
    for s in tr.saidas.glob('[0-8][0-9]'):
        if s.name != t.id:
            dependencias.extend(s / n for n in ('julgamento.json', 'checklist.json', 'recortes.py'))
    deps = _hashes(dependencias)
    saidas = _hashes(_arvore(tr.saida(t.id)))
    if None in (regras, entrada, deps, saidas):
        return None   # grandes acervos ou leitura concorrente: o gate original decide
    return {'regras': regras, 'entradas': entrada, 'dependencias': CTRL.resumo_hash([grafo, deps]), 'saidas': saidas,
            'data': dt.date.today().isoformat()}


def aceitar(tr, t, validar, metricas):
    antes = assinatura(tr, t)
    recibo = tr.raiz / 'supervisor' / 'aceites-p0' / f'{t.id}.json'
    r = CTRL.ler(recibo, {}) if antes else {}
    if antes and r.get('aceite') == 'aprovado' and r.get('assinatura') == antes:
        metricas['cache'] = 'hit'
        return True
    metricas['cache'] = 'miss' if antes else 'sem_assinatura'
    r = validar()
    if r.ok and antes is not None and assinatura(tr, t) == antes:
        try:
            CTRL.gravar(recibo, {'versao': 1, 'aceite': 'aprovado', 'assinatura': antes})
        except OSError:
            metricas['cache'] = 'sem_gravacao'
    return r
