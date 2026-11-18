# Etapa 0 e mapa de consultas do Sistema MA

## Consultas do Sistema MA — Mapeamento

| Consulta | Arquivo | Conteúdo | Para que serve |
|----------|---------|----------|----------------|
| 967 | Tabelas Cliente | CNPJs, CNAEs, filiais, dados cadastrais | Perfil da empresa |
| 037 | Entradas Todos Registros | TODAS as entradas da EFD-Contribuições | Base principal de créditos |
| 047 | Saídas Todos Registros | TODAS as saídas da EFD-Contribuições | Base de débitos/receitas |
| 865 | Revenda e Insumos C100/C170 | Notas sem crédito + SPED Fiscal sem EFD | Oportunidades de crédito |
| 015 | Energia Elétrica C100/C500 | Confronto Fiscal x Contribuições | Crédito energia |
| 025 | Revenda e Insumos A100/A170 | Serviços sem crédito | Oportunidades serviço |
| 063 | Entradas Ativo Imobilizado | Bens do ativo no período | Crédito imobilizado |
| 870 | Fretes Tomados D100/D101/D105 | CT-e recebidos sem crédito | Crédito subcontratação |
| 583 | Divergência Base Cálculo | BC informada vs calculada | Compliance |
| 947 | Exclusão ICMS D200/D201/D205 | ICMS excluído/não excluído das saídas | Tese do Século |
| 002 | CT-e XML Diagrama | Detalhamento dos CT-e emitidos | Receitas detalhadas |
| Apuração PIS | Gestão Fiscal mensal | Débitos, créditos, ajustes, a recolher | Apuração consolidada |
| Apuração COFINS | Gestão Fiscal mensal | Idem para COFINS | Apuração consolidada |
| M100/M110 | Crédito e Ajuste PIS | Créditos e ajustes por tipo e período | Investigar ajustes |
| M500/M510 | Crédito e Ajuste COFINS | Idem para COFINS | Investigar ajustes |
| 018 | C100/C170/0200 - Doc e Itens NF | 85 colunas: Nome Participante (col 9), CNPJ/CPF Part (cols 7/8), CFOP (col 54), Nat Crédito (col 59), CST PIS (col 73), BC PIS (col 74), Alíq PIS (col 75), CST COF (col 79), BC COF (col 80), Alíq COF (col 81), Vlr PIS (col 78), Vlr COF (col 84) | Top fornecedores, verificação alíquotas, confirmação CNPJ/CPF |

## ETAPA 0 — Identificar Arquivos e Verificar Completude

### 0.1 Listar e mapear arquivos

Listar todos os arquivos na pasta do cliente. Mapear cada arquivo para sua consulta MA.

**Consultas OBRIGATÓRIAS (sem estas, avisar o usuário antes de prosseguir):**

| # | Consulta | Verifica |
|---|---|---|
| 1 | 967 - Tabelas Cliente | Perfil, CNAE, filiais |
| 2 | 0110 - Regime Apuração | Cumulativo/NC por mês, método apropriação |
| 3 | 037 - Entradas Todos Registros | Base de créditos |
| 4 | 047 - Saídas Todos Registros | Base de débitos/receitas |
| 5 | Apuração PIS (Gestão Fiscal) | Débitos, créditos, ajustes, a recolher |
| 6 | Apuração COFINS (Gestão Fiscal) | Idem |
| 7 | 865 - Revenda/Insumos sem crédito | Oportunidades crédito |
| 8 | 063 - Ativo Imobilizado | Crédito ativo |
| 9 | e-CAC DARF | Pagamentos realizados |
| 10 | Relação Arquivos SPEDs | Quais meses foram entregues |

**Consultas IMPORTANTES (complementam):**

| # | Consulta | Para que serve |
|---|---|---|
| 11 | 018 - C100/C170/0200 | Top fornecedores, alíquotas, CNPJ/CPF |
| 12 | M100/M110 | Ajustes crédito PIS |
| 13 | M500/M510 | Ajustes crédito COFINS |
| 14 | 015 - Energia Elétrica | Crédito energia |
| 15 | 870 - Fretes Tomados | Crédito subcontratação |
| 16 | 583 - Divergência BC | Compliance |
| 17 | 025 - Serviços A100/A170 | Serviços sem crédito |

