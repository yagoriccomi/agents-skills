# Entregáveis e padrão de formatação

## ENTREGÁVEIS — Gerados ao longo de CADA ETAPA

Todos os outputs ficam na pasta `Diagnóstico` criada dentro da pasta do cliente. Cada etapa gera seus arquivos conforme vai sendo executada — não esperar a ETAPA 10 para gerar tudo de uma vez.

### Estrutura da pasta Diagnóstico

```
[Pasta do Cliente]\Diagnóstico\
├── PARECER - [CLIENTE] - Diagnostico PIS-COFINS.docx     ← Word principal (alimentado a cada etapa)
├── 865 - [CLIENTE] - Classificada PIS-COFINS.xlsx         ← Classificação itens 865 (ETAPA 4)
├── 063 - [CLIENTE] - Ativo Imobilizado Classificado.xlsx  ← Classificação ativo (ETAPA 5)
├── REVISAO QA - [CLIENTE] - Pre-Entrega.docx              ← Revisão QA (antes de entregar)
└── (outros Excel de suporte conforme necessidade)
```

### Parecer Word — nível Big4, alimentado incrementalmente

O parecer é UM ÚNICO arquivo Word que vai sendo ALIMENTADO a cada etapa concluída. Nunca recriar do zero — sempre editar a versão anterior (feedback: não perder conteúdo validado).

**Padrão de qualidade: Big4.** Estruturado, profissional, com seções numeradas, linguagem técnica precisa, base legal em todas as afirmações, farol de risco. Um sócio de Big4 deveria poder pegar esse parecer e apresentar ao cliente sem ajustes.

**Estrutura do parecer:**
1. Capa (cliente, CNPJ, período, regime, data, status)
2. Sumário
3. Resumo para o Decisor (1 página — quem é, quanto paga, o que encontramos, riscos, recomendação)
4. ETAPA 1 — Perfil da Empresa + Contexto Financeiro
5. ETAPA 2 — Apuração PIS/COFINS (todas as visões obrigatórias)
6. ETAPA 3 — Investigações (M510, F100, alíquotas)
7. ETAPA 4 — Oportunidades 865 (com classificação da analista-pis-cofins)
8. ETAPA 5 — Ativo Imobilizado (com reconciliação)
9. ETAPA 6 — Fretes Tomados
10. ETAPA 7 — Divergências BC
11. ETAPA 8 — Conciliação DARF
12. Quadro Consolidado de Oportunidades e Riscos
13. Próximos Passos Recomendados

**Formatação:** tabelas com cabeçalho azul escuro #1F4E79 (texto branco), Calibri 8-10pt, linhas alternadas cinza #F2F2F2, observações com farol (verde/amarelo/vermelho), base legal citada em cada recomendação. Acentuação correta em todo o documento.

### ENTREGÁVEIS — Estrutura Final (DOIS resumos + planilhas de evidência amarradas)

**Filosofia da entrega ao cliente:** o cliente NÃO recebe um arquivo por etapa. Ele recebe DOIS resumos finais (Oportunidades + Passivos/Riscos), cada item com abertura/amarração explícita às planilhas de evidência. As planilhas existem para PROVAR cada bullet — toda linha de oportunidade ou de passivo deve apontar para um Excel específico onde o cliente clica e vê a base.

Mais tarde, esses dois resumos viram **uma apresentação executiva em bullet points** (oportunidades + passivos), com as planilhas anexas como evidência.

#### Estrutura da pasta `Diagnóstico\` (entrega final ao cliente)

```
[Pasta do Cliente]\Diagnóstico\
├── 01 - RESUMO DE OPORTUNIDADES - [CLIENTE].docx       ← Word executivo: cada oportunidade com abertura + amarração à planilha
├── 02 - RESUMO DE PASSIVOS E RISCOS - [CLIENTE].docx   ← Word executivo: cada risco com abertura + amarração à planilha
├── 03 - APRESENTACAO EXECUTIVA - [CLIENTE].pptx        ← (Gerada DEPOIS dos 2 Word, sob demanda) Bullet points consolidados
├── EVIDENCIAS\                                         ← Planilhas de evidência (uma por item amarrado)
│   ├── EV-OP-01 - 865 Creditos Nao Apropriados.xlsx
│   ├── EV-OP-02 - Energia Eletrica Gap.xlsx
│   ├── EV-OP-03 - Imobilizado Nao Creditado.xlsx
│   ├── EV-OP-04 - Fretes Tomados.xlsx
│   ├── EV-OP-05 - Divergencia BC 583.xlsx
│   ├── EV-PA-01 - Rateio 0111 100%.xlsx
│   ├── EV-PA-02 - F100 Nat13 CST51.xlsx
│   ├── EV-PA-03 - Divergencia DARF.xlsx
│   └── ...
└── _trabalho\                                          ← Pasta de trabalho interno (não vai ao cliente)
    ├── PARECER_PIS_COFINS_[CLIENTE].xlsx              ← Excel com 8 abas (rastreio das etapas, base do diagnóstico)
    └── ENTREGAVEL_865_[CLIENTE].xlsx                  ← Excel base classificada 865 (5 abas)
```

