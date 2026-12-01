#!/usr/bin/env python3
"""Atualiza o catálogo de skills de terceiros em references/catalogo/.

Fontes : references/catalogo/fontes.json (lista de repositórios git)
Destino: references/catalogo/<fonte>/<skill>/...  (+ LICENSE da raiz do repositório)
Lock   : references/catalogo.lock.json

Padrão é dry-run. Use --aplicar para executar.
Nunca sobrescreve edição local silenciosamente (use --forcar para isso).
Saída: 0 = nada a fazer / aplicado sem conflitos; 1 = há conflitos não resolvidos;
       2 = erro (fonte inacessível, configuração inválida).
"""
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO = RAIZ / "references/catalogo"
DEST_REL = "references/catalogo"
FONTES = CATALOGO / "fontes.json"
LOCK = RAIZ / "references/catalogo.lock.json"
CHANGELOG = RAIZ / "CHANGELOG.md"
IGNORAR = {".DS_Store"}
LICENCAS = ("LICENSE", "LICENSE.md", "LICENSE.txt")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arquivos(pasta: Path):
    for p in sorted(pasta.rglob("*")):
        if ".git" in p.relative_to(pasta).parts:
            continue
        if p.is_file() and not p.is_symlink() and p.name not in IGNORAR:
            yield p


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} falhou: {r.stderr.strip()}")
    return r.stdout.strip()


def clonar(fonte: dict, tmp: Path) -> Path:
    dest = tmp / fonte["nome"]
    if fonte.get("esparso"):
        git("clone", "--depth", "1", "--filter=blob:none", "--sparse", fonte["repositorio"], str(dest))
        git("sparse-checkout", "set", fonte["caminho"], cwd=dest)
    else:
        git("clone", "--depth", "1", fonte["repositorio"], str(dest))
    return dest


def lista_ou_contagem(itens, prefixo):
    if not itens:
        return "0"
    itens = [i[len(prefixo):] if i.startswith(prefixo) else i for i in itens]
    return f"{len(itens)} (" + ", ".join(itens) + ")" if len(itens) <= 15 else _por_skill(itens)


def _por_skill(itens):
    por = {}
    for i in itens:
        k = i.split("/")[0]
        por[k] = por.get(k, 0) + 1
    return f"{len(itens)} (" + ", ".join(f"{k}: {v}" for k, v in sorted(por.items())) + ")"


