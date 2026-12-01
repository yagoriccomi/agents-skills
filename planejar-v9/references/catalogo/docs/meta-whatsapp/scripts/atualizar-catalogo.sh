#!/usr/bin/env bash
set -euo pipefail

skill_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
doc_base="https://developers.facebook.com/documentation/business-messaging/whatsapp/"
spec_url="https://raw.githubusercontent.com/facebook/openapi/main/business-messaging-api_v23.0.yaml"
full_update=false
if [[ "${1:-}" == "--full" ]]; then
  full_update=true
fi
spec_urls_v25=(
  "https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/business/client-whatsapp-business-accounts-api/v25.0.openapi.yaml"
  "https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/business/owned-whatsapp-business-accounts/v25.0.openapi.yaml"
  "https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/webhooks/whatsapp-incoming-webhook-payload/v25.0.openapi.yaml"
  "https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/subscribed-apps-api/v25.0.openapi.yaml"
  "https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api/v25.0.openapi.yaml"
)
tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

command -v firecrawl >/dev/null 2>&1 || { echo "Firecrawl CLI é obrigatório para atualizar a documentação." >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "jq é obrigatório para validar o mapa." >&2; exit 1; }
command -v curl >/dev/null 2>&1 || { echo "curl é obrigatório para baixar o OpenAPI oficial." >&2; exit 1; }

firecrawl map "$doc_base" --limit 1000 --wait --json --pretty -o "$tmp_dir/map.json" >/dev/null
map_count=$(jq -r '(.links // .data.links // []) | length' "$tmp_dir/map.json")
if [[ "$map_count" -lt 100 ]]; then
  echo "Mapa oficial incompleto: $map_count URLs (mínimo esperado: 100). Acervo preservado." >&2
  exit 1
fi
# O mapa do Firecrawl varia de uma chamada para outra: em 24/11/2026 veio com 449 URLs
# contra 929 na coleta anterior, e o espelho --tudo teria apagado 312 páginas que existem.
anterior="$skill_dir/references/catalogo-mapa-atual.json"
if [[ -f "$anterior" && "${FORCAR_MAPA:-}" != "1" ]]; then
  prev_count=$(jq -r '(.links // .data.links // []) | length' "$anterior")
  if (( map_count * 10 < prev_count * 8 )); then
    echo "Mapa oficial encolheu: $map_count URLs contra $prev_count na coleta anterior (queda acima de 20%). Acervo preservado. Rode de novo; se a queda for real, use FORCAR_MAPA=1." >&2
    exit 1
  fi
fi

curl -L --fail --silent --show-error "$spec_url" -o "$tmp_dir/business-messaging-api_v23.0.yaml"
spec_bytes=$(wc -c < "$tmp_dir/business-messaging-api_v23.0.yaml")
if [[ "$spec_bytes" -lt 500000 ]]; then
  echo "OpenAPI oficial parece incompleto: $spec_bytes bytes. Acervo preservado." >&2
  exit 1
fi

# Para cada contrato, tenta v26.0 primeiro e cai para v25.0 se a resposta não for um
# OpenAPI válido (>= 5000 bytes e com a linha "openapi:" no início; o YAML da Meta abre com "---"). A Meta pode devolver
# HTTP 500 ou página HTML para v26.0 enquanto não publica o contrato.
fetch_spec() {
  local url="$1" out="$2" bytes
  curl -L --fail --silent --show-error "$url" -o "$out" 2>/dev/null || { rm -f "$out"; return 1; }
  bytes=$(wc -c < "$out")
  if [[ "$bytes" -ge 5000 ]] && head -c 300 "$out" | grep -q '^openapi:'; then
    return 0
  fi
  rm -f "$out"
  return 1
}

contract_count=0
v26_count=0
for spec in "${spec_urls_v25[@]}"; do
  name=$(printf '%s' "$spec" | sed -E 's#.*/reference/##; s#/v25\.0\.openapi\.yaml##; s#[^A-Za-z0-9]+#-#g; s#-+$##')
  spec26="${spec/v25.0.openapi.yaml/v26.0.openapi.yaml}"
  if fetch_spec "$spec26" "$tmp_dir/${name}_v26.0.yaml"; then
    contract_count=$((contract_count + 1))
    v26_count=$((v26_count + 1))
  elif fetch_spec "$spec" "$tmp_dir/${name}_v25.0.yaml"; then
    contract_count=$((contract_count + 1))
  fi
done
if [[ "$contract_count" -lt 4 ]]; then
  echo "Contratos v26/v25 insuficientes: $contract_count/5. Acervo preservado." >&2
  exit 1
