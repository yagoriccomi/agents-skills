# Skill: Analista Sênior de ICMS

Skill do Claude Code que operacionaliza a Persona Especialista em ICMS para análise de relatórios do Sistema MA de clientes reais.

## Ativação

Use qualquer um dos triggers:
- `analisar ICMS de [cliente]`
- `levantamento ICMS`
- `auditoria ICMS`
- `oportunidade de crédito ICMS`
- `analisar cliente ICMS`
- `análise EFD-ICMS/IPI`

## O que faz

1. Carrega a base de conhecimento (persona, manual, mapa de relatórios MA)
2. Identifica os relatórios disponíveis na pasta do cliente
3. Executa a metodologia da persona (7 playbooks, 15 heurísticas)
4. Cruza relatórios MA para identificar oportunidades
5. Gera relatório com achados fundamentados (origem factual, risco, fundamento legal, valor estimado)
6. Quando tem dúvida, gera pergunta formatada para pesquisa via Perplexity

## Base de conhecimento

| Arquivo | Função |
|---------|--------|
| PERSONA_ESPECIALISTA_ICMS.md | Metodologia, playbooks, heurísticas, posicionamentos |
| Relatório MA para skill de analista de ICMS.txt | Mapa dos 23 relatórios do Sistema MA |
| ICMS_MANUAL_COMPLETO.md | Regras nacionais/estaduais, fórmulas, jurisprudência |
| Guia Prático EFD - Versão 3.2.2.pdf | Layout oficial dos registros SPED |
| Regra combustíveis.xlsb | Regra específica para setor de combustíveis |

## Templates

- `templates/contexto_empresa.md` — Ficha de contexto do cliente
- `templates/pergunta_perplexity.md` — Formato de perguntas para pesquisa externa
- `templates/relatorio_analise.md` — Estrutura do relatório final de análise
