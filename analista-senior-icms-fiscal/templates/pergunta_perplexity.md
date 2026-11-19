# Pergunta para Pesquisa — {{CATEGORIA}}

## Categoria
{{CATEGORIA}} — usar uma das seguintes:
- `[NEGÓCIO]` — Entender a atividade econômica, processo produtivo, cadeia de valor
- `[LEGISLAÇÃO]` — Verificar dispositivo legal vigente, portaria, convênio, resolução
- `[JURISPRUDÊNCIA]` — Buscar decisão de tribunal (TIT, STJ, STF) sobre tema específico
- `[BENEFÍCIO_FISCAL]` — Verificar existência, vigência e condições de benefício por UF/setor
- `[DADO_FALTANTE]` — Informação que deveria estar nos relatórios mas não foi encontrada

## Contexto
- **Cliente:** {{nome_cliente}}
- **UF:** {{uf}}
- **CNAE:** {{cnae}}
- **Período:** {{periodo}}
- **Fase da análise:** {{fase}} (Contexto / Gate / Playbook N / Cruzamento / Relatório)

## Pergunta
{{pergunta_detalhada}}

## O que já sei
{{informacoes_ja_conhecidas}}

## O que preciso confirmar
{{pontos_a_confirmar}}

## Impacto na análise
{{como_a_resposta_afeta_a_analise}}

## Sugestão de fontes para pesquisa
- [ ] RICMS/{{uf}} — Decreto {{numero_decreto}}
- [ ] SEFAZ/{{uf}} — Respostas a Consulta
- [ ] CONFAZ — Convênios e Protocolos
- [ ] STF/STJ — Tema/Súmula {{numero}}
- [ ] TIT — Câmaras Julgadoras
- [ ] Outra: {{especificar}}

## Prompt sugerido para Perplexity

```
{{prompt_formatado_para_perplexity}}
```

---
*Gerado pela skill analista-senior-icms-fiscal em {{data}}*