def processar(fonte, clone, lock_fontes, a):
    nome = fonte["nome"]
    base_rel = f"{DEST_REL}/{nome}"
    base_dest = RAIZ / base_rel
    # "raiz": o repositório inteiro é uma skill só, com o nome dado
    skill_raiz = fonte.get("raiz")
    raiz_skills = clone / fonte.get("caminho", ".")
    if not raiz_skills.is_dir():
        raise RuntimeError(f"caminho '{fonte.get('caminho')}' não existe em {fonte['repositorio']}")
    commit = git("rev-parse", "HEAD", cwd=clone)
    data_commit = git("log", "-1", "--format=%cI", cwd=clone)

    escolha = [skill_raiz] if skill_raiz else fonte.get("skills", "todas")
    if escolha == "todas":
        skills = sorted(p.name for p in raiz_skills.iterdir() if p.is_dir() and not p.name.startswith("."))
    else:
        skills = list(escolha)

    fonte_map = {}
    for sk in skills:
        pasta = clone if skill_raiz else raiz_skills / sk
        if not pasta.is_dir():
            print(f"AVISO [{nome}]: skill da lista não existe na fonte: {sk}")
            continue
        for f in arquivos(pasta):
            fonte_map[f"{base_rel}/{sk}/{f.relative_to(pasta).as_posix()}"] = f
    licenca = None
    for n in LICENCAS:
        if (clone / n).is_file():
            licenca = n
            fonte_map[f"{base_rel}/LICENSE"] = clone / n
            break

    entrada_lock = lock_fontes.get(nome, {})
    lock_map = {f["path"]: f for f in entrada_lock.get("files", [])}

    novos, atualizados, conflitos, inalterados, removidos, locais = [], [], [], [], [], []
    for path, src in sorted(fonte_map.items()):
        dst = RAIZ / path
        s_src = sha(src)
        if not dst.exists():
            novos.append(path)
            continue
        s_dst = sha(dst)
        if s_dst == s_src:
            inalterados.append(path)
            continue
        e = lock_map.get(path)
        if e is not None and s_dst == e["sha256"]:
            atualizados.append(path)
        else:
            conflitos.append((path, e is None or s_src != e["sha256"]))

    for path in sorted(lock_map):
        if path not in fonte_map and (RAIZ / path).exists():
            removidos.append(path)
    if base_dest.is_dir():
        for f in arquivos(base_dest):
            path = f.relative_to(RAIZ).as_posix()
            if path not in fonte_map and path not in lock_map:
                locais.append(path)

    print(f"=== {nome} | {fonte['repositorio']}")
    print(f"Commit {commit[:12]} ({data_commit}) | {len(skills)} skills | {len(fonte_map)} arquivos na fonte"
          f" | licença: {licenca or 'não encontrada'}")

    def bloco(titulo, itens, fmt=lambda x: x):
        print(f"[{titulo}] {len(itens)}")
        for i in itens:
            print(f"  - {fmt(i)}")

    bloco("novo", novos)
    bloco("atualizado", atualizados)
    bloco("local-modificado (CONFLITO)", conflitos,
          lambda c: f"{c[0]}  -> " + ("a fonte TAMBÉM mudou; cópia local preservada" if c[1]
                                       else "só há edição local (fonte igual ao lock)"))
    bloco("removido-no-upstream", removidos,
          lambda p: f"{p}  -> " + ("será removido (--remover)" if a.remover else "mantido (use --remover)"))
    bloco("local-apenas (intocado)", locais)
    print(f"[inalterado] {len(inalterados)}\n")

    res = {"nome": nome, "commit": commit, "data_commit": data_commit, "skills": len(skills),
           "arquivos": len(fonte_map), "licenca": licenca, "novos": novos, "atualizados": atualizados,
           "conflitos": [c[0] for c in conflitos], "removidos": removidos, "perdidos": [],
           "removidos_feitos": [], "nova_entrada": None}

    if not a.aplicar:
        return res

    copiar = list(novos) + list(atualizados)
    if a.forcar:
        copiar += [c[0] for c in conflitos]
        res["perdidos"] = [c[0] for c in conflitos]
    for path in copiar:
        dst = RAIZ / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fonte_map[path], dst)
    if a.remover:
        for path in removidos:
            (RAIZ / path).unlink()
            res["removidos_feitos"].append(path)

    preservados = set(res["conflitos"]) if not a.forcar else set()
    remov_mantidos = set(removidos) - set(res["removidos_feitos"])
    novo_lock = []
    for path in sorted(set(fonte_map) | set(lock_map)):
        dst = RAIZ / path
        if not dst.is_file():
            continue
        if path in preservados and path in lock_map:
            novo_lock.append(dict(lock_map[path]))
        elif path in remov_mantidos:
            novo_lock.append(dict(lock_map[path]))
        else:
            novo_lock.append({"path": path, "sha256": sha(dst), "bytes": dst.stat().st_size})
    houve_mudanca = bool(novos or atualizados or res["removidos_feitos"] or res["perdidos"])
    res["nova_entrada"] = {
        "repositorio": fonte["repositorio"],
        "commit": commit,
        "data_commit": data_commit,
        "sincronizado_em": datetime.date.today().isoformat() if houve_mudanca or not entrada_lock
        else entrada_lock.get("sincronizado_em", datetime.date.today().isoformat()),
        "files": novo_lock,
    }
    res["mudou"] = houve_mudanca
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aplicar", action="store_true", help="executa (padrão: dry-run)")
    ap.add_argument("--forcar", action="store_true", help="sobrescreve edições locais (lista o que perdeu)")
    ap.add_argument("--remover", action="store_true", help="remove arquivos que sumiram do upstream")
    ap.add_argument("--fonte", help="roda só a fonte com este nome")
    a = ap.parse_args()

    if not FONTES.is_file():
        print(f"ERRO: lista de fontes não encontrada: {FONTES}")
        return 2
    fontes = json.loads(FONTES.read_text())
    if a.fonte:
        fontes = [f for f in fontes if f["nome"] == a.fonte]
        if not fontes:
            print(f"ERRO: fonte '{a.fonte}' não existe em {FONTES.name}")
            return 2

    lock = json.loads(LOCK.read_text()) if LOCK.is_file() else {"schema_version": 1, "fontes": {}}
    lock.setdefault("fontes", {})

    print(f"Modo: {'APLICAR' if a.aplicar else 'dry-run (nada será alterado)'}"
          f"{' +forcar' if a.forcar else ''}{' +remover' if a.remover else ''}\n")

    tmp = Path(tempfile.mkdtemp(prefix="catalogo-"))
    resultados, erros = [], []
    try:
        for fonte in fontes:
            try:
                clone = clonar(fonte, tmp)
                resultados.append(processar(fonte, clone, lock["fontes"], a))
            except (RuntimeError, OSError, KeyError) as e:
                print(f"ERRO [{fonte.get('nome', '?')}]: {e}\n")
                erros.append(fonte.get("nome", "?"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total_conf = sum(len(r["conflitos"]) for r in resultados)
    conflito_aberto = total_conf > 0 and not a.forcar
    mudou = any(r["novos"] or r["atualizados"] or (a.remover and r["removidos"])
                or (a.forcar and r["conflitos"]) for r in resultados)

    if not a.aplicar:
        if conflito_aberto:
            print("Há conflitos (edições locais). Revise antes de aplicar; --forcar sobrescreve.")
        elif mudou:
            print("Execute com --aplicar para efetivar o plano.")
        elif not erros:
            print("Nada a fazer: cópias locais em dia com as fontes.")
        return 2 if erros else (1 if conflito_aberto else 0)

    for r in resultados:
        lock["fontes"][r["nome"]] = r["nova_entrada"]
    lock["fontes"] = dict(sorted(lock["fontes"].items()))
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")

    if mudou:
        hoje = datetime.date.today().isoformat()
        linhas = [f"## [sync-catalogo {hoje}]"]
        for r in resultados:
            if not (r["novos"] or r["atualizados"] or r["conflitos"] or r["removidos"] or r["perdidos"]):
                continue
            pre = f"{DEST_REL}/{r['nome']}/"
            linhas.append(f"- {r['nome']}: commit {r['commit'][:12]} ({r['data_commit']})")
            linhas.append(f"  - novos: {lista_ou_contagem(r['novos'], pre)}")
            linhas.append(f"  - atualizados: {lista_ou_contagem(r['atualizados'], pre)}")
            if a.forcar and r["perdidos"]:
                linhas.append(f"  - sobrescritos com --forcar (edição local PERDIDA): {len(r['perdidos'])}")
                linhas += [f"    - {p}" for p in r["perdidos"]]
            preserv = [] if a.forcar else r["conflitos"]
            linhas.append(f"  - conflitos preservados (local-modificado): {len(preserv)}")
            linhas += [f"    - {p}" for p in preserv]
            linhas.append(f"  - removidos no upstream: {len(r['removidos'])}"
                          + ("" if a.remover else " (mantidos; use --remover)"))
            linhas += [f"    - {p}" for p in r["removidos"]]
        entrada = "\n".join(linhas) + "\n\n"
        antigo = CHANGELOG.read_text() if CHANGELOG.is_file() else ""
        if antigo.startswith("# "):
            cab, _, resto = antigo.partition("\n")
            CHANGELOG.write_text(cab + "\n\n" + entrada + resto.lstrip("\n"))
        else:
            CHANGELOG.write_text(entrada + antigo)

    for r in resultados:
        print(f"Aplicado [{r['nome']}]: {len(r['novos'])} novos, {len(r['atualizados'])} atualizados, "
              f"{len(r['perdidos'])} sobrescritos (--forcar), {len(r['removidos_feitos'])} removidos. "
              f"Lock: {len(r['nova_entrada']['files'])} arquivos.")
        for p in r["perdidos"]:
            print(f"  edição local perdida: {p}")
    if erros:
        print(f"ERRO: fontes com falha: {', '.join(erros)}")
        return 2
    if conflito_aberto:
        print(f"ATENÇÃO: {total_conf} conflito(s) preservado(s) (edição local). Resolva manualmente ou use --forcar.")
        return 1
    if not mudou:
        print("Nada a fazer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
