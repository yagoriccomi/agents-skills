# QA pré-entrega

## PIPELINE DE QA — Revisão pré-entrega com agentes paralelos (OBRIGATÓRIO)

Antes de declarar "entregável pronto" ao cliente, executar revisão por **2 agentes em paralelo** (gerar `REVISAO QA - [CLIENTE] - Pre-Entrega.docx` consolidando o resultado).

### Agente 1 — Revisão do parecer Word

Briefing ao agente: passar caminho do .docx, listar os 8 ajustes/seções obrigatórias do parecer, e pedir veredicto **APROVADO / COM RESSALVAS / REPROVADO** sob ~600 palavras com 3 grupos: (A) Aderência aos requisitos, (B) Problemas encontrados, (C) Sugestões.

**Checklist de termos proibidos** (lista por cliente — cada cliente pode ter os seus):
- Conteúdo removido pelo usuário (ex: SELIC, Mútuo, Fornecedores R$ 7M, 865 quando excluído)
- Janelas antigas (ex: "12/2024" depois que o usuário pediu "01/2026")
- Totais antigos (ex: "R$ 1.071.551" depois de recalcular)

**Checklist de coerência aritmética:**
- Soma das oportunidades bate com o total apresentado no Resumo
- Teto + Capacidade + Excedente = Crédito identificado
- PIS + COFINS = Total
- Janela usada bate em todas as menções (capa, tabela, detalhamento, evidência)

**Checklist de formatação:**
- Separador BR (regex `R\$ \d{1,3},\d{3}` é violação — vírgula como separador de milhar é US)
- Acentuação correta em todo texto visível
- Tabelas com cabeçalho azul `#1F4E79` e Calibri

### Agente 2 — Revisão dos Excels de evidência

Briefing ao agente: passar pasta `EVIDENCIAS/`, listar os arquivos (OP-NN, PA-NN, OP-Monetização) com seus valores esperados (do `quadro_oportunidades.json` e `analise_031_darf.json`), e pedir veredicto.

**Checklist por arquivo:**
- 3 abas mínimas: Resumo / Detalhe(s) / Memoria_Calculo
- Valor da aba Resumo bate com o JSON consolidado (centavos)
- Aba de detalhe contém APENAS as linhas que entram na soma do Resumo (não misturar com itens de outras oportunidades)
- Cabeçalhos não estão deslocados (sempre inspecionar JSON-fonte primeiro)
- `cell.number_format = 'R$ #,##0.00'` aplicado em TODAS as células numéricas
- Memoria_Calculo cita: fundamento legal, alíquotas, filtros, fonte (qual JSON / qual SPED), via de aproveitamento
- Sem linhas residuais de copy-paste de outra oportunidade (varrer cada Memoria_Calculo)
- Cenários sempre com timing explícito (Total + Parcelas + Crédito por parcela)

### Aplicação dos achados

Se algum agente devolveu **REPROVADO**: bloquear entrega, corrigir, regenerar, re-revisar.
Se **COM RESSALVAS**: corrigir as triviais (formatação, copy-paste residual) automaticamente. As substantivas mostrar ao usuário antes de aplicar.
Se **APROVADO**: liberar entregáveis ao cliente.
