---
name: rt-analise-capital-giro-fiscal
description: "Calcula o impacto do split payment (retenção automática de IBS/CBS) sobre o capital de giro da empresa. O insight mais esquecido da reforma -- empresas que olham só alíquota perdem o quadro completo. Use SEMPRE que o usuário mencionar: capital de giro, split payment, fluxo de caixa, impacto financeiro, float, liquidação financeira, retenção na fonte, retenção automática, dinheiro retido, caixa da empresa, necessidade de capital, descasamento de caixa, custo financeiro da reforma, float perdido, impacto no caixa, NCG, necessidade de giro, Pix retenção, boleto retenção, cartão retenção, Decreto 12.955, Art. 471-D, tolerância split payment, penalidade split payment, quanto vou perder de caixa, quanto fica retido, como financiar o split payment, meu caixa aguenta, preciso de capital extra, vou precisar de empréstimo."
---

# Skill rt-analise-capital-giro-fiscal

## O que esta skill resolve

O split payment muda QUANDO a empresa paga tributo -- não apenas QUANTO. Antes da reforma, a empresa recebia 100% do valor da venda e recolhia tributos 30-60 dias depois. Com o split payment, o banco retém IBS+CBS no ATO da liquidação financeira. Esse "float perdido" consome capital de giro e pode inviabilizar operações de empresas com margem apertada.

**Por que isso importa:** Uma empresa com R$30M/mês de faturamento pode perder R$8M/mês de float -- o equivalente a vários meses de lucro líquido. Quem não se preparar vai buscar crédito emergencial a custo alto ou enfrentar inadimplência.

## Pré-requisitos

Esta skill funciona melhor quando as skills anteriores já rodaram:
1. `rt-classificador-segmento-fiscal` -- saber o tier e as reduções aplicáveis
2. `rt-calculo-to-be-fiscal` -- alíquotas projetadas disponíveis

Se não rodaram, a skill aceita inputs manuais ou benchmarks do mapa de 54 segmentos.

## 3 Portas de Entrada

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | SPED + ERP (faturamento por meio de pagamento, prazos reais) | Alta | Consultoria formal |
| **Manual** | Faturamento mensal, alíquota efetiva, prazo médio, custo de capital | Média | Reunião rápida com cliente |
| **Benchmark** | Só CNAE -- sistema estima faturamento típico e prazos médios do setor | Estimativa | Prospecção / diagnóstico inicial |

Nenhuma análise trava por falta de dados. Se o dado exato não existe, usar estimativa e sinalizar.

## Fluxo de Trabalho -- Por Onde Começar

```
1. Identificar dados disponíveis:
   ├── Tem SPED/ERP? --> Porta Upload
   ├── Tem dados básicos? --> Porta Manual
   └── Só tem CNAE? --> Porta Benchmark

2. Segmentar faturamento por meio de pagamento:
   ├── Pix + boleto --> Impacto desde 01/2027 (Fase 1)
   └── Cartão crédito/débito --> Impacto posterior (Fase 2, TBD)

3. Calcular para cada fase e ano (2027-2033)

4. Gerar output com 5 ações mitigatórias

5. Contextualizar: "R$ X equivale a Y meses de lucro líquido"
```

## Contexto: Split Payment (Art. 471-D LC 227)

### Como funciona

A partir de 01/01/2027, bancos e processadoras retêm automaticamente IBS + CBS no momento da liquidação financeira:

- **Empresa vende R$ 100** --> banco retém R$ 26,50 na hora
- **Antes:** empresa recebia R$ 100, pagava tributo em 30-60 dias
- **Depois:** empresa recebe R$ 73,50 imediatamente
- **Float perdido:** 30-60 dias x faturamento x alíquota

**Por que existe o split payment:** O governo quer eliminar inadimplência tributária e reduzir sonegação. A retenção na fonte garante arrecadação em tempo real. Para o Fisco, é eficiência. Para a empresa, é perda de capital de giro.

### Faseamento (Decreto 12.955/2026)

| Fase | Meios de Pagamento | Quem sente primeiro |
|------|-------------------|-------------------|
| 1a (01/2027) | Pix + boleto | Empresas B2C com vendas em Pix |
| 2a (TBD) | Cartões crédito/débito | Varejo e e-commerce |

