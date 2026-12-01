# Versões da Graph API

Consulta oficial atualizada em 21 de outubro de 2026 (anterior: 13 de julho de 2026).

- A versão Graph mais recente é **`v26.0`**, lançada em **29 de julho de 2026**. A data de expiração está como **TBD** (a Meta ainda não informou). Fonte: [Graph API Changelog](https://developers.facebook.com/docs/graph-api/changelog).
- `v25.0` (lançada em 18 de fevereiro de 2026) expira em **29 de julho de 2028**.
- `v24.0` e `v23.0` seguem disponíveis, mas não são a versão padrão desta skill.
- O changelog do Graph v26 não traz mudança de Cloud API do WhatsApp (só Ads in WhatsApp Status e a depreciação de Commerce Order Management). Para código WhatsApp, v25 e v26 têm o mesmo contrato de mensagens, WABA, webhooks e assinaturas conhecido.
- Medido em 21/10/2026: as páginas de referência WhatsApp só oferecem seletor v23/v24/v25; `.../v26.0.openapi.yaml` retorna HTTP 500 e `.../v26.0.md` é página não encontrada. Os exemplos `curl` dos guias já usam `graph.facebook.com/v26.0`.

## Regra de seleção

1. Use `v26.0` no caminho Graph por padrão. Os contratos locais em `contracts/` ainda são v25.0 (mais um inventário amplo v23.0): trate-os como a melhor referência de campos enquanto a Meta não publicar os v26, e registre isso quando citar um campo.
2. Se o recurso só publicar `v23.0`/`v25.0`/outra versão na página de referência, use a versão indicada pela página e registre a exceção; não troque automaticamente.
3. Antes de atualizar a versão, leia o Graph API Changelog, o WhatsApp Business Platform Changelog e a referência específica do endpoint.
4. Nunca responda “última versão” apenas com base em um SDK, wrapper, tutorial antigo ou no nome do arquivo do repositório OpenAPI.
5. `scripts/atualizar-catalogo.sh` tenta `v26.0.openapi.yaml` primeiro para cada contrato e cai para `v25.0` quando a resposta não é um OpenAPI válido; quando a Meta publicar os v26, a próxima atualização os adota sozinha e remove o v25 correspondente.

## Marcos de conta que dependem de versão Graph

O novo modelo de contas (WAAC + Messaging account) prevê uma “nova versão Graph” em H1 2027 (Phase 2) e a transição obrigatória em H1 2028 (Phase 3). Detalhes em `references/arquitetura-e-autenticacao.md` e `references/recursos-avancados.md`. Não assuma que v26.0 é essa versão: a Meta não a nomeou.
