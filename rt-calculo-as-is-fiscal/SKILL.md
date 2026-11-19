---
name: rt-calculo-as-is-fiscal
description: "Calcula a carga tributária atual (AS IS) a partir de dados SPED (EFD ICMS/IPI + EFD Contribuições). Apresenta SEMPRE por dentro E por fora, decompõe por tributo, valida contra receita bruta (±5%), identifica créditos acumulados. O resultado alimenta o cálculo TO BE e a precificação. Use SEMPRE que o usuário mencionar: carga atual, carga tributária atual, AS IS, quanto paga hoje, calcular tributos atuais, analisar SPED, current tax burden, tax baseline, quanto de imposto pago, apuração atual, tributos sobre receita, decomposição tributária, carga efetiva, effective tax rate, tributos pagos, peso tributário, quanto gasto com imposto, analisar EFD, registros E110 E210 E520 M200 M600, ICMS apuração, PIS COFINS apuração, saldo credor, créditos acumulados, baseline tributário, diagnóstico tributário atual, radiografia fiscal."
---

# Skill rt-calculo-as-is-fiscal

## O que esta skill resolve

Antes de projetar o futuro (TO BE), é preciso saber exatamente quanto a empresa paga hoje. Parece óbvio, mas a maioria erra por:

1. **Apresentar só "por dentro" ou só "por fora"** — distorce a comparação com o novo sistema (que é "por fora")
2. **Ignorar créditos acumulados** — ICMS saldo credor e PIS/COFINS não aproveitados afetam diretamente a transição
3. **Não validar contra receita bruta** — se a conta não fecha, tem dado errado ou benefício fiscal não contabilizado

Esta skill calcula a carga COMPLETA: por dentro E por fora, decomposição por tributo, validação cruzada e identificação de créditos acumulados que serão relevantes na transição.

## Pré-requisito

`rt-classificador-segmento-fiscal` já rodou. Tier e segmento estão definidos.

**Por que este pré-requisito:** o segmento determina a faixa esperada de carga tributária. Sem ele, não há como validar se o resultado está coerente (indústria ≈ 30-40%, serviço ≈ 12-20%, comércio ≈ 8-15%).

## Fontes de dados

### Registros SPED necessários

| Tributo | Fonte | Registro | O que extrair |
|---------|-------|----------|---------------|
| ICMS próprio | EFD ICMS/IPI | E110 | Débitos, créditos, saldo devedor/credor |
| ICMS-ST | EFD ICMS/IPI | E210 | ST retido, ST recuperável |
| IPI | EFD ICMS/IPI | E520 | Débitos, créditos, saldo |
| PIS | EFD Contribuições | M200 | Contribuição devida, créditos descontados |
| COFINS | EFD Contribuições | M600 | Contribuição devida, créditos descontados |
| ISS | DMS ou NFS-e | Apuração municipal | Alíquota × base |

**Por que esses registros específicos:** E110/E210/E520 são os registros de APURAÇÃO (não de detalhe). Trazem o valor consolidado que a empresa efetivamente deve/creditou. M200/M600 idem para PIS/COFINS. Usar registros de detalhe (C100, D100) seria reconstruir a apuração do zero — desnecessário quando o SPED já fez.

## 3 Portas de Entrada

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | Arquivos SPED (EFD ICMS/IPI + EFD Contribuições) em TXT ou dados extraídos em CSV/planilha | Alta | Consultoria formal, dados reais do cliente |
| **Manual** | Preencher: receita bruta + tributos pagos por tipo + créditos acumulados | Média | Reunião rápida, cliente sabe os números de cabeça |
| **Benchmark** | Só CNAE/tier → sistema usa médias do mapa de segmentos | Estimativa | Prospecção, diagnóstico inicial, palestra |

Nenhuma análise trava por falta de dados. Se o dado exato não existe, usar benchmark e sinalizar.

## Fluxo de Trabalho — Por Onde Começar

