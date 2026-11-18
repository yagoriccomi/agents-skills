---
name: preenchimento-planilha-oportunidades-riscos-fiscal
description: Preenche a aba "Oportunidades e Riscos" a partir da planilha/aba de diagnóstico incluída no arquivo (a aba nova é aquela cujo nome é diferente de "Oportunidades e Riscos", "Catálogo" e "Instruções"). Casa cada oportunidade/risco com o Catálogo (código CLIENTE_910-/ICM-/IRP-/PC-/IRC- etc.), preenchendo Oportunidade, Escopo, Base Legal (via PROCV), Situação Identificada, Grau de Risco e Recomendação. Usar sempre que o usuário pedir para "preencher a aba Oportunidades e Riscos" a partir de um Sumário Executivo / diagnóstico incluído.
---

## Quando usar

Quando o usuário pedir para **preencher a aba "Oportunidades e Riscos"** a partir dos riscos e oportunidades de uma planilha/aba de diagnóstico incluída no mesmo arquivo (ex.: "Sumário Executivo", "Diagnóstico", etc.). O objetivo é transportar cada oportunidade e risco para a aba padrão, casando com o Catálogo e redigindo as colunas de análise.

## Regra de ouro — NUNCA gravar sem confirmação

Primeiro apresentar em chat a **tabela de mapeamento** (item da aba de origem → código do Catálogo, com Grau e via Administrativo/Judicial) e os pontos de julgamento (itens novos sem equivalente, riscos, conversões de grau). Só gravar na planilha após confirmação explícita do usuário. Nunca usar `allow_overwrite` antes da confirmação.

## Passo 0 — Identificar a aba de origem

Listar as abas do arquivo. A aba de origem (diagnóstico) é **aquela cujo nome é diferente de** `Oportunidades e Riscos`, `Catálogo` e `Instruções`. Se houver mais de uma candidata (ex.: também existir "Identificação"), escolher a que contém as seções de oportunidades/riscos (cabeçalhos como "OPORTUNIDADES TRIBUTÁRIAS" e "RISCO IDENTIFICADO", com colunas Oportunidade / Valor (R$) / Risco / Base Legal / Observações); em caso de dúvida, perguntar ao usuário qual aba usar.
Done when: a aba de origem está identificada e suas linhas de oportunidade e de risco foram lidas.

## Passo 1 — Ler origem e Catálogo

1. Ler a tabela de oportunidades da origem (nº, Oportunidade, Valor (R$), Risco [Baixo/Moderado/Alto], Base Legal, Observações) e a(s) linha(s) de **risco** (valor tipicamente negativo).
2. Ler o `Catálogo` em `A2:E146`: coluna **A = Rótulo** no formato `CÓDIGO — Título` (travessão " — " com espaços), **D = Tributos (Escopo)**, **E = Base Legal**.

## Passo 2 — Estrutura da aba destino "Oportunidades e Riscos"

Cabeçalhos na **linha 5**; dados a partir da **linha 6**. As colunas A, C e G já vêm prontas no template:
- **A — Ponto**: já numerado (não reescrever).
- **B — Oportunidade**: escrever o **Rótulo exato do Catálogo** (coluna A do Catálogo) — é a chave do PROCV.
- **C — Escopo**: fórmula `=IFERROR(VLOOKUP(Bn,Catálogo!$A$2:$E$146,4,FALSE),"")` (preenche o tributo automaticamente). **Não editar** quando vier do catálogo.
- **D — Risco ou Oportunidade**: "Oportunidade" ou "Risco".
- **E — Administrativo/Judicial**: via de recuperação.
- **F — Situação Identificada**: texto técnico (ver Passo 4).
- **G — Base Legal**: fórmula `=IFERROR(VLOOKUP(Bn,Catálogo!$A$2:$E$146,5,FALSE),"")`. **Não editar** quando vier do catálogo.
- **H — Valor Oportunidade R$**: **fórmula** vinculada à célula de valor da aba de origem (ex.: `='Sumário Executivo'!C14`). Envolver nome de aba com espaço/acento em aspas simples.
- **I — Grau de Risco**: Baixo / Médio / Alto.
- **J — Recomendação**: texto diretivo (ver Passo 4).

Se o template não tiver as fórmulas de C/G até a última linha necessária, copiar o padrão de uma linha existente para baixo antes de escrever B.

## Passo 3 — Casar cada item com o Catálogo

