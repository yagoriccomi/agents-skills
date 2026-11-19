# Modelos de entrega, adaptação e histórico

## Entrega do Nível 1

```
📡 Varredura: [tema]

Pesquisei [N] ângulos. Resumo:
1. [Ângulo 1]: [achado principal]
2. [Ângulo 2]: [achado principal]
...

Padrões: [padrões emergentes]
Gaps: [o que ainda não sei]

Quer que eu aprofunde em alguma direção?
```

## Entrega do Nível 2

```
🔍 Análise: [tema]

Comparativo:
| Critério | Opção A | Opção B | Opção C |
|----------|---------|---------|---------|
...

Recomendação preliminar: [opção] porque [razão]

Sub-tópicos para deep dive paralelo:
① [sub-tópico A] — ex: "assistência técnica real no Brasil"
② [sub-tópico B] — ex: "consumo energético real vs declarado"
③ [sub-tópico C] — ex: "histórico de problemas Reclame Aqui"

Confirma esses 3 sub-tópicos para o deep dive, ou quer ajustar?
```

## Entrega do Nível 3

```
📋 Relatório: [tema]
Gerado em: [data] | Sub-tópicos cobertos: [N] | Fontes: [N]

## Resumo Executivo
[2-3 frases com a conclusão principal e confiança]

## [Sub-tópico A]
[Achados com dados concretos]
Fontes: [Tier A/B com URLs]

## [Sub-tópico B]
[Achados com dados concretos]
Fontes: [Tier A/B com URLs]

## [Sub-tópico C]
[Achados com dados concretos]
Fontes: [Tier A/B com URLs]

## Comparativo Final
| Critério | Opção A | Opção B |
|----------|---------|---------|
| [dado concreto] | ... | ... |

## Recomendação
[Opção recomendada + justificativa baseada nos dados + nível de confiança]

## Contradições Identificadas
[Pontos onde fontes divergem — mencionar os dois lados]

## Fontes por Tier
**Tier A/B:**
- [fonte com URL e data]
**Tier C/D (com ressalva):**
- [fonte com URL]
```

## Adaptação por contexto

| Tipo | Nível 1 (ângulos) | Nível 2 (foco) | Nível 3 (sub-tópicos paralelos) |
|------|-------------------|----------------|----------------------------------|
| **Compra** | Opções, preços, reviews, problemas | Comparativo + trade-offs | Produto A fundo / Produto B fundo / Problemas reais |
| **Tecnologia** | Frameworks, alternativas, benchmarks | Comparativo técnico | Docs oficiais / Issues produção / Comunidade |
| **Mercado** | Tamanho, players, tendências | Análise competitiva | Player A / Player B / Regulação |
| **Aprendizado** | Conceitos, fontes, abordagens | Síntese + gaps | Paper principal / Implementações / Casos reais |
| **Decisão** | Opções, critérios, riscos | Matriz de decisão | Risco A / Risco B / Validação |

## O que mudou vs. `/pesquisa` original

| Feature | pesquisa (v1) | pesquisa2 (v2) |
|---|---|---|
| Human-in-the-loop | Sim | Sim (mantido) |
| Zero setup | Sim | Sim (mantido) |
| Firecrawl no Nível 3 | Sim | Sim (mantido) |
| Nível 3 paralelo | Não | **Sim — múltiplos research em paralelo** |
| Reflection gate | Não | **Sim — avalia suficiência antes de fechar** |
| Output persistente | Não | **Sim — salva como arquivo .md** |
| Source credibility | Não | **Sim — classifica fontes por autoridade** |
