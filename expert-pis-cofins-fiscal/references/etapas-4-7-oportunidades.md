# Etapas 4 a 7: oportunidades (865), imobilizado, fretes e divergências

## ETAPA 4 — Análise de Oportunidades (865)

### Regra geral — Janela de prescrição (aplica a TODAS as oportunidades, não só 865)

A janela de uma oportunidade é a **interseção** entre:
1. **Prescrição quinquenal** — cutoff = `hoje − 5 anos` (Art. 168 CTN c/c LC 118/2005)
2. **Disponibilidade dos dados** — primeiro mês com arquivo entregue até último mês com arquivo entregue
3. **Período em que a empresa estava em Lucro Real / regime NC** — fora disso, regra é diferente
4. **Tese específica** — Tema 69 STF: empresa pode ter começado a excluir antes do limite (12/2021 no caso CLIENTE_912)

Sempre **estender a janela ao MÁXIMO** dentro da prescrição. Se há dados até 01/2026, usar 05/2021–01/2026 (não parar em 12/2024 só porque o ano está fechado).

**Regra de cálculo da janela:** filtrar diretamente mês a mês a partir do `por_periodo` do JSON-fonte. **Não aplicar ratio sobre total bruto** — quando há múltiplos arquivos (ex: 022 + 023), filtrar cada um separadamente e somar. Ratio uniforme distorce a base de cada arquivo (embora o crédito final possa coincidir, a base reportada no parecer fica errada).

**Reportar a janela em todo lugar:** título da oportunidade, coluna "Período" da tabela consolidada, descrição do detalhamento, memória de cálculo do Excel de evidência, bullets dos próximos passos.

### A 865 — fundamento

**A 865 é a consulta principal de oportunidade.** Ela consolida:
- Notas na EFD-Contribuições SEM crédito (CST 70-75)
- Notas no SPED Fiscal que NÃO estão na EFD-Contribuições

### Filtros obrigatórios:
1. **Descartar** cfop_permite_credito = "Não" (depósito, comodato, transferência)
2. **Descartar** situacao = "C/ Crédito" (já creditado)
3. **Descartar** situacao = "Escriturado QTD Itens Diferentes"
4. **Descartar** meses com apuração zerada (ex: MAR/2022)
5. **Marcar** meses com ajuste M510 como "possivelmente coberto"

### Classificação (OBRIGATÓRIO — INVOCAR SKILL + GATE NCM):

**GATE NCM x REGIME — BLOQUEANTE (executar ANTES de qualquer classificação de uso/propósito):**

Para CADA item, a PRIMEIRA verificação é o NCM contra as tabelas legais. A ordem é inviolável:

1. **NCM é monofásico (Lei 10.147/2000)?** → Se sim: NÃO gera crédito revenda (Art.3°,§2°,I). PARAR.
2. **NCM é alíquota zero (Lei 10.925/2004)?** → Se sim: NÃO gera crédito (Art.3°,§2°,II). PARAR. Mesmo que seja "insumo de padaria" — se o NCM é alíquota zero, o PIS/COFINS na aquisição é zero, não há o que creditar.
3. **NCM é regime normal (CST 01)?** → SOMENTE AGORA classificar o uso: Insumo (Art.3°,II) / Ativo (Art.3°,VI) / Consumo (Art.3°,§2°,II).

**ERRO FATAL A EVITAR:** Classificar um item como "Insumo Produção — Sim" baseado na descrição ("massa de pão", "farinha") sem verificar que o NCM (1901, 1701, 1507) é alíquota zero. A descrição indica o USO, mas o NCM define o REGIME TRIBUTÁRIO. Se o regime é zero, o crédito é zero — independente do uso.

**Depois do Gate NCM, INVOCAR a skill `analista-pis-cofins-fiscal`** (`../analista-pis-cofins-fiscal/SKILL.md`) para os itens com NCM em regime NORMAL, aplicando as regras de essencialidade/relevância (REsp 1.221.170/STJ) conforme o contexto da empresa.

**Ressalva CFOP 1407 → Edificação:** Itens em CFOP 1407 (uso/consumo com ST) que pela essência são materiais de construção (cimento, porcelanato, argamassa, vidro temperado com descrição "USO DA LOJA") podem ser reclassificados como edificação (Art. 3°, VII). Porém, incluir SEMPRE a ressalva: "Crédito de edificação condicionado à reclassificação dos itens de CFOP 1407 para ativo imobilizado, com comprovação de incorporação ao imóvel." Sem essa ressalva, o crédito é contestável.

