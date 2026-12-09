# 05: Conferidor ligado na montagem

**What to build:** ao fim da montagem, o conferidor roda com a opção de marcar. O resultado fica em log próprio e no campo `padrao_wgm` do relatório. Aba fora do padrão não trava a entrega.

**Blocked by:** 01

**Status:** done

- [x] Script de montagem sem erro de sintaxe
- [x] Campo `padrao_wgm` no relatório

## Comments

- 2026-12-09 (review): a grade da linha agrupada passou a apontar para o Total da aba do grupo (D6+n). Falta o conferidor aceitar essa aba (hoje sai laranja: sem dinâmica nem quadro mensal). Proposta: aba cujo valor soma links a outras abas de evidência no padrão conta como no padrão. Sem eval de Excel com linha agrupada ainda.
