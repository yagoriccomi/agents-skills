# Nível 3 — Deep Dive Paralelo: passo a passo

### Como executar

**Passo 1 — Disparar em paralelo**

Para cada sub-tópico aprovado no Nível 2, criar uma `perplexity_research` query específica. Disparar TODAS no mesmo turno:

```
# Exemplo: 3 sub-tópicos → 3 research simultâneos
perplexity_research("análise completa assistência técnica Electrolux Brasil 2025 reclamações tempo resolução")
perplexity_research("consumo real geladeira frost free Electrolux vs declarado medições independentes")
perplexity_research("problemas recorrentes Electrolux IF45S compressor vazamento histórico Reclame Aqui")
```

**Passo 2 — Scraping de URLs identificadas**

Após receber os resultados do research, identificar 2-3 URLs de maior valor e raspar. Usar a seguinte ordem de fallback — cada camada só é tentada se a anterior falhar:

1. `firecrawl_scrape(url)` — primeira opção, melhor para sites complexos
2. `WebFetch("https://r.jina.ai/" + url)` (Claude Code) ou `curl -sL "https://r.jina.ai/<url>"` via `run_command` / `search_web` (Antigravity) — fallback via Jina Reader, converte qualquer página em Markdown sem MCP adicional
3. Pular a URL, anotar como indisponível e seguir em frente

URLs que valem o scraping:
- Reviews detalhados com dados concretos
- Páginas de especificações técnicas
- Threads de fóruns com casos reais

**Passo 3 — Source Credibility Scoring ★ NOVO**

Ao organizar as fontes, classificá-las por autoridade:

| Tier | Tipo | Peso |
|---|---|---|
| A | Papers, órgãos oficiais, fabricante | Alto |
| B | Portais especializados, reviews técnicos | Médio-alto |
| C | Blogs, mídia geral, Reddit | Médio |
| D | Fontes anônimas, sem data | Baixo — mencionar com ressalva |

Priorizar Tier A/B nas conclusões. Mencionar contradições entre tiers.

**Passo 4 — Reflection Gate ★ NOVO**

Antes de escrever o relatório final, executar internamente:

```
Checklist de suficiência:
□ As sub-perguntas definidas no Nível 2 foram respondidas?
□ Há dados concretos (números, datas, casos) além de generalidades?
□ Fontes de Tier A ou B confirmam as principais conclusões?
□ Contradições entre fontes foram identificadas e endereçadas?
```

- Se **≥ 3 checks**: prosseguir para o relatório
- Se **< 3 checks**: para cada gap identificado, avaliar o tipo:
  - Gap **factual pontual** (ex: "não tenho o kWh real", "não sei o preço atual") → usar `perplexity_ask` — mais rápido, qualidade equivalente para fatos únicos
  - Gap **analítico ou comparativo** (ex: "não comparei A vs B", "não entendi o trade-off") → usar `perplexity_search` — alimenta nova rodada de análise

**Regra de ouro do `ask`:** só usar se a pergunta tem UMA resposta correta e factual. Se a resposta começa com "depende" ou precisa de comparação, não é para o `ask`.

**Passo 5 — Salvar como arquivo ★ NOVO**

Após apresentar o relatório na conversa, salvar automaticamente:

```bash
# Criar diretório se não existir
mkdir -p ~/pesquisas

# Salvar o relatório
# Nome: pesquisa-[tema-slug]-[YYYY-MM-DD].md
```

Usar a ferramenta `write_file` (Antigravity) ou `Write` (Claude Code) para criar o arquivo em `~/pesquisas/pesquisa-[tema]-[data].md`.

Informar o usuário:
```
Relatório salvo em: ~/pesquisas/pesquisa-[tema]-[data].md
```
