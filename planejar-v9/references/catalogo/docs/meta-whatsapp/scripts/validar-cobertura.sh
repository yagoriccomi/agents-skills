#!/usr/bin/env bash
set -euo pipefail

skill_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
validator="${SKILL_VALIDATOR:-$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py}"

# O validador de formato é opcional: só roda se estiver instalado.
if [ -f "$validator" ]; then python3 "$validator" "$skill_dir"; fi
test -s "$skill_dir/contracts/business-messaging-api_v23.0.yaml"
test -s "$skill_dir/contracts/routes.json"
test -s "$skill_dir/contracts/coverage.json"
test -s "$skill_dir/references/catalogo-mapa-atual.json"
test -n "$(find "$skill_dir/contracts" -maxdepth 1 -type f -name '*_v2[0-9].0.yaml' -print -quit)"

route_count=$(jq -r '.operation_count' "$skill_dir/contracts/routes.json")
path_count=$(jq -r '.path_count' "$skill_dir/contracts/routes.json")
map_count=$(jq -r '(.links // .data.links // []) | length' "$skill_dir/references/catalogo-mapa-atual.json")
snapshot_count=$(find "$skill_dir/references/snapshots" -type f -name '*.md' | wc -l | tr -d ' ')
default_version=$(jq -r '.default_api_version' "$skill_dir/contracts/routes.json")

if [[ "$route_count" -lt 70 || "$path_count" -lt 70 ]]; then
  echo "Cobertura OpenAPI abaixo do esperado: $path_count caminhos / $route_count operações." >&2
  exit 1
fi
if [[ "$default_version" != "v26.0" ]]; then
  echo "Versão padrão inesperada: $default_version (esperado: v26.0)." >&2
  exit 1
fi
if [[ "$map_count" -lt 100 ]]; then
  echo "Mapa de documentação abaixo do esperado: $map_count URLs." >&2
  exit 1
fi
if [[ "$snapshot_count" -lt 20 ]]; then
  echo "Poucos snapshots locais: $snapshot_count." >&2
  exit 1
fi
required_snapshots=(
  'developers.facebook.com-documentation-business-messaging-whatsapp-changelog.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-in-app-signup.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-account-model-evolution-messaging.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-business-scoped-user-ids.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-direct-send.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-direct-send-send-utility-and-authentication-messages.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-direct-send-supported-features-and-limits.md'
  'developers.facebook.com-documentation-business-messaging-whatsapp-pricing-change-billing-currency.md'
)
for snapshot in "${required_snapshots[@]}"; do
  if [[ ! -s "$skill_dir/references/snapshots/$snapshot" ]]; then
    echo "Snapshot crítico do changelog ausente: $snapshot." >&2
    exit 1
  fi
done
if rg -n '\[TODO:|Replace this entire' "$skill_dir/SKILL.md" "$skill_dir/references" >/dev/null 2>&1; then
  echo "Ainda há placeholders de template no acervo da skill." >&2
  exit 1
fi
echo "OK: $path_count caminhos, $route_count operações, $map_count URLs mapeadas e $snapshot_count snapshots." 