```
1. Verificar pré-requisito:
   ├── Classificador rodou? → Seguir
   └── Não rodou? → Rodar rt-classificador-segmento-fiscal primeiro

2. Identificar porta de entrada:
   ├── Tem SPED? → Upload: extrair registros E110/E210/E520/M200/M600
   ├── Tem valores consolidados? → Manual: preencher tabela de tributos
   └── Só tem CNAE? → Benchmark: usar médias do segmento

3. Calcular:
   ├── Passo 1: Extrair tributos pagos por tipo
   ├── Passo 2: Calcular carga por dentro E por fora
   ├── Passo 3: Validar contra receita bruta (tolerância ±5%)
   └── Passo 4: Identificar créditos acumulados

4. Se validação falha (fora de ±5%):
   ├── Verificar benefícios fiscais estaduais
   ├── Verificar regime especial (ICMS-ST, monofásico PIS/COFINS)
   ├── Verificar cumulatividade parcial
   └── Se ainda não fecha → alertar "INVESTIGAR"

5. Gerar output padronizado
```

## Processo de cálculo

### Passo 1 — Extrair tributos pagos

Somar 12 meses (preferencialmente). Se menos de 12 meses disponíveis, alertar risco de sazonalidade.

### Passo 2 — Calcular carga por dentro e por fora

**Por dentro (tributo incluído no preço — como funciona hoje):**
```
Carga % por dentro = Tributos Totais / Receita Bruta × 100
```

**Por fora (tributo sobre o preço líquido — como funcionará o IBS/CBS):**
```
Preço Líquido = Receita Bruta − Tributos Totais
Carga % por fora = Tributos Totais / Preço Líquido × 100
```

**Por que apresentar ambos:** o sistema atual cobra "por dentro" (ICMS, PIS, COFINS embutidos no preço). O novo sistema cobra "por fora" (IBS/CBS sobre o preço líquido). Para comparar AS IS vs TO BE de forma justa, precisa ter os dois. Sem isso, a comparação distorce entre 2-5%.

### Passo 3 — Validação cruzada

| Tipo de empresa | Faixa esperada (por dentro) |
|-----------------|----------------------------|
| Indústria Lucro Real | 28-40% |
| Comércio Lucro Real | 8-18% |
| Serviço Lucro Real | 12-22% |
| Lucro Presumido | 10-20% |
| Simples Nacional | 4-19% (conforme faixa DAS) |

Se fora da faixa, investigar:
- Benefício fiscal estadual (ICMS reduzido, crédito presumido)
- Regime especial (ICMS-ST, monofásico PIS/COFINS)
- Cumulatividade (PIS/COFINS cumulativo = 3,65% sem crédito)
- ICMS saldo credor persistente (não gera caixa, mas é tributo "teórico")

Tolerância: ±5% em relação à média do segmento no mapa. Acima = INVESTIGAR.

### Passo 4 — Identificar créditos acumulados

Créditos acumulados são essenciais porque determinam o tratamento na transição:

| Tipo de crédito | Onde encontrar | Tratamento na transição |
|-----------------|----------------|------------------------|
| ICMS saldo credor | E110 campo 12 | 240 parcelas semestrais pós-2033 (VP ≈ 40%) |
| PIS/COFINS não aproveitados | M200/M600 | Compensação com CBS ou ressarcimento |
| IPI créditos | E520 | Compensação com tributos federais |

**Por que créditos acumulados importam:** uma empresa com R$50M de ICMS saldo credor precisa saber que vai receber isso em 240 parcelas (20 anos), com valor presente de ~R$20M. Isso muda a avaliação do impacto da reforma.

## Exemplo completo — Indústria de embalagens plásticas

