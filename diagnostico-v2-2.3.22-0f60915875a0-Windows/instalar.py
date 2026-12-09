"""Instala o pacote conferido sob o perfil do usuário atual."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSAO = "2.3.22-0f60915875a0"
HASH = "0f60915875a067600fc239927e4fb7be77597d33e5144025863268786ffb30f6"
COMMIT = "9d5a92102f29f6afa26558fc0554580d813df480"


def conferir(pasta):
    info = json.loads((pasta / "publicacao.json").read_text("utf-8"))
    if (info["hash"], info["commit"], info["versao"]) != (HASH, COMMIT, "2.3.22"):
        raise ValueError("Identidade divergente em publicacao.json.")
    manifesto = json.loads((pasta / "manifesto.json").read_text("utf-8"))
    if hashlib.sha256(json.dumps(manifesto, sort_keys=True).encode()).hexdigest() != HASH:
        raise ValueError("Manifesto divergente.")
    arquivos = {p.relative_to(pasta).as_posix(): p for p in (pasta / "diagnostico-v2").rglob("*")
                if p.is_file() and "__pycache__" not in p.parts}
    if set(arquivos) != set(manifesto):
        raise ValueError("Conjunto de arquivos da skill divergente.")
    for nome, p in arquivos.items():
        if not p.resolve().is_relative_to(pasta.resolve()):
            raise ValueError(f"Arquivo externo ao pacote: {nome}")
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != manifesto[nome]:
                raise ValueError(f"Arquivo divergente: {nome}")


def instalar():
    if sys.platform != "win32" or sys.version_info < (3, 12):
        raise RuntimeError("Use o Python 3.12 ou superior no Windows. Ambiente de referência: Python 3.14 x64.")
    origem = Path(__file__).resolve().parent / VERSAO
    conferir(origem)
    destino = Path(os.environ["LOCALAPPDATA"]) / "diagnostico-v2-execucao" / "versoes" / VERSAO
    alvo = destino / "diagnostico-v2"
    links = [Path.home() / app / "skills" / "diagnostico-v2" for app in (".agents", ".claude")]
    for link in links:
        if os.path.lexists(link) and (not link.is_junction() or link.resolve() != alvo.resolve()):
            raise RuntimeError(f"Instalação anterior encontrada em {link}. Use o procedimento de atualização desse computador.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists():
        with tempfile.TemporaryDirectory(dir=destino.parent, prefix="transferencia-") as stage:
            copia = Path(stage) / VERSAO
            shutil.copytree(origem, copia)
            conferir(copia)
            copia.rename(destino)
    conferir(destino)
    novos = []
    try:
        for link in links:
            if not os.path.lexists(link):
                link.parent.mkdir(parents=True, exist_ok=True)
                env = dict(os.environ, DIAG_LINK=str(link), DIAG_ALVO=str(alvo))
                subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                                "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path $env:DIAG_LINK -Target $env:DIAG_ALVO | Out-Null"],
                               env=env, check=True)
                novos.append(link)
        sys.path.insert(0, str(alvo / "scripts"))
        from atualizacao_pf import publicacao_ativa
        info = publicacao_ativa(profunda=True)
        if info["hash"] != HASH:
            raise ValueError("A publicação ativa diverge do pacote.")
    except BaseException:
        for link in reversed(novos):
            if link.is_junction() and link.resolve() == alvo.resolve():
                link.rmdir()
        raise
    print(f"Instalação conferida em Claude e Codex: {VERSAO}\n{alvo}")


if __name__ == "__main__":
    try:
        instalar()
    except Exception as erro:
        print(f"Instalação interrompida: {erro}", file=sys.stderr)
        raise SystemExit(1)
