---
name: cloudflare-forum
description: Busca e lê o fórum da comunidade Cloudflare (community.cloudflare.com) via REST API do Discourse + Firecrawl proxy stealth — contorna o Managed Challenge da Cloudflare que bloqueia acesso direto (curl/fetch) e o MCP @discourse/mcp com HTTP 403. Use quando precisar consultar discussões, mensagens de erro (5xx, 1020, etc.), changelogs, soluções ou opiniões da comunidade sobre produtos Cloudflare — Workers, Durable Objects, Agents SDK, D1, R2, KV, Pages, Workflows, Access/Zero Trust, WAF. NÃO use para a documentação oficial (developers.cloudflare.com — para isso, scrape direto, sem stealth).
---

# Buscar no fórum da comunidade Cloudflare

`community.cloudflare.com` é um fórum Discourse atrás do **Managed Challenge da própria Cloudflare**
(resposta tem `cf-mitigated: challenge`). Por isso `curl`/`fetch` direto e o MCP `@discourse/mcp` (stdio)
recebem **HTTP 403**. O `/.well-known/mcp.json` confirma que só há transporte stdio — não existe endpoint
MCP remoto. O caminho que **funciona** é a REST API do Discourse acessada via **Firecrawl com proxy stealth**
(resolve o challenge).

## Como usar

Chame `mcp__firecrawl__firecrawl_scrape` com `proxy: "stealth"` e `formats: ["markdown"]` numa URL `.json`
do Discourse (acrescentar `.json` a qualquer página; sem autenticação para dados públicos):

- **Busca:** `https://community.cloudflare.com/search.json?q=<query url-encoded>`
  - Filtros no `q`: `after:YYYY-MM-DD`, `before:YYYY-MM-DD`, `#tag`, `category:slug`, `@username`,
    `status:solved`, `tag:communitytip`, `order:latest`. Ex.: `q=error%20522%20%23communitytip`
- **Ler um tópico (todos os posts):** `https://community.cloudflare.com/t/{topic_id}.json`
- **Ler um post específico:** `https://community.cloudflare.com/posts/{post_id}.json`
- **Tópicos recentes:** `https://community.cloudflare.com/latest.json`
- **Tópicos de uma categoria:** `https://community.cloudflare.com/c/{slug}/{id}.json`
- **Perfil de usuário:** `https://community.cloudflare.com/u/{username}.json`
- **Posts de um usuário:** `https://community.cloudflare.com/user_actions.json?username={u}&filter=5`

Sempre `proxy: "stealth"` (sem isso → 403). O retorno é JSON do Discourse — extrair:
- de `search.json`: `topics[]` (`id`, `title`, `slug`, `excerpt`, `has_accepted_answer`) e `posts[]`
  (`blurb`, `topic_id`, `post_number`).
- de `t/{id}.json`: `post_stream.posts[].cooked` (HTML do post) e `details` (autor, resolvido).

## Categorias úteis (slug/id)

- `developers/39` — Workers, Pages, R2, D1, Durable Objects, AI, Workflows
- `application-performance/88` — DNS, network, caching, email routing, load balancing
- `application-security/123` — WAF, firewall, DDoS, Bot Management, Turnstile, SSL/TLS
- `zero-trust/86` — Access, Tunnel, WARP, Gateway
- `general/24` · `feedback/25` · `tutorial/54`

## Notas

- Staff da Cloudflare posta como `CF_Team` ou tem badge "Cloudflare Team". Tópicos resolvidos têm
  `has_accepted_answer: true`. **CommunityTips** são guias curados por staff — buscar com `tag:communitytip`.
- Changelogs de produto aparecem como tópicos do usuário `system` (categoria 186).
- "Markdown for Agents" está em rollout (ticket WEBX-4928): quando live, dá para pedir markdown limpo de
  qualquer página enviando `Accept: text/markdown` — aí o stealth via `.json` deixa de ser necessário.
- Respeitar rate limits (header `Retry-After`).
