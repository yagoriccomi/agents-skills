#!/usr/bin/env python3
"""Espelha a documentação da uazapi (docs.uazapi.com) em references/.

O site publica cada página em markdown puro, então não há raspagem de HTML:
a lista de páginas vem do sitemap.xml e do llms.txt, e cada .md é baixado como está.
Também baixa o contrato OpenAPI, o release.json, o llms.txt e o llms-full.txt.

Uso: python3 atualizar-docs.py            (recria references/docs do zero)
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://docs.uazapi.com"
RAIZ = Path(__file__).resolve().parent.parent / "references"
DOCS = RAIZ / "docs"
UA = {"User-Agent": "docs-mirror/1.0", "Accept": "text/markdown, */*"}


def baixar(url: str) -> bytes:
    ultimo = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - tenta de novo e relata no fim
            ultimo = e
    raise RuntimeError(f"{url}: {ultimo}")


def destino(url: str) -> Path:
    """/docs/collections/x.md -> guias/x.md ; /docs/collections/changelog/v.md -> changelog/v.md ;
    /reference/x.md -> reference/operacoes/x.md ; /reference/<grupo>/x.md -> reference/<grupo>/x.md"""
    caminho = urllib.parse.unquote(url[len(BASE):].lstrip("/"))
    if caminho.startswith("docs/collections/changelog/"):
        return DOCS / "changelog" / caminho.split("/")[-1]
    if caminho.startswith("docs/collections/"):
        return DOCS / "guias" / caminho[len("docs/collections/"):]
    if caminho.startswith("reference/"):
        resto = caminho[len("reference/"):]
        return DOCS / "reference" / (resto if "/" in resto else f"operacoes/{resto}")
    return DOCS / "outros" / caminho


def main() -> int:
    RAIZ.mkdir(parents=True, exist_ok=True)
    sitemap = baixar(f"{BASE}/sitemap.xml").decode()
    llms = baixar(f"{BASE}/llms.txt").decode()
    urls = set(re.findall(r"<loc>([^<]+\.md)</loc>", sitemap))
    urls |= set(re.findall(r"\((https://docs\.uazapi\.com/[^)\s]+\.md)\)", llms))
    urls = sorted(urls)

    novo = RAIZ / "docs.novo"
    shutil.rmtree(novo, ignore_errors=True)
    falhas: list[str] = []

    def pegar(url: str) -> None:
        try:
            corpo = baixar(url).decode("utf-8", "replace")
            if corpo.lstrip().lower().startswith("<!doctype html"):
                raise RuntimeError(f"{url}: veio HTML, não markdown")
            arq = novo / destino(url).relative_to(DOCS)
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(f"<!-- source: {url} -->\n\n{corpo}", encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            falhas.append(str(e))

    with cf.ThreadPoolExecutor(8) as pool:
        list(pool.map(pegar, urls))

    if falhas:
        print(f"{len(falhas)} falha(s); references/docs anterior foi mantido:", *falhas, sep="\n  ")
        return 1

    shutil.rmtree(DOCS, ignore_errors=True)
    novo.rename(DOCS)

    (RAIZ / "llms.txt").write_text(llms, encoding="utf-8")
    (RAIZ / "llms-full.txt").write_bytes(baixar(f"{BASE}/llms-full.txt"))
    (RAIZ / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    openapi = json.loads(baixar(f"{BASE}/openapi-bundled.json"))
    (RAIZ / "openapi-bundled.json").write_text(
        json.dumps(openapi, ensure_ascii=False, indent=1), encoding="utf-8")
    release = baixar(f"{BASE}/release.json").decode()
    (RAIZ / "release.json").write_text(release, encoding="utf-8")

    # Índice de rotas: uma linha por operação, para achar o arquivo pelo caminho HTTP.
    linhas = []
    for rota, metodos in sorted(openapi.get("paths", {}).items()):
        for metodo, op in metodos.items():
            if not isinstance(op, dict) or "operationId" not in op:
                continue
            tags = ",".join(op.get("tags", []))
            linhas.append(f"{metodo.upper()} {rota} | {op['operationId']} | {tags} | {op.get('summary', '')}")
    (RAIZ / "rotas.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    hoje = dt.date.today().isoformat()
    versao = openapi.get("info", {}).get("version", "?")
    (RAIZ / "coletado-em.txt").write_text(
        f"{hoje} | API {versao} | {len(urls)} páginas | {len(linhas)} operações\n", encoding="utf-8")
    print(f"ok: {len(urls)} páginas, {len(linhas)} operações, API {versao}, {hoje}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
