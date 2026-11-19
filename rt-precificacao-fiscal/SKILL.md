---
name: rt-precificacao-fiscal
description: "Skill de precificação inteligente para a reforma tributária brasileira. Integra Net Zero (ajuste de preço de VENDA para manter margem) + PCP/Preço Economicamente Qualificado (ajuste de preço de COMPRA considerando créditos, ciclo financeiro e split payment) + DRE segregada por tipo de operação. Use SEMPRE que o usuário mencionar: reprecificar, reprecificação, preço de venda, preço de compra, custo aderente, custo meta, PCP, Net Zero, margem bruta, markup, precificação, quanto cobrar, faixa de negociação, DRE por operação, monofasia, monofásico, impacto no preço, reajuste de preço, política de preços, tabela de preços, ou qualquer análise que envolva manter/ajustar margens com a mudança de carga tributária da LC 214/2025 e Decreto 12.955/2026. Também aciona quando o usuário quer saber se um produto fica mais caro ou mais barato com a reforma, ou quando precisa negociar preço com fornecedor com base no impacto tributário."
---

# Skill rt-precificacao-fiscal

## O que esta skill resolve

A reforma tributária muda o preço de tudo — de compra e de venda. A maioria das abordagens calcula só um dos lados. Esta skill calcula os dois de forma integrada:

- **Net Zero** responde: "Qual deve ser o novo preço de VENDA para manter a mesma margem?"
- **PCP** responde: "Qual é o MÁXIMO que posso pagar ao fornecedor sem perder margem?"
- **DRE por Operação** responde: "Qual linha de produto está dando lucro e qual está dando prejuízo?"

Os três juntos dão ao empresário e ao tributarista uma visão completa que nenhum concorrente oferece.

## Pré-requisitos

Esta skill funciona melhor quando as skills anteriores já rodaram:
1. `rt-classificador-segmento-fiscal` → saber o tier e as reduções aplicáveis
2. `rt-calculo-as-is-fiscal` → saber a carga tributária atual
3. `rt-calculo-to-be-fiscal` → saber a carga futura por ano

Se não rodaram, a skill aceita inputs manuais ou benchmarks do mapa de 54 segmentos.

## 3 Portas de Entrada

Toda análise aceita três níveis de precisão:

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | SPED + cadastro ERP (CSV/XML) | Alta | Consultoria formal |
| **Manual** | Preencher campos-chave | Média | Reunião rápida com cliente |
| **Benchmark** | Só CNAE → sistema usa médias do mapa de segmentos | Estimativa | Prospecção / diagnóstico inicial |

Nenhuma análise trava por falta de dados. Se o dado exato não existe, usar estimativa e sinalizar.

## Fontes de consulta

- `.Codex/memory/mapa_aliquotas_transicao.md` — alíquotas por ano, reduções, brakes, cashback
- `.Codex/memory/mapa_segmentos_51.md` — 54 segmentos com tratamento tributário
- `lc_214_integral/DEC_12955_*.md` — regulamento CBS (quando necessário)

---

## Fluxo de Trabalho — Por Onde Começar

```
1. Identificar o tipo de análise necessária:
   ├── Só preço de venda? → Módulo 1 (Net Zero)
   ├── Só preço de compra/fornecedor? → Módulo 2 (PCP)
   ├── Visão completa P&L? → Módulo 3 (DRE por Operação)
   └── Análise completa? → Módulos 1 + 2 + 3 + Consolidado

2. Coletar inputs (usar a porta de entrada disponível)

3. Calcular

4. Gerar output no formato padronizado
```

---

## Módulo 1: Net Zero — Preço de Venda

### A fórmula

```
Preço_TO_BE = Preço_AS_IS × (1 − Alíquota_AS_IS_por_dentro) / (1 − Alíquota_TO_BE_por_dentro)
```

A razão pela qual não é uma subtração simples: a reforma muda tributos "por dentro" (embutidos no preço) para "por fora" (sobre o preço). Subtrair o antigo e somar o novo gera distorção de 2-5% porque as bases são diferentes. A fórmula Net Zero neutraliza essa diferença e garante margem idêntica.

### Tabela de alíquotas TO BE por tipo de atividade

| Atividade | Redução | Alíquota TO BE (ref 26,5%) | Base Legal |
|-----------|---------|--------------------------|-----------|
| Padrão | 0% | 26,5% | Art. 14 LC 214 |
| Profissões intelectuais | 30% | 18,55% | Art. 128 |
| Bares, restaurantes, hotéis | 40% | 15,9% | Art. 129 |
| Operações imobiliárias (venda) | 50% | 13,25% | Art. 130 |
| Saúde, educação, agro | 60% | 10,6% | Art. 131 |
| Operações imobiliárias (locação) | 70% | 7,95% | Art. 132 |
| Cesta básica (Anexo I) | 100% | 0% | Art. 125 |

