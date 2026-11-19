---
name: rt-analise-fornecedores-fiscal
description: "Analisa impacto da cadeia de fornecedores na reforma tributária -- identifica fornecedores por regime, calcula perda de crédito e recomenda ações. A cadeia de suprimentos define se a empresa GANHA ou PERDE com a reforma. Use SEMPRE que o usuário mencionar: fornecedores, cadeia de fornecedores, Simples Nacional, crédito fornecedor, supplier analysis, perda de crédito, crédito parcial, fornecedor MEI, fornecedor pessoa física, fornecedor PF, risco de fornecedor, cadeia de suprimentos, supply chain tributária, DAS crédito, opção regime regular, Resolução CGSN 186, prazo setembro 2026, janela de opção, negociar com fornecedor, trocar fornecedor, fornecedor gera crédito, fornecedor não gera crédito, meus fornecedores SN, quantos fornecedores Simples, impacto fornecedor na carga, CFOP fornecedor, classificar fornecedores, mapear fornecedores, comunicar fornecedores, carta para fornecedor, template fornecedor, break-even fornecedor SN."
---

# Skill rt-analise-fornecedores-fiscal

## O que esta skill resolve

No novo sistema IBS/CBS, crédito tributário é FINANCEIRO e PLENO -- mas só se o fornecedor estiver no regime certo. Fornecedores no Simples Nacional sem opção pelo regime regular geram crédito limitado (apenas o que recolhem via DAS, entre 0,61% e 3,40%). A diferença entre 26,5% e 3,40% é crédito que a empresa compradora PERDE.

**Por que isso importa:** Uma empresa com 75% dos fornecedores no Simples Nacional pode perder R$48M/ano em créditos. Identificar, priorizar e agir sobre esses fornecedores ANTES de setembro/2026 (prazo da Resolução CGSN 186/2026) é a diferença entre ganhar e perder com a reforma.

## Pré-requisitos

Esta skill funciona melhor quando as skills anteriores já rodaram:
1. `rt-classificador-segmento-fiscal` -- saber o tier e tratamento
2. `rt-calculo-to-be-fiscal` -- alíquotas projetadas disponíveis

Se não rodaram, a skill aceita inputs manuais ou benchmarks.

## 3 Portas de Entrada

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | Cadastro de fornecedores ERP + SPED (entradas por CFOP/CNPJ) | Alta | Consultoria formal |
| **Manual** | Lista dos top 20 fornecedores com regime e volume | Média | Reunião rápida |
| **Benchmark** | Só CNAE/setor -- sistema usa distribuição típica de regimes | Estimativa | Prospecção inicial |

Nenhuma análise trava por falta de dados. Se o dado exato não existe, usar estimativa e sinalizar.

## Fluxo de Trabalho -- Por Onde Começar

```
1. Identificar dados disponíveis:
   ├── Tem cadastro ERP/SPED? --> Porta Upload (análise completa)
   ├── Conhece os principais fornecedores? --> Porta Manual (top 20)
   └── Só sabe o setor? --> Porta Benchmark (estimativa)

2. REGRA CRITICA: Segregar por CFOP PRIMEIRO
   ├── Agrupar entradas por CFOP (natureza da operação)
   ├── DEPOIS classificar fornecedores dentro de cada CFOP
   └── Por que: mesmo fornecedor pode ter CFOPs diferentes com tratamentos diferentes

3. Classificar cada fornecedor por regime tributário

4. Calcular perda de crédito por fornecedor

5. Priorizar por volume de impacto (maior --> menor)

6. Gerar recomendações + templates de comunicação

7. Verificar prazo: setembro/2026 é deadline para opção SN
```

## Contexto: Por que fornecedores importam

### Regime e crédito gerado

| Regime | Crédito Gerado | Alíquota Creditável | Impacto | Por que |
|--------|---------------|--------------------| --------|---------|
| Lucro Real (LR) | 100% pleno | 26,5% | Neutro | Apura IBS/CBS integralmente |
| Lucro Presumido (LP) | 100% pleno | 26,5% | Neutro | No novo sistema, LP gera crédito pleno |
| SN COM opção | 100% pleno | 26,5% | Neutro | Optou por apurar CBS/IBS separado do DAS |
| SN SEM opção | Parcial (DAS) | 0,61% a 3,40% | Negativo | Só gera crédito do que recolhe via DAS |
| MEI | Mínimo | ~1% | Muito negativo | Valor fixo mensal, quase nada de crédito |
| Pessoa Física (PF) | Zero | 0% | Crítico | Não é contribuinte de IBS/CBS |

### A fórmula da perda

```
Credito_perdido = Volume_compra × (Aliquota_plena - Credito_DAS)
```

**Por que essa fórmula:** No regime atual, fornecedor SN não gera crédito de PIS/COFINS para o comprador (exceto casos específicos). No novo sistema, ele gera crédito parcial (o que paga via DAS). A perda é a diferença entre o crédito pleno que um fornecedor LR geraria e o crédito parcial do SN.

