"""Versão imutável por execução (2.3.0; pedido do Diego, padrão do BAT).

Cada execução de diagnóstico roda de UMA versão publicada da skill, nunca da pasta instalada:

- publicar: copia a skill instalada e as irmãs que ela chama (montador do Sumário e e-mail) para
  `~/.claude/diagnostico-v2-versoes/<versão>-<hash12>/`, com `manifesto.json` (sha256 por arquivo) e o histórico
  `historico.json` (publicada, revertida). A mesma árvore (mesmo hash) não se publica duas vezes;
- fixar: o ticket 01 (ou a primeira rodada do supervisor) grava `.scratch/diagnostico/versao.json` com versão, release,
  hash e caminho; `decisoes.md` registra a linha. O supervisor se relança a partir da cópia fixada, e tudo o que ele
  lança (workers `claude -p` com `<skill>` resolvido, motor, montador, e-mail) usa a mesma cópia;
- conferir: antes de cada processo, a cópia fixada é conferida (tamanho e data; hash na largada e na migração).
  Alterada, a execução para: desenvolvimento nunca altera execução em curso;
- migrar: só com pedido explícito (`supervisor.py ... --migrar-versao "<motivo>"`): evento `migracao_versao`,
  ADR em `docs/adr/` e a lista `migracoes` no `versao.json`. Execução antiga sem `versao.json` é adotada uma vez,
  também registrada (ADR), com a versão de origem que estava no estado do supervisor;
- reverter: `versoes.py reverter <versão-hash>` aponta a instalada de volta para uma publicada (copia a árvore
  publicada sobre a instalada) e registra no histórico.

Uso: python versoes.py publicar | listar | conferir <caminho> | reverter <pasta publicada>
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
SKILL = AQUI.parent
IRMAS = ('diagnostico-v2',)   # 2.3.17: montador do Sumário e e-mail moram dentro da diagnostico-v2
IGNORAR = ('__pycache__', '.pytest_cache', '_acervos')


def raiz_versoes() -> Path:
    from controle_execucao import diretorio
    return Path(os.environ.get('DIAG_V2_VERSOES') or (diretorio() / 'versoes'))


def _agora() -> str:
    return datetime.now().isoformat(timespec='seconds')


def _ler(p: Path, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return padrao


def _arquivos(base: Path):
    for s in IRMAS:
        d = base / s
        if not d.is_dir():
            continue
        for p in sorted(d.rglob('*')):
            if p.is_file() and not any(x in p.parts for x in IGNORAR):
                yield f'{s}/{p.relative_to(d).as_posix()}', p


def manifesto(base: Path) -> dict:
    out = {}
    for rel, p in _arquivos(base):
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def hash_manifesto(man: dict) -> str:
    return hashlib.sha256(json.dumps(man, sort_keys=True).encode('utf-8')).hexdigest()


def _release(base: Path) -> dict:
    return _ler(base / 'diagnostico-v2' / 'skill_release.json', {}) or {}


def publicar(instalada: Path | None = None) -> dict:
    """Publica a árvore instalada (as três irmãs). Idempotente pelo hash."""
    base = Path(instalada or SKILL.parent)
    man = manifesto(base)
    h = hash_manifesto(man)
    rel = _release(base)
    versao = str(rel.get('versao') or 'sem-versao')
    destino = raiz_versoes() / f'{versao}-{h[:12]}'
    if not (destino / 'manifesto.json').is_file():
        tmp = destino.with_name(destino.name + '.tmp')
        if tmp.exists():
            shutil.rmtree(tmp)
        for s in IRMAS:
            if (base / s).is_dir():
                shutil.copytree(base / s, tmp / s, ignore=shutil.ignore_patterns(*IGNORAR))
        (tmp / 'manifesto.json').write_text(json.dumps(man, indent=0), encoding='utf-8')
        (tmp / 'publicacao.json').write_text(json.dumps(
            {'versao': versao, 'release': rel.get('release'), 'hash': h, 'publicada_em': _agora(), 'origem': str(base)},
            ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(destino)
        _historico({'acao': 'publicada', 'versao': versao, 'release': rel.get('release'), 'hash': h,
                    'caminho': str(destino), 'em': _agora()})
    return {'versao': versao, 'release': rel.get('release'), 'hash': h, 'caminho': str(destino)}


def _historico(item: dict):
    p = raiz_versoes() / 'historico.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    h = _ler(p, []) or []
    h.append(item)
    p.write_text(json.dumps(h, ensure_ascii=False, indent=1), encoding='utf-8')


def listar() -> list:
    return _ler(raiz_versoes() / 'historico.json', []) or []


def conferir(caminho, profundo: bool = True) -> list:
    """Falhas de integridade da versão publicada (arquivo alterado, removido ou acrescentado)."""
    base = Path(caminho)
    man = _ler(base / 'manifesto.json')
    if not isinstance(man, dict):
        return [f'versão sem manifesto: {base}']
    atual = manifesto(base) if profundo else None
    if atual is None:
        return []
    falhas = [f'alterado: {k}' for k in man if k in atual and atual[k] != man[k]]
    falhas += [f'removido: {k}' for k in man if k not in atual]
    falhas += [f'acrescentado: {k}' for k in atual if k not in man]
    return falhas


def assinatura_rapida(caminho) -> dict:
    """Tamanho e data de cada arquivo (conferência barata antes de cada processo)."""
    return {rel: (p.stat().st_size, p.stat().st_mtime_ns) for rel, p in _arquivos(Path(caminho))}


def versao_da_execucao(raiz_tracker: Path):
    return _ler(Path(raiz_tracker) / 'versao.json')


def versao_bat() -> dict:
    """Identificação do BAT que preparou o cliente (o progresso.json do BAT não grava release nem hash): pasta e hash
    dos scripts. Sem a pasta, registra que não foi possível identificar."""
    pasta = Path(os.environ.get('DIAG_V2_BAT') or r'T:\Script para Processar NCM\versoes\v2')
    try:
        arqs = sorted(p for p in pasta.rglob('*') if p.is_file() and p.suffix.lower() in
                      ('.py', '.ps1', '.bat', '.cmd', '.json', '.md', '.bas', '.vbs') and '__pycache__' not in p.parts)
    except OSError:
        arqs = []
    if not arqs:
        return {'caminho': str(pasta), 'identificado': False}
    h = hashlib.sha256()
    for p in arqs:
        h.update(p.relative_to(pasta).as_posix().encode('utf-8'))
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return {'caminho': str(pasta), 'identificado': True, 'arquivos': len(arqs), 'hash': h.hexdigest()}


def fixar(raiz_tracker: Path, pub: dict, origem: str = 'nova', anterior: str | None = None) -> dict:
    """Grava a versão da execução; registra em decisoes.md (e ADR quando é adoção de execução antiga)."""
    raiz_tracker = Path(raiz_tracker)
    raiz_tracker.mkdir(parents=True, exist_ok=True)
    reg = dict(pub, fixada_em=_agora(), origem=origem, migracoes=[], bat=versao_bat())
    if anterior:
        reg['versao_anterior_registrada'] = anterior
    (raiz_tracker / 'versao.json').write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding='utf-8')
    linha = (f'\n- Versão da skill desta execução: {pub["versao"]} ({pub.get("release")}), hash {pub["hash"][:12]}, '
             f'em `{pub["caminho"]}` ({origem}; {reg["fixada_em"]}). A execução roda só desta cópia.\n')
    with open(raiz_tracker / 'decisoes.md', 'a', encoding='utf-8') as f:
        f.write(linha)
    if origem == 'adocao':
        _adr(raiz_tracker, 'adocao-de-versao',
             f'Execução iniciada antes da versão imutável ({anterior or "versão não registrada"}) adotada na '
             f'{pub["versao"]} (hash {pub["hash"][:12]}). A partir daqui roda só desta cópia; o aceite novo reconfere '
             'o que já está pronto e reabre só o que deixou de passar.')
    return reg


def migrar(raiz_tracker: Path, pub: dict, motivo: str) -> dict:
    raiz_tracker = Path(raiz_tracker)
    reg = versao_da_execucao(raiz_tracker) or {}
    de = f'{reg.get("versao")} ({str(reg.get("hash"))[:12]})'
    novo = dict(pub, fixada_em=reg.get('fixada_em'), origem=reg.get('origem'),
                migracoes=list(reg.get('migracoes') or []) + [{'de': de, 'para': f'{pub["versao"]} ({pub["hash"][:12]})',
                                                               'em': _agora(), 'motivo': motivo}])
    (raiz_tracker / 'versao.json').write_text(json.dumps(novo, ensure_ascii=False, indent=1), encoding='utf-8')
    _adr(raiz_tracker, 'migracao-de-versao', f'Migração registrada de {de} para {pub["versao"]} '
                                             f'({pub["hash"][:12]}). Motivo: {motivo}. O aceite novo reconfere o que '
                                             'já está pronto e reabre só o que deixou de passar.')
    with open(raiz_tracker / 'decisoes.md', 'a', encoding='utf-8') as f:
        f.write(f'\n- Migração de versão: {de} → {pub["versao"]} ({pub["hash"][:12]}), {_agora()}. Motivo: {motivo}.\n')
    return novo


def _adr(raiz_tracker: Path, titulo: str, texto: str):
    d = raiz_tracker.parent.parent / 'docs' / 'adr'               # <cliente>/2. Diagnóstico/docs/adr (como o 01)
    d.mkdir(parents=True, exist_ok=True)
    n = 1 + max([int(p.name[:4]) for p in d.glob('[0-9][0-9][0-9][0-9]-*.md')] or [0])
    (d / f'{n:04d}-{titulo}.md').write_text(f'# {n:04d} · {titulo.replace("-", " ").capitalize()}\n\n'
                                           f'Data: {_agora()}\n\n{texto}\n', encoding='utf-8')


def reverter(publicada) -> dict:
    """Instalada volta a ser a árvore de uma versão publicada (a que está instalada é publicada antes, para não se
    perder). Execuções fixadas não mudam."""
    pub = Path(publicada)
    if conferir(pub):
        raise ValueError(f'versão publicada alterada: {pub}')
    atual = publicar()
    base = SKILL.parent
    for s in IRMAS:
        if (pub / s).is_dir():
            shutil.rmtree(base / s, ignore_errors=True)
            shutil.copytree(pub / s, base / s)
    info = _ler(pub / 'publicacao.json', {}) or {}
    _historico({'acao': 'revertida', 'para': info.get('versao'), 'hash': info.get('hash'), 'caminho': str(pub),
                'antes': atual, 'em': _agora()})
    return info


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'listar'
    if cmd == 'publicar':
        print(json.dumps(publicar(), ensure_ascii=False, indent=1))
    elif cmd == 'conferir':
        f = conferir(sys.argv[2])
        print(json.dumps(f or 'íntegra', ensure_ascii=False, indent=1))
        sys.exit(1 if f else 0)
    elif cmd == 'reverter':
        print(json.dumps(reverter(sys.argv[2]), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(listar(), ensure_ascii=False, indent=1))