fi

key_urls=(
  "${doc_base}about-the-platform"
  "${doc_base}get-started"
  "${doc_base}access-tokens"
  "${doc_base}permissions"
  "${doc_base}messages/send-messages"
  "${doc_base}templates/overview"
  "${doc_base}webhooks/overview"
  "${doc_base}reference/media/media-api"
  "${doc_base}analytics"
  "${doc_base}pricing"
  "${doc_base}messaging-limits"
  "${doc_base}throughput"
  "${doc_base}getting-opt-in"
  "${doc_base}policy-enforcement"
  "${doc_base}support/error-codes"
  "${doc_base}flows"
  "${doc_base}embedded-signup/overview"
  "${doc_base}in-app-signup"
  "${doc_base}account-model-evolution/messaging/"
  "${doc_base}business-scoped-user-ids"
  "${doc_base}direct-send"
  "${doc_base}direct-send/api-reference"
  "${doc_base}direct-send/send-utility-and-authentication-messages"
  "${doc_base}direct-send/supported-features-and-limits"
  "${doc_base}pricing/change-billing-currency"
  "${doc_base}solution-providers/overview"
  "${doc_base}changelog"
)

mkdir -p "$tmp_dir/work"
if [[ "$full_update" == true ]]; then
  urls=()
  while IFS= read -r url; do
    [[ -n "$url" ]] && urls+=("$url")
  done < <(jq -r '(.links // .data.links // [])[] | .url // .' "$tmp_dir/map.json" | sed 's/[?]locale=[^&]*//' | sort -u)
else
  urls=("${key_urls[@]}")
fi
mkdir -p "$tmp_dir/work/.firecrawl"
# O Firecrawl é usado para descobrir o mapa. Para o snapshot, o HTTPS oficial
# é mais determinístico que uma fila de raspagem e evita atualização parcial.
for url in "${urls[@]}"; do
  slug=$(printf '%s' "$url" | sed -E 's#https://##; s#[^A-Za-z0-9._-]+#-#g; s#-+$##')
  output="$tmp_dir/work/.firecrawl/$slug.md"
  if ! curl -L --fail --silent --show-error "$url" -o "$output"; then
    rm -f "$output"
    echo "Snapshot indisponível nesta atualização, preservando acervo anterior: $url" >&2
  fi
done
snapshot_count=$(find "$tmp_dir/work/.firecrawl" -type f -name '*.md' 2>/dev/null | wc -l | tr -d ' ')
if [[ "$snapshot_count" -lt 12 ]]; then
  echo "Snapshots primários insuficientes: $snapshot_count. Acervo preservado." >&2
  exit 1
fi

cp "$tmp_dir/map.json" "$skill_dir/references/catalogo-mapa-atual.json"
cp "$tmp_dir/business-messaging-api_v23.0.yaml" "$skill_dir/contracts/business-messaging-api_v23.0.yaml"
# Se um contrato v26.0 chegou, remove o v25.0 antigo do mesmo recurso.
for f in "$tmp_dir"/*_v26.0.yaml; do
  [[ -e "$f" ]] || continue
  rm -f "$skill_dir/contracts/$(basename "${f%_v26.0.yaml}")_v25.0.yaml"
done
find "$tmp_dir" -maxdepth 1 -type f \( -name '*_v26.0.yaml' -o -name '*_v25.0.yaml' \) -exec cp {} "$skill_dir/contracts/" \;
find "$skill_dir/contracts" -type f -name '*.yaml' -print0 | xargs -0 perl -pi -e 's/(Bearer[[:space:]]+)EA[A-Za-z0-9]+(?:\.\.\.)?/$1<ACCESS_TOKEN>/g; s/\bEAAA[A-Za-z0-9]+/<ACCESS_TOKEN>/g; s/\bEAAJB[A-Za-z0-9]+/<ACCESS_TOKEN>/g'
find "$tmp_dir/work/.firecrawl" -type f -name '*.md' -exec cp {} "$skill_dir/references/snapshots/" \;
find "$skill_dir/references/snapshots" -type f -name '*.md' -print0 | xargs -0 perl -pi -e 's/EAA[A-Za-z0-9]+(?:\.\.\.)?/<ACCESS_TOKEN>/g'
python3 "$skill_dir/scripts/gerar-contratos.py"
mode="primário"
[[ "$full_update" == true ]] && mode="completa"
echo "Atualização $mode concluída: $map_count URLs, $snapshot_count snapshots, $contract_count contratos ($v26_count em v26.0, o resto em fallback v25.0) e OpenAPI legado de $spec_bytes bytes."