### Faixas de crédito DAS por faixa de receita do Simples

| Faixa SN | Receita Bruta 12 meses | % ICMS no DAS | % Aprox. Creditável |
|----------|----------------------|---------------|-------------------|
| 1a | Até R$ 180k | 1,25% | ~0,61% |
| 2a | Até R$ 360k | 1,86% | ~0,91% |
| 3a | Até R$ 720k | 2,33% | ~1,14% |
| 4a | Até R$ 1,8M | 2,56% | ~1,25% |
| 5a | Até R$ 3,6M | 2,82% | ~1,38% |
| 6a | Até R$ 4,8M | 3,40% | ~1,66% |

**Na melhor hipótese, o SN gera ~3,40% vs 26,5% pleno = 23,1% de diferença.**

### Prazo crítico: Setembro 2026

Resolução CGSN 186/2026 estabelece que fornecedores SN podem optar pelo regime regular de CBS/IBS até **setembro de 2026**. Depois disso, só na próxima janela (janeiro ou junho do ano seguinte).

**Por que é urgente:** Se a empresa não comunicar seus fornecedores SN AGORA, eles podem perder a janela e ficar mais um ano gerando crédito parcial. O custo de cada mês de atraso = volume mensal de compras x diferença de alíquota.

## Processo de Análise

### Passo 1 -- Segregar por CFOP (REGRA DO PROJETO)

**CFOP antes de fornecedor. SEMPRE.**

Agrupar todas as entradas por CFOP antes de qualquer classificação por nome de fornecedor. Isso porque:
- Mesmo fornecedor pode ter operações com CFOPs diferentes
- Tratamento tributário depende da NATUREZA da operação, não só do regime do fornecedor
- Análise por fornecedor sem segregar CFOP gera distorção

CFOPs mais relevantes:
- 1.102 / 2.102 -- Compra para comercialização
- 1.101 / 2.101 -- Compra para industrialização
- 1.126 / 2.126 -- Compra para ativo imobilizado
- 1.556 / 2.556 -- Compra de material de uso e consumo
- 1.933 / 2.933 -- Aquisição de serviços

### Passo 2 -- Classificar fornecedores por regime

Para cada fornecedor dentro de cada CFOP, classificar:
- LR / LP / SN com opção / SN sem opção / MEI / PF
- Se regime não informado: PEDIR ao usuário. Nunca assumir.

### Passo 3 -- Calcular perda de crédito

Para cada fornecedor SN sem opção, MEI ou PF:
```
Credito_perdido = Volume_compra × (26,5% - Credito_efetivo_regime)
```

### Passo 4 -- Priorizar por impacto

Ordenar fornecedores por volume de crédito perdido (maior para menor). Focar no top 10.

### Passo 5 -- Calcular cenários

- **Cenário otimista:** TODOS SN optam pelo regime regular
- **Cenário realista:** TOP 5 SN optam
- **Cenário pessimista:** NENHUM opta

### Passo 6 -- Gerar recomendações e templates

Para cada fornecedor no top 10:
1. Negociar opção pelo regime regular (template de comunicação)
2. Se recusar: calcular break-even -- a que desconto o SN compensa?
3. Se break-even inviável: avaliar fornecedor alternativo no regime regular

### Break-even: quando o SN compensa

```
Desconto_necessario = (Aliquota_plena - Credito_DAS) / (1 - Credito_DAS)
```

Se fornecedor SN cobra R$100 e gera 3,4% de crédito:
- Fornecedor LR equivalente geraria 26,5% de crédito
- Diferença = 23,1% = R$23,10 por R$100
- SN só compensa se cobrar R$76,90 ou menos (desconto de 23,1%)

## Exemplo Completo -- Klockner Pentaplast