### Investigação ANTES de apresentar:
Para cada categoria com valor relevante, verificar:
- O mesmo fornecedor aparece na 037 COM crédito? → Por que às vezes sim e às vezes não?
- É concentrado em filial específica? → Problema de parametrização da filial
- É concentrado em mês específico? → Coincide com mês zerado ou filial nova?
- A filial é nova (fase de implantação)? → Créditos da construção não apropriados

### Entregável:
Excel com 5 abas:
1. **Base Classificada** — nota a nota, com filtro automático, colunas de exclusão e M510
2. **Resumo por Categoria** — bruto, excluído, M510, oportunidade nova, PIS+COFINS
3. **Por Filial × Período** — matriz cruzada
4. **Correlação M510 × 865** — demonstrativo mês a mês
5. **Top Fornecedores** — maiores fornecedores da oportunidade nova

### Cores:
- Cinza (#D9D9D9): mês excluído (apuração zerada)
- Amarelo (#FFF2CC): período com ajuste M510 (possivelmente coberto)
- Verde (#C6EFCE): oportunidade nova confirmada
- Vermelho (#FFC7CE): risco/passivo

## ETAPA 5 — Ativo Imobilizado (063)

1. Classificar cada bem pela descrição, NCM e fornecedor
2. Definir modalidade de crédito:
   - **Crédito na aquisição** (Art. 3°, §14, das Leis 10.637/2002 e 10.833/2003, com redação dada pela Lei 14.592/2023) — para máquinas e equipamentos novos destinados ao ativo imobilizado utilizados na atividade. Referência histórica: Lei 11.774/2008.
   - **48 parcelas** (Art. 3°, VI) — mobiliário, equipamentos gerais
   - **24 parcelas** (Art. 3°, VII) — edificações e benfeitorias incorporadas ao imóvel
3. Separar: existe no EFD mas NÃO na CON (coluna "Existe - CON") = oportunidade mais grave
4. **RECONCILIAR com créditos já tomados na apuração (OBRIGATÓRIO ANTES de apresentar oportunidade):**
   - Verificar na ETAPA 2: quanto de Nat 09 (depreciação), Nat 10 (aquisição) e Nat 11 (edificação) a empresa JÁ creditou
   - Verificar na 037 se há registros F120 (depreciação) ou F130 (aquisição) já escriturados
   - **Apresentar tabela de reconciliação:** Total bens 063 (-) Base já creditada (=) Oportunidade LÍQUIDA
   - NUNCA dizer "ZERO crédito" se a apuração mostra crédito parcial em qualquer natureza de ativo
5. Alertar: helicóptero (sem vínculo), automóvel de passeio (vedado Art. 3°, §2°, II), cerveja (não é ativo)
6. **Alerta de prazo decadencial:** Para cada bem, calcular meses restantes até prescrição (5 anos da aquisição, Art. 807 IN 2.121/2022). Se algum bem tem < 3 meses restantes → **ALERTA DE URGÊNCIA** com data-limite explícita. A retificação da EFD deve ser iniciada ANTES da prescrição.
7. **Cenários de aproveitamento — sempre apresentar timing explícito.** Quando o mesmo bem tem 2+ caminhos possíveis (ex: Nat 10 vs Nat 11 para edificação), montar tabela comparativa com colunas: **Cenário | Detalhe | Base | Crédito Total | Parcelas | Crédito por parcela**. Crédito total pode coincidir, mas o VPL é diferente — Nat 10 (imediato) vale mais hoje que Nat 11 (24 parcelas). Sem essa segregação, o cliente não consegue decidir.

## ETAPA 6 — Fretes Tomados (870)

1. Verificar CT-e de terceiros emitidos PARA a empresa
2. Se situação "Somente EFD-ICMS/IPI" → não creditou
3. Crédito Art.3o,XIV (subcontratação transporte)
4. Excluir meses zerados

## ETAPA 7 — Divergências (583)

1. Comparar BC informada vs BC calculada
2. Identificar causa: desconto duplicado, ICMS excluído, frete não incluído
3. Agregar por CFOP e NCM para encontrar padrão sistêmico