Para cenário pessimista, substituir 26,5% por 29,5% e recalcular.

### Exemplo completo — Escritório de software

```
Empresa: SoftTech Ltda
Serviço: Desenvolvimento de software customizado
Preço atual: R$ 50.000/mês
Alíquota AS IS (ISS + PIS/COFINS por dentro): ~7,65% (ISS 5% + PIS/COFINS 3,65% cumulativo)
Alíquota TO BE: 26,5% (sem redução — software não tem regime diferenciado)

Preço Net Zero = R$ 50.000 × (1 − 0,0765) / (1 − 0,265)
              = R$ 50.000 × 0,9235 / 0,735
              = R$ 50.000 × 1,2565
              = R$ 62.823

Delta: +R$ 12.823 (+25,6%)

O serviço precisa subir 25,6% para manter a mesma margem.
Mas: o cliente agora tem crédito financeiro pleno sobre esse serviço (antes não tinha).
Para o cliente LR, o custo REAL sobe menos porque ele credita R$16.648 (26,5% de R$62.823).
```

Esse tipo de raciocínio — impacto no vendedor E no comprador — é o que diferencia uma análise superficial de uma análise completa.

### Input necessário

| Campo | Porta Upload | Porta Manual | Porta Benchmark |
|-------|-------------|-------------|----------------|
| NCM/código serviço | EFD registro 0200 | Digitar | Inferir pelo CNAE |
| Preço de venda atual | Tabela do ERP | Informar | Média do setor |
| Alíquota AS IS | Calcular do SPED | Informar | Benchmark: indústria 34%, serviço 15%, comércio 12% |
| Redução TO BE aplicável | Classificar NCM nos Anexos LC 214 | Consultar mapa segmentos | Automático pelo tier |
| Ano-alvo | — | Definir (2027/2029/2033) | 2033 default |

### Output

```
REPRECIFICAÇÃO NET ZERO
=======================
Produto/Serviço: [nome]
NCM: [código]

Preço AS IS: R$ [valor]
Alíquota AS IS (por dentro): [X]%

Alíquota TO BE: [Y]% (redução [Z]% — Art. [N] LC 214)
Equivalente por dentro: [W]%

Preço Net Zero: R$ [valor]
Delta: [±R$] ([±%])
Classificação: [AUMENTA / REDUZ / NEUTRO]

Nota para o cliente comprador:
  Se Lucro Real → crédito de R$ [valor] (custo líquido = R$ [valor])
  Se Simples s/ opção → sem crédito (custo total = R$ [valor])
```

---

## Módulo 2: PCP — Preço de Compra

O PCP (Preço Economicamente Qualificado) é o custo REAL de aquisição, ajustado por todos os fatores que a reforma introduce. O conceito é do framework de cobertura econômica — tributo agora é caixa, não é só contabilidade.

### 5 Pilares da Cobertura Econômica

| Pilar | O que cobre | Por que importa na reforma |
|-------|------------|---------------------------|
| 1. Cobertura econômica | Float do split payment, custo logístico, devoluções | Split payment retém dinheiro ANTES de chegar na conta |
| 2. Rentabilidade | Margem bruta mínima | Se a margem encolhe, o negócio inviabiliza |
| 3. Competitividade | Elasticidade de preço do mercado | Se subir demais, perde cliente |
| 4. Liquidez | Ciclo financeiro (compra → venda → crédito disponível) | Crédito em 60 dias ≠ crédito na competência |
| 5. Conformidade | Regime do fornecedor, CFOP, documentação | Fornecedor irregular = crédito glosado |

### Fórmulas

**Custo Aderente** — o MÁXIMO aceitável para manter a margem:
```
Delta_tributário = Alíquota_AS_IS_embutida − Alíquota_TO_BE
Fator_PCP = (1 − Margem_bruta) + Delta_tributário
Custo_Aderente = Preço_venda × Fator_PCP
```

**Custo Meta** — o preço IDEAL de compra:
```
Custo_Meta = Preço_venda × (1 − Margem_bruta)
```

**Faixa de Negociação:**
```
Faixa = Custo_Aderente − Custo_Meta
```

A faixa é o espaço de negociação com o fornecedor. Se o preço atual está acima do Custo Aderente, precisa negociar ou trocar.

### 3 Ajustes obrigatórios sobre o PCP base

**Ajuste 1 — Split Payment (Decreto 12.955, Arts. 579-581):**
```
Float_perdido = Faturamento × Alíquota_efetiva × (% Pix + % Boleto)
Custo_split_por_produto = (Float_perdido × Custo_capital / 12) / Qtd_produtos
```
O split payment retém automaticamente o tributo no momento do pagamento via Pix ou boleto (cartões vêm depois). Esse float perdido é custo real que precisa entrar no PCP.