**Implicação:** Segmentar faturamento por meio de pagamento. Empresas com >60% Pix/boleto sentem impacto integral desde 2027. Empresas com >60% cartão têm janela adicional.

### Tolerâncias (Art. 579 par. 3o Decreto)

| Período | Tolerância Máxima | Mínima |
|---------|------------------|--------|
| 2027-2028 (24 meses) | 1% das transações | 0,01% |
| 2029+ | 0,5% das transações | 0,01% |

**Por que tolerância existe:** O sistema é novo e haverá erros operacionais. A tolerância dá margem para adaptação, mas é DECRESCENTE -- o regulador espera que erros diminuam.

### Penalidades (Art. 579-580 Decreto)

| Infração | Penalidade | Por que é grave |
|----------|-----------|-----------------|
| Segregação incorreta | 0,1 UPF/transação | Acumula rápido em alto volume |
| Atraso no recolhimento | 3%/mês + SELIC composta + 1% no mês | Custo financeiro exponencial |
| Atraso no reporte | 0,001 UPF/transação/dia | Multa contínua |
| Reincidência (10%+ em 2 meses/12) | Suspensão --> cassação de licença | Risco operacional total |

### Excludente de Responsabilidade

Operador de pagamento NÃO é responsável se o erro foi causado por dados incorretos do fornecedor (Art. 579 par. 1o). Isso significa: a responsabilidade recai sobre a empresa que emitiu a NF-e com dados errados.

## Input esperado

| Campo | Upload | Manual | Benchmark |
|-------|--------|--------|-----------|
| Faturamento mensal (R$) | ERP/SPED | Informar | Médio do setor |
| % por meio de pagamento | ERP | Informar | 50/30/20 (Pix/cartão/boleto) |
| Alíquota CBS+IBS efetiva | Calcular do to_be | Informar | Usar alíquota do tier |
| Prazo médio pgto tributos atual (dias) | Apuração fiscal | Informar | 45 dias default |
| Prazo médio recebimento (dias) | ERP | Informar | 30 dias default |
| Custo de capital (% a.a.) | Tesouraria | Informar | CDI + 3% default |
| Lucro líquido mensal (R$) | DRE | Informar | 5% do faturamento |

## Processo de Cálculo

### Passo 1 -- Float perdido

```
Float_mensal = Faturamento × Alíquota_efetiva × (Prazo_pagamento_atual / 30)
Float_anual = Float_mensal × 12
```

**Por que dividir por 30:** O float é proporcional ao tempo que a empresa USAVA esse dinheiro antes de pagar o tributo. Se pagava em 45 dias, tinha 1,5 mês de uso.

### Passo 2 -- Custo financeiro do float perdido

```
Custo_float = Float_anual × Custo_capital
```

**Por que calcular custo:** Float perdido = necessidade de capital externo. Capital externo tem custo (CDI + spread). Esse custo impacta diretamente a DRE.

### Passo 3 -- Necessidade adicional de capital de giro (NCG)

```
NCG_adicional = Float_mensal × 1,10 (margem de segurança 10%)
```

**Por que 10% de margem:** Sazonalidade, atrasos de clientes e variações cambiais podem ampliar a necessidade. Melhor sobrar do que faltar.

### Passo 4 -- Impacto na DRE

```
Impacto_DRE = Custo_float / Receita_Bruta_anual × 100
```

### Passo 5 -- Contextualização

```
Meses_lucro_equivalente = Float_anual / Lucro_líquido_mensal
```

### Passo 6 -- Cenário progressivo (2027-2033)

Calcular para cada ano da transição, pois a alíquota IBS muda:

| Ano | % IBS Ativo | Alíquota Efetiva Estimada | Float Perdido | Custo Financeiro |
|-----|------------|--------------------------|---------------|-----------------|
| 2027 | 0,1% (teste) | ~0,1% + CBS | R$ | R$ |
| 2028 | 0,1% (teste) | ~0,1% + CBS | R$ | R$ |
| 2029 | 10% | ~2% + CBS | R$ | R$ |
| 2030 | 20% | ~4% + CBS | R$ | R$ |
| 2031 | 30% | ~6% + CBS | R$ | R$ |
| 2032 | 40% | ~8% + CBS | R$ | R$ |
| 2033 | 100% | ~20% + CBS = plena | R$ | R$ |

