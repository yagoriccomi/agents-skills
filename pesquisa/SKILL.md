---
name: pesquisa
description: "Versão evoluída do /pesquisa com 4 melhorias: (1) Nível 3 paralelo por sub-tópico, (2) reflection gate antes de fechar o relatório, (3) output salvo como arquivo .md, (4) source credibility scoring. Mantém human-in-the-loop e zero setup. Use quando quiser pesquisa profunda com relatório final persistente."
---

# Pesquisa em Funil v2

Evolução do `/pesquisa` original com 4 melhorias baseadas em comparação com os melhores sistemas open source (langchain-ai, togethercomputer, smolagents).

## O Funil v2

```
Nível 1: Varredura (perplexity_search paralelo) — mapeia o terreno
    │ Apresentar → usuário aprova direção
    ▼
Nível 2: Análise (perplexity_reason) — compara, identifica sub-tópicos para Nível 3
    │ Apresentar + listar sub-tópicos identificados → usuário escolhe/confirma
    ▼
Nível 3: Deep Dive PARALELO (N × perplexity_research + firecrawl)
    │ Reflection Gate: "isso foi suficiente?"
    │ Se não → rodada adicional focada nos gaps
    ▼
Relatório final → salvo como ~/pesquisas/[tema]-[data].md
```

**Regra inviolável:** human-in-the-loop entre cada nível. Não pular de 1 pra 3 sem aprovação.

## Nível 1 — Varredura

Idêntico ao `/pesquisa` original.

**Ferramenta:** `perplexity_search`
**Velocidade:** ~5 segundos por query
**Objetivo:** Mapear o terreno com 3-5 ângulos paralelos.

### Como executar

1. Decompor o tema em 3-5 ângulos complementares
2. Rodar TODAS em paralelo no mesmo turno
3. Usar `sources` estrategicamente: `web`, `scholar`, `social`

Apresente no formato "Entrega do Nível 1": leia `references/modelos-e-exemplos.md` quando for apresentar o resultado da varredura.

**Não prosseguir sem resposta do usuário.**

## Nível 2 — Análise

Idêntico ao `/pesquisa` original, com uma adição: **identificar explicitamente os sub-tópicos candidatos para o Nível 3 paralelo.**

**Ferramenta:** `perplexity_reason`
**Velocidade:** ~15 segundos

### Como executar

1. Construir query analítica com achados do Nível 1 + contexto do usuário
2. Pedir comparação direta e tabela de trade-offs
3. **Novo:** Ao final, identificar 2-4 sub-tópicos independentes que merecem deep dive separado

Apresente no formato "Entrega do Nível 2": leia `references/modelos-e-exemplos.md` quando for apresentar a análise.

**Não prosseguir sem resposta do usuário.**

## Nível 3 — Deep Dive Paralelo ★ NOVO

**Ferramentas:** N × `perplexity_research` em paralelo + `firecrawl_scrape`
**Velocidade:** ~60-90s (paralelo, não sequencial)
**Objetivo:** Investigação completa e simultânea de todos os sub-tópicos aprovados.

Passos, nesta ordem:

1. Disparar em paralelo
2. Scraping de URLs identificadas
3. Source Credibility Scoring
4. Reflection Gate
5. Salvar como arquivo

Leia `references/nivel-3-deep-dive.md` quando o usuário confirmar os sub-tópicos, antes de disparar o Nível 3: ele traz o detalhe de cada passo (queries, ordem de fallback do scraping, tiers de fonte, checklist do gate e como salvar).

Apresente no formato "Entrega do Nível 3": leia `references/modelos-e-exemplos.md` quando for escrever o relatório final.

## Atalhos

- **Pergunta simples** ("quanto custa X?"): Nível 1 basta.
- **Comparação rápida** ("A vs B"): Níveis 1+2 sem arquivo.
- **Investigação séria**: Os 3 níveis + arquivo salvo.

Se o usuário já está satisfeito no Nível 1 ou 2, não forçar o funil. Perguntar.

## Referências

- Leia `references/modelos-e-exemplos.md` quando for apresentar a entrega de qualquer nível, quando precisar escolher ângulos e sub-tópicos conforme o tipo de pesquisa (compra, tecnologia, mercado, aprendizado, decisão) ou quando o usuário perguntar o que mudou em relação ao `/pesquisa` original.
- Leia `references/nivel-3-deep-dive.md` quando o Nível 3 for aprovado.
- Leia `references/ferramentas-e-fallbacks.md` quando tiver dúvida sobre qual ferramenta usar em cada nível, quando uma ferramenta não existir ou falhar no ambiente, ou quando `perplexity_search` falhar com erro de autenticação.