**Ajuste 2 — Ciclo Financeiro:**
```
Custo_ciclo = Preço_compra × Taxa_juros_mensal × (Dias_até_crédito / 30)
```
Se paga o fornecedor em 60 dias mas vende em 27, o crédito não está disponível na competência de apuração. Isso custa dinheiro.

**Ajuste 3 — Regime do Fornecedor:**

| Regime | Crédito CBS gerado | Perda para o comprador |
|--------|-------------------|----------------------|
| Lucro Real / Presumido | 100% (alíquota plena) | Zero |
| Simples c/ opção regular | 100% | Zero |
| Simples s/ opção | 0,61% a 3,40% (conforme faixa DAS) | Alto — perda de até 25,9pp |
| MEI | ~1% | Muito alto |
| Pessoa Física | 0% | Crítico — 100% de perda |

```
Crédito_perdido = Volume_compra × (Alíquota_plena − Crédito_DAS_fornecedor)
```

Diferença crucial: alíquota zero (cesta básica) mantém créditos do comprador (Art. 47§7 Decreto). Isenção anula créditos (Art. 52). Não confundir.

### Exemplo completo — Supermercado comprando condicionador monofásico

```
Produto: Condicionador Dove 250g
NCM: 33059000 (perfumaria — hoje monofásico)
Preço compra atual: R$ 19,99
Fornecedor: Atacadista Lucro Real, prazo 21 dias
Ciclo econômico: 27 dias (compra → venda)
Margem bruta da seção: 35%
Preço de venda: R$ 26,99

AS IS: PIS/COFINS monofásico → 12,5% embutido na indústria, 0% no varejo
TO BE: CBS em cada etapa → ~9,3% CBS (estimativa) + 0,1% IBS

Delta tributário = 12,5% − 9,4% = 3,1%
Fator PCP = (1 − 0,35) + 0,031 = 0,681
Custo Aderente = R$ 26,99 × 0,681 = R$ 18,38
Custo Meta = R$ 26,99 × 0,65 = R$ 17,54

Faixa de negociação: R$ 18,38 − R$ 17,54 = R$ 0,84

Preço atual (R$ 19,99) > Custo Aderente (R$ 18,38)
→ NEGOCIAR com fornecedor. Precisa reduzir R$ 1,61 (−8,1%).

Argumento para negociação:
"Antes, 12,5% de PIS/COFINS estava embutido no seu preço.
 Agora, com CBS por etapa, esse custo cai.
 Precisamos que o preço reflita essa redução."
```

### Output PCP

```
PCP — PREÇO ECONOMICAMENTE QUALIFICADO
=======================================
Produto: [nome]
Fornecedor: [nome] | Regime: [LR/LP/SN/MEI/PF]
CFOP: [código]

CUSTO ATUAL: R$ [valor]
  Tributo embutido AS IS: [X]% = R$ [valor]
  Tributo TO BE (CBS+IBS): [Y]% = R$ [valor]
  Delta tributário: [±Z]% = R$ [valor]

CUSTO ADERENTE: R$ [valor] (máximo para manter margem de [X]%)
CUSTO META: R$ [valor] (ideal)
FAIXA DE NEGOCIAÇÃO: R$ [diferença] ([%])

AJUSTES APLICADOS:
  Split payment (Pix+boleto): +R$ [valor]/unidade
  Ciclo financeiro ([X] dias): +R$ [valor]/unidade
  Crédito indisponível (regime [X]): +R$ [valor]/unidade

CUSTO TOTAL AJUSTADO: R$ [valor]
MARGEM RESULTANTE: [X]%

DECISÃO:
  Preço atual [DENTRO / ACIMA / ABAIXO] da faixa
  Recomendação: [MANTER / NEGOCIAR redução de R$X / SUBSTITUIR]
```

---

## Módulo 3: DRE por Operação

### Por que segregar

Uma empresa que vende produtos com alíquota cheia (26,5%), redução 60% (10,6%) e cesta básica (0%) na mesma DRE camufla qual operação sustenta o negócio e qual está destruindo margem. Com a reforma, essa camuflagem pode custar milhões porque as margens mudam em direções opostas dependendo do regime.

### Segregar por tipo de operação

| Tipo | Alíquota TO BE | DRE separada |
|------|---------------|-------------|
| Tributada integralmente | 26,5% | DRE 1 |
| Redução 30% | 18,55% | DRE 2 |
| Redução 40% | 15,9% | DRE 3 |
| Redução 60% | 10,6% | DRE 4 |
| Alíquota zero (com crédito) | 0% | DRE 5 |
| Isenta/imune (sem crédito) | 0% | DRE 6 |