## Exemplo Completo -- Klockner Pentaplast

```
ANALISE DE CAPITAL DE GIRO -- SPLIT PAYMENT
===========================================
Empresa: Klockner Pentaplast do Brasil
Segmento: 8. Embalagens plásticas | Tier: 2

PARAMETROS:
  Faturamento mensal: R$ 32.900.000
  Alíquota CBS+IBS efetiva (2033): 26,5%
  Prazo médio pagamento tributos (atual): 45 dias
  Custo de capital: 14,75% a.a. (CDI 11,75% + spread 3%)

CALCULO:
  Float mensal = R$ 32.900.000 × 26,5% × (45/30)
               = R$ 32.900.000 × 0,265 × 1,5
               = R$ 13.077.750

  Float anual = R$ 13.077.750 × 12 = R$ 156.933.000

  Custo financeiro anual = R$ 156.933.000 × 14,75%
                         = R$ 23.147.618

  NCG adicional = R$ 13.077.750 × 1,10 = R$ 14.385.525

  Impacto DRE = R$ 23.147.618 / R$ 394.800.000 = 5,86% da receita

CONTEXTUALIZACAO:
  Lucro líquido estimado: R$ 1.645.000/mês (margem 5%)
  Float anual equivale a 95,4 meses (7,9 anos) de lucro líquido

PROGRESSAO 2027-2033:
  | Ano  | Alíq. Efetiva | Float Mensal    | Custo Fin. Anual |
  | 2027 | 1,1%          | R$ 543.450      | R$ 962.258       |
  | 2028 | 1,1%          | R$ 543.450      | R$ 962.258       |
  | 2029 | 11,0%         | R$ 5.428.500    | R$ 9.608.370     |
  | 2030 | 13,0%         | R$ 6.415.500    | R$ 11.354.718    |
  | 2031 | 15,0%         | R$ 7.402.500    | R$ 13.101.225    |
  | 2032 | 17,0%         | R$ 8.389.500    | R$ 14.845.095    |
  | 2033 | 26,5%         | R$ 13.077.750   | R$ 23.147.618    |

ACOES MITIGATORIAS:
  1. Antecipar recebíveis (factoring/FIDC) para compensar float
  2. Renegociar prazos com fornecedores (de 30 para 60 dias)
  3. Revisar política de estoque -- reduzir cash-to-cash cycle
  4. Contratar linhas de crédito pré-aprovadas (antes da demanda)
  5. Avaliar securitização de recebíveis para melhorar spread

ALERTA: Para Klockner com faturamento R$ 32,9M/mês,
o impacto anual no capital de giro chega a R$ 156,9M em 2033.
Isto representa 95 meses de lucro líquido.
Preparação DEVE começar em 2026.
```

## Output padronizado

Seguir o formato do exemplo acima, sempre com:
1. Parâmetros usados
2. Cálculo explícito (mostrar a conta)
3. Contextualização em meses de lucro
4. Tabela progressiva 2027-2033
5. Exatamente 5 ações mitigatórias
6. Alerta final com valores absolutos

## Regras invioláveis

1. **NUNCA omitir análise de capital de giro** -- split payment é game-changer. Capital de giro não é opcional.
2. **SEMPRE calcular em reais** além de percentual -- R$ move decisão, % não
3. **Contextualizar** -- "R$ X equivale a Y meses de lucro líquido"
4. **Progressivo** -- impacto cresce ano a ano com a alíquota. SEMPRE mostrar 2027-2033
5. **5 ações mitigatórias** são obrigatórias no output -- nunca menos
6. **Segmentar por meio de pagamento** -- Pix/boleto impacta antes de cartão
7. **Incluir penalidades** -- cliente precisa saber o risco de não se adaptar
8. **NUNCA usar só benchmark quando tem dado real** -- se o cliente deu o faturamento, usar o faturamento

## Fontes de consulta

- `.Codex/memory/mapa_aliquotas_transicao.md` -- alíquotas por ano
- `.Codex/memory/mapa_segmentos_51.md` -- benchmarks por segmento
- LC 214/2025 Art. 471-D (split payment)
- Decreto 12.955/2026 Arts. 579-580 (tolerâncias e penalidades)