Para cada oportunidade/risco, procurar no Catálogo o **título equivalente** e usar o Rótulo completo em B. Exemplos de equivalências (supermercado/varejo PIS/COFINS):
- Ativo Imobilizado → `PC-062 — Imobilizado - Máquinas, Equipamentos e Benfeitorias`
- Tese do Século (exclusão ICMS) → `PC-020 — Exclusão do ICMS Próprio da base de cálculo`
- Exclusão ICMS-ST → `PC-056 — Exclusão do ICMS-ST da base de cálculo`
- Crédito sobre Revenda → `PC-035 — Crédito - Revenda`
- Insumos → `PC-067 — Insumos utilizados na atividade`
- Crédito alíquota zero (Simples) → `PC-037 — Crédito de PIS e COFINS sobre aquisições SN (Alíquota zero)`
- Tributação indevida (outras saídas) → `PC-085 — Receitas de Venda - Tributação Indevida`
- Aluguel → `PC-024 — Crédito - Aluguel`
- Depreciação → `PC-132 — Crédito - Depreciação - Bens do Ativo Imobilizado`
- Taxas de cartão → `PC-040 — Crédito -  Despesas de taxa de cartão de crédito` (atenção ao espaço duplo)
- Subvenção para Investimento → `IRC-099 — Subvenção para Investimento`
- Risco de crédito indevido/sem lastro → `PC-149 — Registro F100 - Créditos escriturados sem lastro identificado`

**Item novo (sem equivalente no Catálogo)** — ex.: "Tributação indevida sobre bonificações e doações": escrever o título livremente em B (não haverá PROCV) e **preencher manualmente** C (Escopo, ex.: `PIS/COFINS`) e G (Base Legal, ex.: `Art. 1º, caput e § 3º, das Leis nº 10.637/2002 e nº 10.833/2003; SC Cosit nº 291/2017`).
Done when: cada linha tem B preenchido; C/G resolvidos (PROCV) ou preenchidos manualmente para itens novos.

## Passo 4 — Situação (F), Grau (I) e Recomendação (J)

Usar o conhecimento da skill `revisao-completa-oportunidades` (colunas F, I e J):
- **F (Situação Identificada)**: descrição técnica e concisa do que foi identificado (base do razão/EFD quando houver), com a tese/fundamento e eventuais ressalvas.
- **I (Grau de Risco)**: mapear o risco da origem para **Baixo / Médio / Alto**. Converter "Moderado" → **Médio**.
- **J (Recomendação)**: tom **diretivo** (verbo imperativo — "Apropriar", "Excluir", "Regularizar", "Avaliar"), coerente com F e I. Para teses de **risco Alto** (ex.: insumos por essencialidade Tema 779, taxas de cartão / EREsp 1.810.630), recomendar preferência pela **via Judicial** (E = "Judicial"); para as demais, via **Administrativa** (PER/DCOMP, retificação da EFD-Contribuições).

## Passo 5 — Riscos: valor negativo

Toda linha classificada como **"Risco"** deve ter o valor **negativo**. Vincular por fórmula garantindo o sinal: `=-ABS('Sumário Executivo'!C31)` (assim permanece negativo mesmo que a origem venha positiva). D = "Risco".
Done when: todas as linhas de risco têm valor negativo.

## Passo 6 — Formatação

Via `execute_office_js` (formatação por intervalo, do cabeçalho linha 5 até a última linha de dados):
- **Larguras** ajustadas ao texto do cabeçalho da linha 5, priorizando caber sem rolagem lateral. Referência (pt): A 40 · B 110 · C 58 · D 80 · E 92 · F 135 · G 150 · H 88 · I 62 · J 150 (≈965 pt no total).
- **Cabeçalho (linha 5)**: `wrapText = true`, horizontal **Center**, vertical **Center**.
- **Dados**: vertical **Top** e `wrapText = true`. Colunas de texto longo **B, F, G, J** → horizontal **Justify**; colunas curtas **A, C, D, E, I** → horizontal **Center**. H mantém formato de moeda (negativos em vermelho/parênteses).
- **Bordas** finas pretas em todo o bloco de dados (`A6:Jn`).
- **Autoajustar a altura** das linhas ao conteúdo (`autofitRows`).
Done when: releitura confirma larguras aplicadas, F/G/J com Justify+wrap+Top e bordas no bloco.

## Encerramento

Reler o intervalo preenchido (`A5:Jn`) e conferir: PROCV resolvido sem erro em C/G, valores de H batendo com a origem, riscos negativos, sem #N/D/#VALUE!/#REF!. Apresentar resumo curto com as células/linhas alteradas (com citações) e sinalizar pontos de atenção (itens novos, base legal auto-preenchida que fuja do tema, enquadramento de risco) para eventual ajuste.
