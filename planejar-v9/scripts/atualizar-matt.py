#!/usr/bin/env python3
"""Atualiza a vendorização das skills do plugin mattpocock-skills.

Fonte : ~/.claude/plugins/marketplaces/mattpocock
Destino: references/mattpocock/skills/<caminho relativo a skills/>
Lock   : references/mattpocock.lock.json

Padrão é dry-run. Use --aplicar para executar.
Nunca sobrescreve edição local silenciosamente (use --forcar para isso).
Saída: 0 = nada a fazer / aplicado sem conflitos; 1 = há conflitos não resolvidos.
"""
import argparse
import datetime
import hashlib
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = Path.home() / ".claude/plugins/marketplaces/mattpocock"
DEST_REL = "references/mattpocock"
LOCK = RAIZ / "references/mattpocock.lock.json"
CHANGELOG = RAIZ / "CHANGELOG.md"
IGNORAR = {".DS_Store"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arquivos(pasta: Path):
    for p in sorted(pasta.rglob("*")):
        if p.is_file() and not p.is_symlink() and p.name not in IGNORAR:
            yield p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aplicar", action="store_true", help="executa (padrão: dry-run)")
    ap.add_argument("--forcar", action="store_true", help="sobrescreve edições locais (lista o que perdeu)")
    ap.add_argument("--remover", action="store_true", help="remove arquivos que sumiram do upstream")
    a = ap.parse_args()

    plugin_json = FONTE / ".claude-plugin/plugin.json"
    if not plugin_json.is_file():
        print(f"ERRO: fonte não encontrada: {plugin_json}")
        return 2
    plugin = json.loads(plugin_json.read_text())
    versao = plugin["version"]
    skills = [s[2:] if s.startswith("./") else s for s in plugin["skills"]]  # skills/engineering/tdd
    skills_rel = [s[len("skills/"):] if s.startswith("skills/") else s for s in skills]

    lock = json.loads(LOCK.read_text()) if LOCK.is_file() else {
        "schema_version": 1, "source": plugin.get("repository", ""), "files": []}
    lock_map = {f["path"]: f for f in lock["files"]}

    # arquivos da fonte: path de projeto -> Path de origem
    fonte_map = {}
    for sk in skills:
        base = FONTE / sk
        if not base.is_dir():
            print(f"AVISO: skill da lista não existe na fonte: {sk}")
            continue
        for f in arquivos(base):
            rel = f.relative_to(FONTE / "skills").as_posix()
            fonte_map[f"{DEST_REL}/skills/{rel}"] = f

    novos, atualizados, conflitos, inalterados, removidos, locais = [], [], [], [], [], []
    # conflitos: (path, fonte_mudou)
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
        entrada = lock_map.get(path)
        if entrada is not None and s_dst == entrada["sha256"]:
            atualizados.append(path)
        else:
            # edição local (ou sem baseline no lock e divergente da fonte)
            fonte_mudou = entrada is None or s_src != entrada["sha256"]
            conflitos.append((path, fonte_mudou))

    # removidos no upstream: no lock, skill ainda na lista, arquivo sumiu da fonte
    for path in sorted(lock_map):
        if path in fonte_map:
            continue
        pre = f"{DEST_REL}/skills/"
        if not path.startswith(pre):
            continue
        resto = path[len(pre):]
        if any(resto.startswith(s + "/") for s in skills_rel) and (RAIZ / path).exists():
            removidos.append(path)

    # local-apenas: em disco, sem entrada no lock e fora da fonte
    destino = RAIZ / DEST_REL
    if destino.is_dir():
        for f in arquivos(destino):
            path = f.relative_to(RAIZ).as_posix()
            if path not in fonte_map and path not in lock_map:
                locais.append(path)

    # ---------- relatório ----------
    print(f"Plugin mattpocock-skills {versao} | {len(skills)} skills | {len(fonte_map)} arquivos na fonte")
    print(f"Modo: {'APLICAR' if a.aplicar else 'dry-run (nada será alterado)'}"
          f"{' +forcar' if a.forcar else ''}{' +remover' if a.remover else ''}\n")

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

    houve_conflito_nao_resolvido = bool(conflitos) and not a.forcar
    nada = not (novos or atualizados or (a.remover and removidos) or (a.forcar and conflitos))

    if not a.aplicar:
        if nada and not conflitos:
            print("Nada a fazer: cópias locais em dia com a fonte.")
        elif conflitos:
            print("Há conflitos (edições locais). Revise antes de aplicar; --forcar sobrescreve.")
        else:
            print("Execute com --aplicar para efetivar o plano.")
        return 1 if conflitos else 0

    # ---------- aplicar ----------
    perdidos = []  # edições locais sobrescritas por --forcar
    copiar = list(novos) + list(atualizados)
    if a.forcar:
        copiar += [c[0] for c in conflitos]
        perdidos = [c[0] for c in conflitos]
    for path in copiar:
        dst = RAIZ / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fonte_map[path], dst)
    removidos_feitos = []
    if a.remover:
        for path in removidos:
            (RAIZ / path).unlink()
            removidos_feitos.append(path)

    # conflitos preservados mantêm a base do lock antiga (senão a próxima execução
    # trataria a edição local como "atualizado" e a sobrescreveria em silêncio)
    preservados = [c[0] for c in conflitos] if not a.forcar else []
    novo_lock = []
    if destino.is_dir():
        for f in arquivos(destino):
            path = f.relative_to(RAIZ).as_posix()
            if path in preservados and path in lock_map:
                novo_lock.append(dict(lock_map[path]))
            else:
                novo_lock.append({"path": path, "sha256": sha(f), "bytes": f.stat().st_size})
    hoje = datetime.date.today().isoformat()
    lock["plugin_version"] = versao
    lock["retrieved_on"] = hoje
    lock["files"] = sorted(novo_lock, key=lambda x: x["path"])
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")

    # ---------- CHANGELOG ----------
    def lista_ou_contagem(itens):
        if not itens:
            return "0"
        if len(itens) <= 15:
            return f"{len(itens)} ({', '.join(i.replace(DEST_REL + '/skills/', '') for i in itens)})"
        por = {}
        for i in itens:
            sk = "/".join(i.replace(DEST_REL + "/skills/", "").split("/")[:2])
            por[sk] = por.get(sk, 0) + 1
        return f"{len(itens)} (" + ", ".join(f"{k}: {v}" for k, v in sorted(por.items())) + ")"

    linhas = [f"## [sync-matt {hoje}] plugin {versao}",
              f"- novos: {lista_ou_contagem(novos)}",
              f"- atualizados: {lista_ou_contagem(atualizados)}"]
    if a.forcar and perdidos:
        linhas.append(f"- sobrescritos com --forcar (edição local PERDIDA): {len(perdidos)}")
        linhas += [f"  - {p}" for p in perdidos]
    linhas.append(f"- conflitos preservados (local-modificado): {len(preservados)}")
    linhas += [f"  - {p}" for p in preservados]
    linhas.append(f"- removidos no upstream: {len(removidos)}"
                  + ("" if a.remover else " (mantidos; use --remover)"))
    linhas += [f"  - {p}" for p in removidos]
    entrada = "\n".join(linhas) + "\n\n"
    if nada and not conflitos:
        entrada = None  # idempotência: não polui o CHANGELOG sem mudança
    if entrada:
        antigo = CHANGELOG.read_text() if CHANGELOG.is_file() else ""
        if antigo.startswith("# "):
            cab, _, resto = antigo.partition("\n")
            CHANGELOG.write_text(cab + "\n\n" + entrada + resto.lstrip("\n"))
        else:
            CHANGELOG.write_text(entrada + antigo)

    print(f"Aplicado: {len(novos)} novos, {len(atualizados)} atualizados, "
          f"{len(perdidos)} sobrescritos (--forcar), {len(removidos_feitos)} removidos. "
          f"Lock regenerado ({len(novo_lock)} arquivos).")
    if perdidos:
        print("Edições locais perdidas por --forcar:")
        for p in perdidos:
            print(f"  - {p}")
    if houve_conflito_nao_resolvido:
        print(f"ATENÇÃO: {len(conflitos)} conflito(s) preservado(s) (edição local). Resolva manualmente ou use --forcar.")
        return 1
    if nada and not conflitos:
        print("Nada a fazer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
