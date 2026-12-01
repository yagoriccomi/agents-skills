#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Uso: $0 <URL oficial>" >&2
  exit 2
fi
if ! command -v firecrawl >/dev/null 2>&1; then
  echo "Firecrawl CLI não encontrado; instale/autentique o Firecrawl para consultar a documentação viva." >&2
  exit 1
fi

url="$1"
case "$url" in
  https://developers.facebook.com/documentation/business-messaging/whatsapp/*|https://developers.facebook.com/docs/whatsapp/*) ;;
  *) echo "Recusei URL fora dos domínios oficiais de documentação da Meta: $url" >&2; exit 1 ;;
esac

cache_dir="${META_WHATSAPP_CACHE_DIR:-$PWD/.meta-whatsapp-cache}"
mkdir -p "$cache_dir"
slug=$(printf '%s' "$url" | sed -E 's#https://##; s#[^A-Za-z0-9._-]+#-#g; s#-+$##')
firecrawl scrape "$url" --format markdown --only-main-content --max-age 0 -o "$cache_dir/$slug.md"
# A documentação pode conter tokens de exemplo; mantenha o cache sanitizado.
perl -pi -e 's/EAA[A-Za-z0-9]+(?:\.\.\.)?/<ACCESS_TOKEN>/g' "$cache_dir/$slug.md"
echo "Documento salvo em $cache_dir/$slug.md"