**Consultas TESES JUDICIAIS (se aplicável):**
901, 904, 909 (Exclusão ICMS), 839, 840 (Exclusão ICMS-ST), 680 (Exclusão PIS-COFINS da base), 401 (ICMS DIFAL), 947, 971 (Exclusão ICMS D200/F550)

**Consultas CONTÁBEIS (contexto):**
ECF L030/L100 (Balanço), ECD I350/I355 (Lançamentos Contábeis), ECF J050/J051 (Plano Contas), e-CAC Rendimentos, PER/DCOMP

**Apurações Gestão Fiscal:** PIS, COFINS, ICMS Próprio, IRPJ, CSLL, IPI

Se alguma consulta OBRIGATÓRIA estiver faltando → avisar o usuário com a lista do que falta. Se estiver vazia (0 linhas) → avisar também.

### 0.2 Verificar meses faltantes ou zerados

Usar a "Relação Arquivos SPEDs" e/ou a apuração PIS/COFINS para identificar:
- Meses SEM arquivo EFD-Contribuições entregue
- Meses com receita ZERO na apuração (competência zerada)

**Esses meses NÃO bloqueiam o trabalho.** O diagnóstico continua com os meses que têm dados. Porém:
- **Listar os meses zerados/faltantes** e informar ao usuário
- **Em TODAS as etapas de oportunidade (ETAPA 4, 5, 6):** excluir esses meses do cálculo de oportunidade — não é possível dizer que a empresa "deixou de tomar crédito" em um mês que ela nem entregou
- **No parecer:** incluir nota explicando quais meses foram excluídos e por quê

### 0.3 Notas técnicas de processamento

**Arquivos que podem ter read_only=False obrigatório:** Todos os arquivos do Sistema MA. O openpyxl em modo read_only não consegue ler corretamente esses arquivos (max_row=1). Sempre usar `data_only=True` sem `read_only`.

**Arquivos grandes (>50 MB):** Processar com iteração linha a linha, sem carregar tudo em memória. Reportar progresso a cada 50.000 linhas.

**Múltiplas abas em arquivos do MA — qual ler:** Arquivos como 023/840 (NFC-e, > 250 MB) costumam ter 2 abas: `Planilha1` (pivot resumo, ~60 linhas) e `Planilha` (detalhe nota a nota, > 1M linhas). Sempre **inspecionar `wb.sheetnames` primeiro** e ler a aba `Planilha` para o detalhe — `Planilha1` é apenas o pivot e não serve para análise por chave NF-e.

**Inspecionar JSON antes de mapear colunas em qualquer Excel gerado.** Se o JSON-fonte mapeia por NOME (ex: `por_fornecedor[razao_social]`), o Excel não pode assumir CNPJ na coluna A. Esse mapeamento errado gera coluna deslocada e leitura confusa para o cliente. Sempre rodar uma sondagem (ler primeira chave + primeiro valor) antes de gerar.

### 0.4 Arquivos divididos (split por limite de 1.048.576 linhas do Excel)

Quando o cliente entrega **2+ arquivos com nome quase idêntico** (ex: `023 - ... - C175.xlsx` e `023 - ... - C175 2.xlsx`), provavelmente o dump original ultrapassou o limite hard de 1.048.576 linhas do Excel e foi dividido. **Antes de somar, é OBRIGATÓRIO confirmar disjunção** — se houver sobreposição, a soma duplica.

**Procedimento de verificação (gerar script `verificar_<nn>_dedup.py`):**

1. Abrir cada arquivo, localizar a aba de detalhe (geralmente `Planilha`)
2. Para cada arquivo, extrair o conjunto de **Chaves NF-e** (coluna `Chave NF-e`)
3. Calcular: `interseção = chaves_arq1 & chaves_arq2`, `união = chaves_arq1 | chaves_arq2`
4. Reportar: chaves arq1, chaves arq2, em comum, só em arq1, só em arq2, união deduplicada
5. **Veredito:**
   - Interseção = 0 → **disjuntos**, somar diretamente
   - Interseção > 0 → **deduplicar via união** antes de qualquer agregação
   - Interseção ≥ 95% × min(arq1, arq2) → **arquivos são cópias**, usar apenas um

**Confronto com JSON consolidado:** se já existe um arquivo de análise (ex: `analise_teses.json`) que combina os 2 arquivos, validar que a soma direta (arq1 + arq2) bate com o consolidado ao centavo. Diferença > R$ 1 → investigar.

Salvar resultado em `_trabalho/verificacao_<nn>_dedup.json` para rastreabilidade.
