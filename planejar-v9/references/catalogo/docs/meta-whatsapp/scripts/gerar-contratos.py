#!/usr/bin/env python3
"""Gera catálogos a partir dos OpenAPI oficiais versionados da Meta."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

import yaml


HTTP_METHODS = ("get", "post", "put", "patch", "delete", "head", "options")


def compact_schema(value):
    if not isinstance(value, dict):
        return value
    if "$ref" in value:
        return {"$ref": value["$ref"]}
    result = {}
    for key in ("type", "format", "enum", "items", "properties", "required", "oneOf", "anyOf"):
        if key in value:
            result[key] = value[key]
    return result or {key: value[key] for key in value if key in ("description", "default", "example")}


def route_entry(path, method, operation, spec_path, spec_version):
    parameters = []
    for parameter in operation.get("parameters", []) or []:
        parameters.append(
            {
                "name": parameter.get("name"),
                "in": parameter.get("in"),
                "required": bool(parameter.get("required")),
                "schema": compact_schema(parameter.get("schema", {})),
            }
        )
    request_body = operation.get("requestBody", {}) or {}
    content = request_body.get("content", {}) if isinstance(request_body, dict) else {}
    return {
        "method": method.upper(),
        "path": path,
        "operation_id": operation.get("operationId"),
        "summary": operation.get("summary"),
        "description": operation.get("description"),
        "tags": operation.get("tags", []),
        "parameters": parameters,
        "request_body_content_types": sorted(content),
        "responses": sorted(str(code) for code in (operation.get("responses") or {}).keys()),
        "spec_file": spec_path.name,
        "spec_version": spec_version,
    }


def load_routes(spec_path):
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
    version = (spec.get("info") or {}).get("version")
    routes = []
    for path, path_item in sorted((spec.get("paths") or {}).items()):
        for method in HTTP_METHODS:
            operation = path_item.get(method)
            if isinstance(operation, dict):
                routes.append(route_entry(path, method, operation, spec_path, version))
    return spec, routes


def version_key(version):
    """Ordena 'v26.0' > 'v25.0' > 'v23.0' > ausente, para priorizar a versão mais nova."""
    match = re.match(r"v?(\d+)", str(version or ""))
    return int(match.group(1)) if match else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", type=Path, action="append", help="OpenAPI YAML; pode ser repetido")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parents[1]
    contracts_dir = skill_dir / "contracts"
    specs = args.spec or sorted(contracts_dir.glob("*_v2[0-9].0.yaml"))
    legacy = contracts_dir / "business-messaging-api_v23.0.yaml"
    if legacy.exists() and legacy not in specs:
        specs.append(legacy)
    if not specs:
        raise SystemExit("Nenhum OpenAPI encontrado em contracts/.")

    all_routes = []
    spec_summaries = []
    for spec_path in specs:
        spec, routes = load_routes(spec_path)
        spec_summaries.append(
            {
                "file": spec_path.name,
                "version": (spec.get("info") or {}).get("version"),
                "title": (spec.get("info") or {}).get("title"),
                "path_count": len(spec.get("paths") or {}),
                "operation_count": len(routes),
            }
        )
        all_routes.extend(routes)

    # A mesma rota aparece no spec legado e em referências v25. Priorize a versão mais nova (v26 > v25 > v23).
    deduped = {}
    for route in all_routes:
        key = (route["method"], route["path"])
        old = deduped.get(key)
        if old is None or version_key(route["spec_version"]) > version_key(old["spec_version"]):
            deduped[key] = route
    routes = sorted(deduped.values(), key=lambda item: (item["path"], item["method"]))

    generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    payload = {
        "schema": "docs-meta/routes-v2",
        "generated_at": generated_at,
        "default_api_version": "v26.0",
        "latest_graph_api_source": "https://developers.facebook.com/docs/graph-api/changelog",
        "specs": spec_summaries,
        "path_count": len({route["path"] for route in routes}),
        "operation_count": len(routes),
        "routes": routes,
    }
    (contracts_dir / "routes.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Catálogo de rotas REST",
        "",
        "> Índice gerado dos OpenAPI oficiais da Meta. A versão de execução padrão é `v26.0`, mas os contratos OpenAPI da Meta disponíveis neste acervo ainda são v25.0 (e um inventário amplo em v23); a Meta não publicou os `v26.0.openapi.yaml`. Cada linha informa sua fonte e versão real; confirme a referência viva antes de implementar.",
        "",
        f"- Caminhos únicos: **{payload['path_count']}**",
        f"- Operações únicas: **{payload['operation_count']}**",
        f"- Versão padrão: `{payload['default_api_version']}`",
        f"- Gerado em: `{generated_at}`",
        "",
        "## Especificações locais",
        "",
        "| Arquivo | Versão | Caminhos | Operações |",
        "| --- | --- | ---: | ---: |",
    ]
    for spec in spec_summaries:
        lines.append(f"| `{spec['file']}` | `{spec['version'] or 'não informado'}` | {spec['path_count']} | {spec['operation_count']} |")
    lines += ["", "## Operações deduplicadas", "", "| Método | Caminho | Operação | Versão | Fonte |", "| --- | --- | --- | --- | --- |"]
    for route in routes:
        operation_id = route["operation_id"] or "—"
        lines.append(f"| `{route['method']}` | `{route['path']}` | `{operation_id}` | `{route['spec_version'] or '—'}` | `{route['spec_file']}` |")
    (skill_dir / "references" / "rotas.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    map_path = skill_dir / "references" / "catalogo-mapa-atual.json"
    map_count = None
    if map_path.exists():
        raw = json.loads(map_path.read_text(encoding="utf-8"))
        links = raw.get("links") or (raw.get("data") or {}).get("links") or []
        map_count = len(links)
    snapshot_count = len(list((skill_dir / "references" / "snapshots").glob("*.md")))
    coverage = {
        "schema": "docs-meta/coverage-v2",
        "generated_at": generated_at,
        "documentation_base": "https://developers.facebook.com/documentation/business-messaging/whatsapp/",
        "latest_graph_api_version": "v26.0",
        "latest_graph_api_source": "https://developers.facebook.com/docs/graph-api/changelog",
        "documentation_map_urls": map_count,
        "local_snapshots": snapshot_count,
        "openapi_specs": spec_summaries,
        "limitations": [
            "A Meta publica referências com versões diferentes por produto; v26.0 é a versão Graph mais recente (lançada em 29/07/2026), mas as referências WhatsApp só oferecem contratos v23/v24/v25; nem toda página fornece contrato v25.",
            "O inventário amplo business-messaging-api_v23.0.yaml não deve ser interpretado como contrato v25; routes.json preserva a versão real de cada operação.",
            "O mapa contém links de documentação, não garante que cada página esteja coberta por um snapshot local.",
            "Termos, preços, políticas, disponibilidade e limites devem ser revalidados ao vivo.",
        ],
    }
    (contracts_dir / "coverage.json").write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