```
CARGA TRIBUTÁRIA AS IS
======================
Empresa: Klöckner Pentaplast do Brasil
Segmento: 8. Plásticos e Borrachas | Tier: 1 — GANHADOR
Período: jan/2025 a dez/2025 (12 meses)
Receita Bruta: R$ 394.700.000

CARGA TOTAL:
  Por dentro: 34,0% (R$ 134.198.000)
  Por fora:   51,5% (R$ 134.198.000 / R$ 260.502.000)

DECOMPOSIÇÃO:
  ICMS próprio:  R$  55.258.000  (41,2% da carga)
  ICMS-ST:       R$   3.947.000  ( 2,9% da carga)
  IPI:           R$  27.629.000  (20,6% da carga)
  PIS:           R$   6.510.000  ( 4,9% da carga)
  COFINS:        R$  29.979.000  (22,3% da carga)
  ISS:           R$         —    ( 0,0% da carga)
  Outros:        R$  10.875.000  ( 8,1% da carga)

VALIDAÇÃO:
  Carga vs. média do segmento (32-36%): DENTRO
  Discrepância: +2,0% (acima da média, dentro da tolerância)
  Status: OK

CRÉDITOS ATUAIS ACUMULADOS:
  ICMS saldo credor: R$ 12.400.000 (E110)
  PIS/COFINS créditos: R$ 3.200.000 (M200/M600)
  IPI créditos: R$ 890.000 (E520)
  Total acumulado: R$ 16.490.000

NOTA: Saldo credor ICMS de R$12,4M será compensado em 240 parcelas
semestrais pós-2033 (VP estimado a 8% a.a.: ~R$5,0M).
PIS/COFINS pode ser compensado com CBS na transição.
```

### Como ler este exemplo

- **34% por dentro** significa que de cada R$100 de venda, R$34 são tributos
- **51,5% por fora** é o mesmo R$134M dividido pelo preço líquido (R$260,5M) — essa é a base comparável com IBS/CBS
- A **decomposição** mostra que ICMS (41%) e COFINS (22%) são os maiores componentes — juntos, 63% da carga
- Os **créditos acumulados** de R$16,5M vão para o cálculo TO BE como inputs de transição

## Output padronizado

```
CARGA TRIBUTÁRIA AS IS
======================
Empresa: [nome]
Segmento: [id]. [nome] | Tier: [1-4]
Período: [mm/aaaa a mm/aaaa]
Receita Bruta: R$ [valor]

CARGA TOTAL:
  Por dentro: [X]% (R$ [valor])
  Por fora:   [Y]% (R$ [valor])

DECOMPOSIÇÃO:
  ICMS próprio:  R$ [valor]  ([%] da carga)
  ICMS-ST:       R$ [valor]  ([%] da carga)
  IPI:           R$ [valor]  ([%] da carga)
  PIS:           R$ [valor]  ([%] da carga)
  COFINS:        R$ [valor]  ([%] da carga)
  ISS:           R$ [valor]  ([%] da carga)

VALIDAÇÃO:
  Carga vs. média do segmento: [acima/dentro/abaixo]
  Discrepância: [±X%]
  Status: [OK / INVESTIGAR]

CRÉDITOS ATUAIS ACUMULADOS:
  ICMS saldo credor: R$ [valor]
  PIS/COFINS créditos: R$ [valor]
  IPI créditos: R$ [valor]
```

## Regras da skill — e por que cada uma existe

1. **SEMPRE por dentro E por fora** — porque o sistema atual é "por dentro" e o novo é "por fora"; sem ambos, a comparação AS IS vs TO BE distorce entre 2-5%, o que em empresas de R$400M/ano significa R$8-20M de erro
2. **NUNCA pular validação contra receita bruta** — porque se a soma dos tributos não bate com a receita (±5%), tem dado errado, benefício não contabilizado ou regime especial escondido; melhor descobrir agora do que errar a projeção inteira
3. **Se dados incompletos, reportar quais campos faltam** — porque estimar tributos sem dados gera falsa precisão; o benchmark existe para prospecção, não para consultoria formal
4. **Créditos acumulados são essenciais** — porque serão input direto para o TO BE (ICMS saldo credor vira 240 parcelas, PIS/COFINS compensa CBS) e podem representar milhões de reais em valor presente
5. **Período mínimo: 12 meses** — porque sazonalidade distorce; uma indústria pode ter pico de créditos no Q1 e pico de débitos no Q4; 6 meses mostra metade da foto
6. **CFOP antes de fornecedor** — porque a natureza da operação (revenda, insumo, ativo) determina o tratamento tributário antes do fornecedor; agrupar por fornecedor primeiro camufla diferenças de CFOP que geram créditos diferentes
7. **Decomposição por tributo é obrigatória** — porque cada tributo tem tratamento diferente na transição (ICMS some em 2033, PIS/COFINS some em 2027, IBS entra gradual); sem decomposição, não tem como projetar ano a ano
