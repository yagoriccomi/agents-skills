#!/usr/bin/env bash
# Guarda o texto integral de todas as páginas do mapa oficial em references/paginas/,
# uma por arquivo, com a URL de origem na primeira linha. Página já guardada é pulada;
# use --tudo para baixar de novo. Rode depois de scripts/atualizar-catalogo.sh.
set -euo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
P="$S/references/paginas"
command -v firecrawl >/dev/null 2>&1 || { echo "Firecrawl CLI é obrigatório para espelhar as páginas." >&2; exit 1; }
command -v jq >/dev/null 2>&1 || { echo "jq é obrigatório." >&2; exit 1; }
mkdir -p "$P"
[[ "${1:-}" == "--tudo" ]] && rm -f "$P"/developers.facebook.com-*.md
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
# Sem âncoras, sem contratos, sem versões em outro idioma e sem o final .md repetido.
jq -r '(.data.links // .links // []) | map(.url // .)[]' "$S/references/catalogo-mapa-atual.json" \
  | sed 's/#.*//; s#/$##' | grep -v 'openapi\|\.yaml$\|locale=' | sort -u > "$tmp/todas.txt"
grep -v '\.md$' "$tmp/todas.txt" > "$tmp/urls.txt" || true
grep '\.md$' "$tmp/todas.txt" | while read -r u; do grep -qx "${u%.md}" "$tmp/urls.txt" || echo "$u"; done >> "$tmp/urls.txt"
: > "$tmp/falhas.txt"
uma() {
  local url="$1" slug out
  slug=$(printf '%s' "$url" | sed -E 's#https://##; s#[^A-Za-z0-9._-]+#-#g; s#-+$##')
  out="$P/$slug.md"
  [ -s "$out" ] && return 0
  for _ in 1 2 3; do
    if firecrawl scrape "$url" --format markdown --only-main-content --wait-for 4000 -o "$out.tmp" >/dev/null 2>&1 \
       && [ "$(wc -c < "$out.tmp")" -gt 600 ]; then
      { printf '<!-- source: %s -->\n' "$url"; perl -pe 's/EAA[A-Za-z0-9]{20,}(?:\.\.\.)?/<ACCESS_TOKEN>/g' "$out.tmp"; } > "$out"
      rm -f "$out.tmp"; return 0
    fi
  done
  rm -f "$out.tmp"; echo "$url" >> "$tmp/falhas.txt"
}
# Dois pedidos por vez: com cinco, metade das páginas falha.
while read -r u; do uma "$u" & while [ "$(jobs -r | wc -l)" -ge 2 ]; do sleep 0.3; done; done < "$tmp/urls.txt"; wait
{ echo "# Endereços do mapa oficial que não devolvem conteúdo (coleta de $(date +%F))"; sort -u "$tmp/falhas.txt"; } > "$P/sem-conteudo.txt"
for f in "$P"/developers.facebook.com-*.md; do
  printf '%s\t%s\t%s\n' "$(basename "$f")" "$(grep -m1 '^# ' "$f" | sed 's/^# //')" "$(head -1 "$f" | sed 's/<!-- source: //; s/ -->//')"
done > "$P/indice.txt"
echo "$(date +%F) | $(ls "$P"/developers.facebook.com-*.md | wc -l | tr -d ' ') páginas | $(grep -vc '^#' "$P/sem-conteudo.txt") endereços sem conteúdo" | tee "$P/coletado-em.txt"