### 3 Margens — cada uma para um stakeholder

| Margem | Cálculo | Quem usa | O que revela |
|--------|---------|----------|-------------|
| **Econômica** | (Receita líquida − Custos) / Receita | COO / Operações | Rentabilidade operacional (EBITDA) |
| **Financeira** | Econômica − split payment − ciclo financeiro | CFO / Tesouraria | Caixa efetivamente disponível |
| **Comercial** | Preço final / Preço concorrente | Comercial / Vendas | Posição competitiva no mercado |

### Output DRE

```
DRE POR OPERAÇÃO — [TIPO: ex. "Tributada Integralmente"]
=========================================================
                           AS IS        TO BE (2033)   DELTA
Receita Bruta              R$ [X]       R$ [X]         —
(-) Tributos s/ Receita    R$ [X] (X%)  R$ [X] (X%)    ±R$
(=) Receita Líquida        R$ [X]       R$ [X]         ±R$
(-) Custos Diretos         R$ [X]       R$ [X]         ±R$
   créditos recuperados    R$ [X]       R$ [X]         ±R$
(=) MARGEM ECONÔMICA       R$ [X] (X%)  R$ [X] (X%)    ±R$
(-) Custo Split Payment    R$ 0         R$ [X]         ±R$
(-) Custo Ciclo Financeiro R$ [X]       R$ [X]         ±R$
(=) MARGEM FINANCEIRA      R$ [X] (X%)  R$ [X] (X%)    ±R$
(-) Despesas Operacionais  R$ [X]       R$ [X]         ±R$
(=) RESULTADO OPERACIONAL  R$ [X] (X%)  R$ [X] (X%)    ±R$
```

---

## Caso Especial: Monofasia

Produtos hoje monofásicos (perfumaria, higiene, farmacêuticos — Lei 10.147/2000) são o caso mais contraintuitivo da reforma. O varejista "não paga" PIS/COFINS hoje, mas o tributo está embutido no preço de compra. Com a reforma, esse custo embutido pode cair.

```
Custo_embutido_AS_IS = Preço_compra × 12,5% (monofásico)
CBS_TO_BE = Preço_compra × Alíquota_CBS (~9,3%)
Delta = 12,5% − 9,4% = +3,1% (FAVORÁVEL)
```

Se o delta é positivo, o varejista pode GANHAR — desde que negocie a redução com o fornecedor. Se não negociar, o fornecedor fica com o ganho e o varejista paga CBS na saída sem ter reduzido o preço na entrada.

A monofasia é o caso onde o PCP + negociação é mais crítico do que o Net Zero.

## Caso Especial: Imposto Seletivo

Produtos sujeitos ao IS (bebidas alcoólicas, tabaco, veículos, bens minerais — Anexo XVII LC 214) têm uma camada adicional. O IS integra a base de cálculo da CBS e do IBS (Art. 417 LC 214). Isso significa que o PCP desses produtos precisa incluir o IS na base antes de calcular CBS/IBS.

```
Base_CBS = Preço + IS
CBS = Base_CBS × Alíquota_CBS
```

Sinalizar com flag "IS APLICÁVEL" quando NCM está no Anexo XVII.

## Regras da skill — e por que cada uma existe

1. **Net Zero E PCP juntos** — porque ajustar só o preço de venda sem saber o preço de compra (ou vice-versa) dá uma visão incompleta que leva a decisões erradas
2. **CFOP antes de fornecedor** — porque a natureza da operação (revenda, insumo, ativo) determina o tratamento de crédito antes do regime do fornecedor importar
3. **3 margens, nunca só margem bruta** — porque margem bruta ignora o custo do split payment e do ciclo financeiro, que são custos REAIS de caixa na reforma
4. **DRE por operação** — porque consolidar operações com alíquotas diferentes (26,5% + 0%) camufla qual operação está dando prejuízo
5. **Split payment no PCP** — porque o float perdido é custo real que nenhuma planilha convencional inclui
6. **Ano a ano** — porque o preço muda em 2027 (CBS plena), 2029 (ICMS começa a cair), 2033 (sistema pleno). Não é preço único.
7. **Monofasia ≠ mais caro** — porque o cálculo mostra que pode ser MAIS BARATO se negociar com fornecedor. Calcular antes de concluir.
8. **Ciclo financeiro importa** — porque crédito em 60 dias custa dinheiro (taxa × prazo) e esse custo precisa entrar no PCP
9. **Custo aderente vai para a mesa** — porque o número não é exercício teórico, é argumento de negociação com fornecedor
10. **Alíquota zero ≠ isento** — porque zero mantém créditos (Art. 47§7 Decreto 12.955) e isento anula (Art. 52). Essa diferença pode valer milhões para empresas da cesta básica
