# Ferramentas e fallbacks

## Ferramentas

| Ferramenta | Quando usar | Sources |
|-----------|-------------|---------|
| `perplexity_search` | Nível 1, queries rápidas | web, scholar, social |
| `perplexity_ask` | Reflection Gate: gaps factuais pontuais com resposta única | web, scholar, social |
| `perplexity_reason` | Nível 2, análise/comparação/trade-offs | web, scholar, social |
| `perplexity_research` | Nível 3, por sub-tópico (paralelo) | web, scholar, social |
| `firecrawl_scrape` | Nível 3, URLs específicas de alta relevância (1ª opção) | qualquer URL |
| `WebFetch` / `curl` + Jina | Nível 3, fallback quando Firecrawl falha — usar `https://r.jina.ai/` + URL | qualquer URL |
| `firecrawl_map` | Descobrir URLs de um site | qualquer URL |
| `search_web` / `WebSearch` | Fallback nativo caso o MCP do Perplexity não esteja configurado no ambiente | web |
| `write_file` / `Write` | Salvar relatório final como .md | — |

**Quando NÃO usar `ask`:** comparativos, trade-offs, análises qualitativas, qualquer pergunta cuja resposta comece com "depende". Nesses casos sempre `reason`.

## Fallback: tokens expirados

Se `perplexity_search` falhar com erro de autenticação:

```
⚠️ Tokens do Perplexity expiraram. Para renovar:

1. Abrir perplexity.ai no browser (logado)
2. DevTools (F12) → Application → Cookies → https://www.perplexity.ai
3. Copiar:
   - __Secure-next-auth.session-token
   - next-auth.csrf-token
4. Atualizar em:
   - Antigravity: ~/.gemini/config/mcp_config.json
   - Claude Code: ~/.claude/plugins/marketplaces/danycouto-plugins/.mcp.json (ou ~/.claude.json)
5. Reiniciar sessão / recarregar MCP
```

Firecrawl continua funcionando sem os tokens do Perplexity.