#### Documento 1: `01 - RESUMO DE OPORTUNIDADES - [CLIENTE].docx`

Word executivo onde CADA oportunidade tem:

1. **Identificador** (OP-01, OP-02, ...) → casa com o arquivo de evidência `EV-OP-NN`
2. **Título** curto e direto
3. **Bullet points executivos** (3-5 linhas, prontos para virar slide):
   - O que é a oportunidade (1 linha)
   - Quanto vale: Base, PIS, COFINS, Total (1 linha)
   - Por que existe (causa identificada — não apresentar oportunidade sem causa)
   - Base legal (1 linha — artigo da lei)
   - Farol de risco (verde/amarelo/vermelho) e justificativa
4. **Abertura/Amarração** — bloco "Como confirmar":
   - Caminho para a planilha de evidência: `EVIDENCIAS\EV-OP-NN - [...].xlsx`
   - Aba específica + faixa de linhas onde está a base
   - Filtros sugeridos para o cliente conferir
5. **Ação recomendada** — quem faz, prazo, mecanismo (retificação EFD / PER/DCOMP / corrigir parametrização)

Estrutura do Word: capa → sumário → seção por oportunidade (OP-01 ... OP-NN) → quadro consolidado final (tabela com #, Título, Base, PIS, COFINS, Total, Farol, Evidência).

#### Documento 2: `02 - RESUMO DE PASSIVOS E RISCOS - [CLIENTE].docx`

Mesma estrutura do Doc 1, mas para passivos/riscos. Cada item:

1. **Identificador** (PA-01, PA-02, ...) → casa com `EV-PA-NN`
2. **Título** do risco
3. **Bullet points executivos:**
   - Qual é o risco (1 linha)
   - Quanto pode custar: valor envolvido, exposição máxima, exposição provável (1 linha)
   - O que está acontecendo hoje (1-2 linhas — explicação da prática atual)
   - Por que é risco (base legal / posição da Receita / jurisprudência contrária)
   - Farol (vermelho = autuação certa / amarelo = controvérsia / verde = formal apenas)
4. **Abertura/Amarração:** caminho para `EVIDENCIAS\EV-PA-NN`, aba, filtros para o cliente conferir
5. **Ação recomendada** para mitigar (ajuste, retificação, defesa, descontinuar prática)

Estrutura: capa → sumário → seção por passivo (PA-01 ... PA-NN) → quadro consolidado (#, Tipo, Título, Valor, Risco, Ação, Evidência).

#### Pasta `EVIDENCIAS\` — uma planilha por item amarrado

**Convenção de nomenclatura:** `EV-OP-NN - [Nome curto].xlsx` para oportunidades, `EV-PA-NN - [Nome curto].xlsx` para passivos. NN é o número que aparece no Word.

**Estrutura mínima de cada planilha de evidência (3 abas):**

| Aba | Conteúdo |
|---|---|
| **1. Resumo** | Cabeçalho com identificador (OP-NN ou PA-NN), título, valor (Base, PIS, COFINS, Total), causa, base legal, farol, ação recomendada. **Espelha o que está no Word — o cliente abre o Excel e reconhece o item.** |
| **2. Base de Dados** | A base nota a nota / mês a mês / item a item que prova o número. **Filtro automático ativado.** Para 865: 19 colunas conforme padrão. Para Energia: lista de meses sem crédito × valor estimado × fornecedor. Para DARF: apurado × pago × diferença mês a mês. |
| **3. Memorial de Cálculo** | Como o número foi calculado: filtros aplicados, exclusões, fórmulas. Auditável — outro analista deve conseguir refazer. |

**Quando o item for muito pequeno** (ex: imobilizado com 4 linhas), a planilha pode ter só a aba "Resumo + Base" combinada — o que importa é a amarração funcionar.

#### Excel de trabalho interno: `_trabalho\PARECER_PIS_COFINS_[CLIENTE].xlsx` — 8 abas

Esse Excel é a BASE do diagnóstico que sustenta os dois Word — não vai ao cliente, fica no time. Estrutura validada em produção:

| # | Aba | Conteúdo |
|---|---|---|
| 1 | **0. Inventário** | # / Consulta / Arquivo / Tamanho / Status; "CONSULTAS NÃO DISPONÍVEIS" listando faltantes |
| 2 | **1. Perfil da Empresa** | Cadastro, regime mês a mês, período, atividade real, composição CFOP entradas/saídas, créditos por natureza qualitativos, ALERTAS ETAPA 1 numerados |
| 3 | **2. Painel Mensal** | (A) Resumo período; (B) Painel PIS 21 colunas (Mês, Receita Total, % Tributada, Base Débito, Débito PIS, Base Crédito, Nat 01..13, Crédito PIS, Ajustes, M110(+), Cred Disponível, Saldo Crédito, PIS a Recolher, Rateio %); (C) Painel COFINS idêntico; (D) Alertas ETAPA 2 |
| 4 | **3. Investigações** | Subseções 3.1..3.X numeradas (Nat 13, M110/M510, Energia, ICMS, Imobilizado, Fretes, Nat 02, Rateio) com bloco CONCLUSÃO + AÇÃO ao final |
| 5 | **4. Análise 865** | (A) Filtros aplicados; (B) Resultado consolidado; (C) Por Grupo; (D) Por CFOP; (E) Top 30 Fornecedores; (F) Notas e ressalvas |
| 6 | **5. Complementares** | ETAPAS 5-9: Imobilizado (063), Fretes (870), Divergências BC (583), Conciliação DARF, Conciliação 037 × Apuração |
| 7 | **6. Mapa Final** | Espelho dos dois Word: OPORTUNIDADES + RISCOS + NOTAS + PRÓXIMOS PASSOS — esta aba é a que ALIMENTA o Word |
| 8 | **Histórico** | Log execução por data/etapa/descrição/status |

Excel base 865 classificada (`_trabalho\ENTREGAVEL_865_[CLIENTE].xlsx` — 5 abas: Sumário Executivo / Visão por Grupo / Visão por Fornecedor / Visão por Período / Base de Dados 19 colunas com filtro automático) — nasce na ETAPA 4 e vira a evidência `EV-OP-01`.

### Padrão de formatação (inegociável — todos os arquivos)

- **Filtro automático** em toda aba com cabeçalho de tabela
- **Cores por classificação:**
  - Verde `#C6EFCE` = oportunidade confirmada
  - Vermelho `#FFC7CE` = risco/passivo
  - Amarelo `#FFEB9C` / `#FFF2CC` = a investigar / período com M510
  - Azul `#BDD7EE` = ativo destaque
  - Cinza `#F2F2F2` = mês excluído / linha alternada
  - Cabeçalho: azul escuro `#1F4E79` texto branco
- **Numeração brasileira:** R$ separador milhar ponto, decimal vírgula
- **Acentuação correta** em TODO texto visível ao cliente (acentos, til, cedilha)
- **Word:** Calibri, tabelas com cabeçalho azul `#1F4E79`/branco, farol colorido nas conclusões, base legal em cada item

### Regra de execução (inegociável)

1. **Os dois Word + as planilhas de evidência são UMA entrega só.** Nenhum dos dois Word vai ao cliente sem a pasta `EVIDENCIAS\` completa e amarrada. Toda linha de oportunidade tem `EV-OP-NN` correspondente. Toda linha de passivo tem `EV-PA-NN` correspondente.
2. **Nunca entregar incompleto.** Cada etapa fecha com o Excel de trabalho atualizado E o Word + EVIDENCIAS atualizados quando o item for confirmado. Sempre mostrar ao usuário o que foi gerado e onde está antes de seguir.
3. **Liberar para o usuário a cada etapa concluída.** Avisar explicitamente "ETAPA X concluída. Arquivos atualizados: [lista com caminhos]. Aguardando validação." e aguardar OK.
4. **Pasta `Diagnóstico` é o destino oficial.** Trabalhos prévios em `ANALISES` ou outras pastas são preservados como referência, mas a entrega oficial está em `Diagnóstico\`.
5. **A apresentação `.pptx` é gerada SOB DEMANDA**, depois que os dois Word + evidências estiverem validados pelo usuário. Os bullet points executivos dos Word já são o esqueleto da apresentação.