```
ANALISE DE FORNECEDORES -- IMPACTO NA CADEIA
============================================
Empresa: Klockner Pentaplast do Brasil
Segmento: 8. Embalagens plásticas | Tier: 2
Total de fornecedores analisados: 63.909

POR CFOP (SEGREGACAO PRIMARIA):
  CFOP 1.101 (industrialização): 41.540 fornecedores -- R$ 196M/ano
  CFOP 1.102 (comercialização):  12.782 fornecedores -- R$ 58M/ano
  CFOP 1.126 (ativo imobilizado): 3.195 fornecedores -- R$ 24M/ano
  CFOP 1.556 (uso e consumo):     4.473 fornecedores -- R$ 12M/ano
  CFOP 1.933 (serviços):          1.919 fornecedores -- R$ 8M/ano

DISTRIBUICAO POR REGIME (consolidado):
  Lucro Real:       9.586 fornecedores (15%) -- R$ 178M (60%)
  Lucro Presumido:  5.113 fornecedores (8%)  -- R$ 42M (14%)
  Simples c/ opção: 1.278 fornecedores (2%)  -- R$ 6M (2%)
  Simples s/ opção: 44.935 fornecedores (70%) -- R$ 62M (21%)
  MEI/PF:           2.997 fornecedores (5%)  -- R$ 10M (3%)

PERDA TOTAL DE CREDITO:
  Fornecedores SN s/ opção: R$ 62M × (26,5% - 2,5% média) = R$ 14,88M/ano
  Fornecedores MEI/PF:      R$ 10M × (26,5% - 0,5% média) = R$ 2,60M/ano
  TOTAL: R$ 17,48M/ano em créditos perdidos

  Projeção acumulada 2027-2033 (crescente com alíquota):
  Total estimado: R$ 48M em créditos perdidos no período

TOP 10 FORNECEDORES POR IMPACTO:

| #  | Fornecedor        | CFOP  | Regime | Volume/ano | Créd. Perdido | Ação            |
|----|-------------------|-------|--------|-----------|---------------|-----------------|
| 1  | Resinas Brasil    | 1.101 | SN     | R$ 8,2M   | R$ 1,97M      | Negociar opção  |
| 2  | Pigmentos SP      | 1.101 | SN     | R$ 5,1M   | R$ 1,22M      | Negociar opção  |
| 3  | Aditivos Ltda     | 1.101 | SN     | R$ 4,3M   | R$ 1,03M      | Negociar opção  |
| 4  | Transportes XYZ   | 1.933 | MEI    | R$ 3,8M   | R$ 0,99M      | Substituir      |
| 5  | Embalagens Sec.   | 1.102 | SN     | R$ 3,2M   | R$ 0,77M      | Negociar opção  |
| 6  | Manutenção Ind.   | 1.933 | PF     | R$ 2,9M   | R$ 0,77M      | Formalizar/subst.|
| 7  | Químicos ABC      | 1.101 | SN     | R$ 2,5M   | R$ 0,60M      | Negociar opção  |
| 8  | Ferramentas MG    | 1.556 | SN     | R$ 1,8M   | R$ 0,43M      | Avaliar          |
| 9  | Limpeza Ind.      | 1.556 | MEI    | R$ 1,2M   | R$ 0,31M      | Substituir      |
| 10 | Etiquetas PR      | 1.102 | SN     | R$ 1,1M   | R$ 0,26M      | Negociar opção  |

CENARIOS:
  Se TODOS SN optarem: economia de R$ 14,88M/ano
  Se TOP 5 SN optarem: economia de R$ 5,99M/ano
  Se NENHUM optar: custo adicional de R$ 17,48M/ano

RECOMENDACAO:
  URGENTE: Comunicar TOP 20 fornecedores SN ANTES de setembro/2026
  (prazo Resolução CGSN 186/2026 para opção pelo regime regular)
```

## Template de Comunicação para Fornecedores SN

```
Prezado [nome do fornecedor],

A reforma tributária (LC 214/2025) altera significativamente o sistema
de créditos tributários a partir de 2027. Empresas no Simples Nacional
que NÃO optarem pelo regime regular de CBS/IBS gerarão crédito
limitado para seus clientes.

Para a [nome da empresa], isso significa que compras de fornecedores
SN sem opção geram crédito de apenas [X]% vs 26,5% do regime regular.

Gostaríamos de agendar uma reunião para discutir:
1. O impacto da não-opção no nosso relacionamento comercial
2. Os benefícios da opção pelo regime regular para o seu negócio
3. O prazo: a opção deve ser feita até setembro/2026

Estamos à disposição para apoiar na análise do melhor cenário.

Atenciosamente,
[assinatura]
```

## Output padronizado

Seguir o formato do exemplo acima, sempre com:
1. Segregação por CFOP primeiro, regime depois
2. Distribuição completa por regime (qtd, R$, %)
3. Perda total de crédito em R$/ano
4. Top 10 com CFOP, regime, volume e ação
5. Três cenários (otimista/realista/pessimista)
6. Recomendação com prazo explícito
7. Template de comunicação quando aplicável

## Regras invioláveis

1. **CFOP antes de fornecedor** -- segregar entradas por CFOP PRIMEIRO, SEMPRE. Regra do projeto, sem exceção.
2. **NUNCA assumir regime** sem dado -- se não informado, pedir ao usuário
3. **Quantificar em R$** -- percentual sozinho não move decisão
4. **Top 10 sempre** -- priorizar por volume de impacto absoluto
5. **Prazo setembro/2026** -- incluir em TODA recomendação (Resolução CGSN 186/2026)
6. **Incluir break-even** -- mostrar a que desconto o SN compensa vs trocar
7. **Template de comunicação** -- fornecedor não age se não for comunicado
8. **NUNCA usar só benchmark quando tem dado real** -- se tem cadastro, usar cadastro

## Fontes de consulta

- `.Codex/memory/mapa_aliquotas_transicao.md` -- alíquotas e faixas
- `.Codex/memory/mapa_segmentos_51.md` -- benchmarks por segmento
- `.Codex/memory/feedback_cfop_antes_fornecedor.md` -- regra do projeto
- LC 214/2025 (crédito financeiro pleno)
- Resolução CGSN 186/2026 (prazo opção SN)
- Tabelas do Simples Nacional (Anexos I a V)
