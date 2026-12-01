#!/usr/bin/env bash
# Atualiza as documentações de integração do catálogo (references/catalogo/docs/).
# Elas não vêm de repositório git: a origem são as skills docs-uazapi e docs-meta
# instaladas na máquina de quem mantém a v9. Rode antes de fechar cada versão.
#
#   scripts/atualizar-docs.sh            mostra a data de cada cópia e da origem (não altera nada)
#   scripts/atualizar-docs.sh --aplicar  atualiza as origens na internet e copia para o catálogo
#   scripts/atualizar-docs.sh --copiar   só copia as origens como estão
#
# A da Meta exige o Firecrawl CLI e o jq; a da uazapi, só Python.
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$RAIZ/references/catalogo/docs"
ORIG="${SKILLS_DIR:-$HOME/.claude/skills}"
modo="${1:-}"

data() { [ -f "$1" ] && cut -d'|' -f1 "$1" | tr -d ' ' || echo "sem cópia"; }
mostra() {
  echo "uazapi  catálogo: $(cat "$DEST/uazapi/references/coletado-em.txt" 2>/dev/null || echo 'sem cópia')"
  echo "        origem:   $(cat "$ORIG/docs-uazapi/references/coletado-em.txt" 2>/dev/null || echo 'skill docs-uazapi não instalada')"
  echo "meta    catálogo: $(cat "$DEST/meta-whatsapp/references/paginas/coletado-em.txt" 2>/dev/null || echo 'sem cópia')"
  echo "        origem:   $(cat "$ORIG/docs-meta/references/paginas/coletado-em.txt" 2>/dev/null || echo 'skill docs-meta não instalada')"
}

if [[ "$modo" != "--aplicar" && "$modo" != "--copiar" ]]; then
  mostra
  echo "Nada foi alterado. Use --aplicar para atualizar as origens e copiar."
  exit 0
fi
for s in docs-uazapi docs-meta; do
  [ -f "$ORIG/$s/SKILL.md" ] || { echo "Falta a skill de origem: $ORIG/$s" >&2; exit 2; }
done

if [[ "$modo" == "--aplicar" ]]; then
  python3 "$ORIG/docs-uazapi/scripts/atualizar-docs.py"
  command -v firecrawl >/dev/null 2>&1 || { echo "Firecrawl CLI é obrigatório para atualizar a documentação da Meta." >&2; exit 2; }
  # O gerador de contratos da docs-meta precisa do módulo yaml.
  if python3 -c 'import yaml' 2>/dev/null; then bash "$ORIG/docs-meta/scripts/atualizar-catalogo.sh"
  else uv run -q --with pyyaml -- bash "$ORIG/docs-meta/scripts/atualizar-catalogo.sh"; fi
  bash "$ORIG/docs-meta/scripts/espelhar-paginas.sh" --tudo
fi

mkdir -p "$DEST"
copia() { rsync -a --delete --exclude __pycache__ --exclude .DS_Store --exclude '.meta-whatsapp-cache' --exclude .git "$1/" "$2/"; }
copia "$ORIG/docs-uazapi" "$DEST/uazapi"
copia "$ORIG/docs-meta" "$DEST/meta-whatsapp"
# No catálogo a skill é copiada para dentro de um projeto: o caminho não é o da instalação.
perl -pi -e 's#~/\.claude/skills/docs-uazapi/#<pasta desta skill>/#g' "$DEST/uazapi/SKILL.md"

# Caminho da máquina de quem mantém não entra no repositório.
if grep -rlI "/Users/" "$DEST" --include="*.sh" --include="*.py" --include="SKILL.md" >/dev/null 2>&1; then
  echo "Há caminho /Users/ num script ou SKILL.md de $DEST. Corrija na skill de origem." >&2; exit 1
fi
# Token de exemplo que pareça de verdade não entra no repositório.
if grep -rlE 'EAA[A-Za-z0-9]{20,}' "$DEST" >/dev/null 2>&1; then
  echo "Há texto com cara de token da Meta em $DEST. Limpe antes de fazer commit." >&2; exit 1
fi
mostra
du -sh "$DEST"
