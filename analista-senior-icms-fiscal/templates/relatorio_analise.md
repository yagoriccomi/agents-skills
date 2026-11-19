# Relatório de Análise de ICMS — {{NOME_CLIENTE}}

**Data:** {{data}}
**Período analisado:** {{periodo_inicio}} a {{periodo_fim}}
**Analista:** Skill Analista Sênior ICMS (Claude Code)
**Revisor:** Diego — ESCRITORIO_02

---

## 1. RESUMO EXECUTIVO

{{resumo_3_paragrafos_max}}

**Potencial total estimado de recuperação:** R$ {{valor_total}}
- Créditos seguros: R$ {{valor_seguro}}
- Créditos arrojados: R$ {{valor_arrojado}}
- Em investigação: R$ {{valor_investigacao}}

---

## 2. CONTEXTO DA EMPRESA

{{inserir_contexto_empresa_preenchido}}

---

## 3. GATE DE CONCILIAÇÃO DA APURAÇÃO

### 3.1 Benefício fiscal identificado
{{descricao_beneficio_ou_nenhum}}

### 3.2 Impacto no creditamento
{{analise_se_substitui_credito_real}}

### 3.3 Conclusão do gate
- [ ] LIBERADO — prosseguir análise de créditos normalmente
- [ ] BLOQUEADO — crédito presumido substitui crédito real; oportunidades limitadas a: {{especificar}}
- [ ] PARCIAL — benefício aplica-se apenas a {{escopo}}; demais operações podem ter crédito

---

## 4. ACHADOS POR PLAYBOOK

### 4.1 Playbook 1 — Insumos Industriais
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_1}}

### 4.2 Playbook 2 — Ativo Imobilizado (CIAP)
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_2}}

### 4.3 Playbook 3 — Conformidade de Documentos
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_3}}

### 4.4 Playbook 4 — Combustíveis
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_4}}

### 4.5 Playbook 5 — Energia Elétrica
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_5}}

### 4.6 Playbook 6 — Substituição Tributária
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_6}}

### 4.7 Playbook 7 — Fornecedor Inidôneo
**Aplicável?** [ ] Sim [ ] Não
{{achados_playbook_7}}

---

## 5. CRUZAMENTOS DE RELATÓRIOS MA

### 5.1 Rel. 197 × Rel. 198 — Entradas sem crédito vs EFD/XML
{{resultado_cruzamento_1}}

### 5.2 Rel. 187 × G125 — Ativos não incluídos no CIAP
{{resultado_cruzamento_2}}

### 5.3 Rel. 185 × E110 — Fator CIAP vs Apuração
{{resultado_cruzamento_3}}

### 5.4 E110 × E111 × E116 — Consistência da apuração
{{resultado_cruzamento_4}}

### 5.5 Rel. 207 × E110 — Mix de saídas vs débitos
{{resultado_cruzamento_5}}

---

## 6. QUADRO CONSOLIDADO DE OPORTUNIDADES

| # | Descrição | Playbook | Relatório-fonte | Valor estimado | Classificação de risco | Fundamento legal |
|---|-----------|----------|-----------------|----------------|----------------------|------------------|
| 1 | {{desc}} | {{pb}} | {{rel}} | R$ {{val}} | {{risco}} | {{fund}} |
| 2 | | | | | | |
| 3 | | | | | | |

### Legenda de risco:
- **SEGURO** — Fundamentação pacífica (lei, jurisprudência consolidada)
- **ARROJADO** — Jurisprudência favorável, mas Fisco pode contestar
- **ALTO RISCO** — Sem fundamentação clara, tema polêmico

---

## 7. PERGUNTAS PENDENTES

| # | Categoria | Pergunta | Impacto |
|---|-----------|----------|---------|
| 1 | {{cat}} | {{pergunta}} | {{impacto}} |

*(Perguntas detalhadas no formato Perplexity estão em anexo)*

---

## 8. RECOMENDAÇÕES DE AÇÃO

### Ações imediatas (créditos seguros):
1. {{acao_1}}
2. {{acao_2}}

### Ações após validação (créditos arrojados):
1. {{acao_3}}
2. {{acao_4}}

### Ações preventivas:
1. {{acao_5}}
2. {{acao_6}}

---

## 9. RED FLAGS IDENTIFICADAS

{{lista_de_red_flags_se_houver}}

---

## 10. NOTAS TÉCNICAS

### Dispositivos legais citados:
{{lista_artigos_citados}}

### Jurisprudência referenciada:
{{lista_jurisprudencia}}

### Observações da análise:
{{observacoes_tecnicas}}

---

*Relatório gerado pela skill analista-senior-icms-fiscal do Claude Code.*
*A análise é baseada nos dados disponíveis nos relatórios do Sistema MA e na metodologia da Persona Especialista em ICMS.*
*Todos os achados devem ser validados pelo analista responsável antes de execução.*
*Valores estimados são preliminares e sujeitos a confirmação com dados complementares.*
