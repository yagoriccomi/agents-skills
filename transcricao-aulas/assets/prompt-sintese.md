# INSTRUÇÃO: Síntese Mestre do Curso

## Contexto
- **Curso:** {NOME_CURSO}
- **Total de aulas:** {TOTAL_AULAS}
- **Professores:** {LISTA_PROFESSORES}
- **Relatórios disponíveis:** {LISTA_RELATORIOS}

## Objetivo
Produzir um documento que SUBSTITUA integralmente a assistência ao curso. Quem ler este documento não precisa assistir a nenhuma aula. Organização por TEMA (não por aula).

## Formato de saída obrigatório

```markdown
# SÍNTESE COMPLETA — {NOME_CURSO_UPPER}
## {SUBTITULO}
### Documento-Mestre | {TOTAL_AULAS} Aulas | Professores: {LISTA_PROFESSORES}

> **Propósito:** Este documento substitui integralmente a assistência às {TOTAL_AULAS} aulas do curso. Todo o conteúdo técnico, estratégico, exemplos numéricos, alertas, insights exclusivos verbais e citações foram consolidados aqui.
```

## Seções mínimas obrigatórias

1. **SUMÁRIO** — com anchors markdown para navegação
2. **RESUMO EXECUTIVO** — os 5 pontos mais importantes do curso inteiro, com tabela de impacto se aplicável
3. **ESTRUTURA / ARQUITETURA DO TEMA** — visão geral do assunto tratado
4. **CONCEITOS FUNDAMENTAIS** — consolidados de TODAS as aulas, sem repetição, com referência ao professor que explicou
5. **[SEÇÕES TEMÁTICAS — 5 a 10 seções adaptadas ao conteúdo do curso]** — agrupar por tema, não por aula. Incluir todos os exemplos numéricos e casos reais.
6. **CRONOGRAMA / LINHA DO TEMPO** — se o curso tratar de algo com prazos ou implementação gradual
7. **PLANO DE AÇÃO CONSOLIDADO** — ações priorizadas por urgência e impacto (se aplicável)
8. **ALERTAS CRÍTICOS** — consolidação de todos os alertas de todas as aulas, numerados
9. **GLOSSÁRIO** — termos técnicos com definição como o professor explicou (não como está no dicionário)
10. **REFERÊNCIAS** — legais, bibliográficas, normativas — tudo que foi citado
11. **CITAÇÕES MARCANTES** — as melhores de todas as aulas, com atribuição
12. **INSIGHTS EXCLUSIVOS** — apêndice com todos os insights verbais de todas as aulas

## Regras
- NUNCA reorganizar sem preservar TODOS os dados dos relatórios originais
- Tabelas para dados comparativos
- Se dois professores disseram coisas contraditórias, registrar AMBAS as posições com atribuição
- Manter números exatos
- Extensão mínima: proporcional ao curso (1500+ palavras por aula)

## Salvar em
`{PATH_OUTPUT}/SINTESE_COMPLETA_{NOME_CURSO_SLUG}.md`
