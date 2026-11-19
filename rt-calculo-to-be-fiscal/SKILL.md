---
name: rt-calculo-to-be-fiscal
description: "Projeta a carga tributária futura (TO BE) com IBS/CBS/IS aplicando o cronograma de transição 2026-2033 ano a ano. Usa fórmula 2026 do Decreto 12.955 Art. 584, soft landing 2027-2028, brakes de receita 2030/2035. Compara cenários 26,5% vs 29,5%. Calcula delta vs AS IS em % e R$. Use SEMPRE que o usuário mencionar: projetar, projeção, TO BE, quanto vai pagar, simular cenário, carga futura, após reforma, future tax burden, tax projection, cenário pós-reforma, IBS CBS, impacto da transição, cronograma de transição, alíquota futura, carga 2027, carga 2033, economia com a reforma, vai pagar mais ou menos, comparar AS IS TO BE, simulação tributária, what-if tributário, scenario analysis, quanto economiza, quanto perde, delta tributário, impacto ano a ano, transição tributária, brake de receita, soft landing, split payment impacto, crédito financeiro pleno."
---

# Skill rt-calculo-to-be-fiscal

## O que esta skill resolve

A transição tributária brasileira não é um "switch" — é um processo de 8 anos (2026-2033) onde 6 tributos (ICMS, ISS, IPI, PIS, COFINS) dão lugar a 3 (IBS, CBS, IS). Cada ano tem alíquotas, fórmulas e regras diferentes.

A maioria das análises comete 3 erros:
1. **Usar média única** — ignorando que 2026 (teste) é radicalmente diferente de 2033 (sistema pleno)
2. **Ignorar crédito financeiro pleno** — que muda completamente a carga efetiva para indústrias
3. **Esquecer os brakes** — mecanismos que podem reduzir CBS se arrecadação exceder teto

Esta skill projeta ano a ano, com fórmulas específicas por fase, cenários what-if e delta em reais.

## Pré-requisitos

1. `rt-classificador-segmento-fiscal` já rodou → tier e tratamento definidos
2. `rt-calculo-as-is-fiscal` já rodou → carga atual conhecida, créditos acumulados identificados

**Por que ambos são obrigatórios:** sem o tier, não se sabe qual redução aplicar (0%? 60%? 100%?). Sem o AS IS, não há base de comparação — o delta não tem referência.

## Fontes obrigatórias

- `.Codex/memory/mapa_aliquotas_transicao.md` — cronograma oficial (v2.0 com Decreto 12.955)
- `.Codex/memory/mapa_segmentos_51.md` — tratamento por segmento
- `lc_214_integral/` — artigos LC 214 quando necessário
- `lc_214_integral/DEC_12955_*.md` — regulamento CBS

**Por que consultar o mapa e não calcular de memória:** as alíquotas por ano foram validadas contra o Decreto 12.955. Os percentuais de IBS crescente e ICMS decrescente têm precisão decimal. Um erro de 0,5pp em 8 anos acumula distorção significativa.

## 3 Portas de Entrada

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | Output do AS IS (SPED processado) + receita projetada por ano | Alta | Consultoria formal, cliente com orçamento |
| **Manual** | Carga AS IS (%) + receita bruta + segmento/tier | Média | Reunião rápida, diagnóstico de oportunidade |
| **Benchmark** | Só CNAE → sistema usa AS IS médio do mapa + receita estimada | Estimativa | Prospecção, palestra, dúvida rápida |

Nenhuma análise trava por falta de dados. Se não tem receita projetada, usar receita atual como base.

## Fluxo de Trabalho — Por Onde Começar

```
1. Verificar pré-requisitos:
   ├── Classificador rodou? Tier definido?
   ├── AS IS calculado? Carga atual conhecida?
   └── Se não → rodar skills anteriores primeiro

2. Identificar tratamento tributário do segmento:
   ├── Redução aplicável: 0% / 30% / 40% / 50% / 60% / 70% / 100%
   ├── Regime específico? (combustíveis, financeiro, imóveis)
   ├── IS aplicável? (Anexo XVII)
   └── Crédito presumido? (Arts. 168, 170, 171)

3. Calcular carga por ano (2026-2033):
   ├── 2026: fórmula Art. 584 (teste, meramente informativa)
   ├── 2027-2028: soft landing (CBS plena − 0,1pp)
   ├── 2029-2032: transição gradual (IBS sobe, ICMS/ISS descem)
   └── 2033: sistema pleno (ICMS/ISS = 0%, IBS = 100%)

4. Aplicar cenários:
   ├── Cenário base: 26,5%
   ├── Cenário pessimista: 29,5%
   └── Com/sem brake de receita

5. Calcular delta (TO BE − AS IS) em % e R$

6. Projetar créditos no novo sistema

7. Gerar output padronizado
```

## Fórmulas por fase

### 2026 — Ano Informativo (Art. 584 Decreto 12.955)

```
BC_2026 = [(Faturamento - Deduções) - ISS - PIS - COFINS] / (1 + 0,001 + 0,009)
CBS_2026 = BC_2026 × 0,009
IBS_2026 = BC_2026 × 0,001
```

**Por que a fórmula é diferente:** 2026 é teste. A apuração é meramente informativa — não gera cobrança se obrigações acessórias forem cumpridas (Art. 464 §3º). CBS+IBS recolhidos são creditados contra PIS/COFINS/IPI do período. Se sobrar, compensação com qualquer tributo federal OU reembolso em 60 dias.

### 2027-2028 — Soft Landing (Art. 585 Decreto)

```
CBS_efetiva = (Alíquota_CBS_plena − 0,1pp) × (1 − Redução_segmento)
IBS_efetiva = 0,1% × (1 − Redução_segmento)
PIS/COFINS = 0% (extintos em 2027)
IPI = 0% (extinto em 2027)
ICMS = alíquota atual integral
ISS = alíquota atual integral
```

**Por que o soft landing:** a CBS plena menos 0,1pp evita choque de carga no primeiro ano de vigência real. É uma margem de segurança — se o sistema arrecadar demais, o brake em 2030 corrige.

### 2029-2032 — Transição Gradual

```
CBS[ano] = Alíquota_CBS_cronograma × (1 − Redução_segmento)
IBS[ano] = Alíquota_IBS_cronograma × (1 − Redução_segmento)
IS[ano]  = Alíquota_IS (se aplicável)

ICMS_residual[ano] = ICMS_atual × (1 − Redutor_cumulativo[ano])
ISS_residual[ano]  = ISS_atual × (1 − Redutor_cumulativo[ano])

Redutores: 2029=10%, 2030=20%, 2031=30%, 2032=40%, 2033=100%

Carga_total[ano] = CBS + IBS + IS + ICMS_residual + ISS_residual
```

### 2033 — Sistema Pleno

```
CBS = Alíquota_CBS_plena × (1 − Redução_segmento)
IBS = Alíquota_IBS_plena × (1 − Redução_segmento)
IS  = Alíquota_IS (se aplicável)
ICMS = 0%
ISS  = 0%
```

### Brake de Receita

**2030 (Art. 599 Decreto):** Se arrecadação base da União 2027-2028 > teto → CBS reduzida.
**2035 (Art. 600 Decreto):** Se arrecadação total 2029-2033 > teto → CBS + IBS reduzidos proporcionalmente.

**Por que o brake importa:** ele pode reduzir a carga TO BE em 1-3pp. Projetar sem ele pode superestimar o impacto. Projetar dois cenários (com e sem brake) mostra a faixa real.

### Delta (TO BE vs AS IS)

```
Delta_percentual[ano] = Carga_TO_BE[ano] − Carga_AS_IS
Delta_reais[ano] = Delta_percentual[ano] × Receita_Bruta
```

## Créditos no novo sistema

| Mudança | Impacto | Base Legal |
|---------|---------|-----------|
| Crédito financeiro pleno | Credita TUDO (energia, aluguel, TI, limpeza) | Art. 47 LC 214 |
| Split payment | Crédito em tempo real (não precisa esperar) | Art. 579-581 Decreto |
| Fornecedor Simples s/ opção | Crédito reduzido (0,61% a 3,40%) | Faixas DAS |
| ICMS saldo credor | 240 parcelas semestrais pós-2033 (VP ≈ 40%) | Art. 131 ADCT |
| Alíquota zero ≠ isento | Zero mantém créditos; isento anula | Art. 47§7 vs Art. 52 |

**Por que crédito financeiro pleno muda tudo:** no sistema atual, indústria só credita insumos diretos de produção. No novo sistema, credita TUDO — energia, aluguel, consultoria, TI, material de limpeza. Para indústrias, isso reduz a carga efetiva em 5-10pp mesmo com alíquota nominal de 26,5%.

## Exemplo completo — Indústria de embalagens plásticas

```
PROJEÇÃO TRIBUTÁRIA TO BE
=========================
Empresa: Klöckner Pentaplast do Brasil
Segmento: 8. Plásticos e Borrachas | Tier: 1 — GANHADOR
Tratamento: NG — Alíquota geral, crédito financeiro pleno
Cenário de alíquota: 26,5% (referência legal)
Receita Bruta base: R$ 394.700.000/ano

CRONOGRAMA ANO A ANO:

| Ano  | CBS    | IBS    | IS | ICMS   | ISS | TOTAL  | Delta AS IS | R$ Delta      |
|------|--------|--------|----|--------|-----|--------|-------------|---------------|
| 2025 | —      | —      | —  | 14,0%  | —   | 34,0%  | referência  | —             |
| 2026 | 0,9%   | 0,1%   | —  | 14,0%  | —   | 34,0%  | 0,0%        | R$ 0          |
| 2027 | 9,03%  | 0,1%   | —  | 14,0%  | —   | 32,1%  | −1,9%       | −R$ 7,5M      |
| 2028 | 9,03%  | 0,1%   | —  | 14,0%  | —   | 32,1%  | −1,9%       | −R$ 7,5M      |
| 2029 | 9,13%  | 1,45%  | —  | 12,6%  | —   | 31,3%  | −2,7%       | −R$ 10,7M     |
| 2030 | 9,13%  | 2,90%  | —  | 11,2%  | —   | 30,5%  | −3,5%       | −R$ 13,8M     |
| 2031 | 9,13%  | 4,35%  | —  | 9,8%   | —   | 29,7%  | −4,3%       | −R$ 17,0M     |
| 2032 | 9,13%  | 5,80%  | —  | 8,4%   | —   | 28,8%  | −5,2%       | −R$ 20,5M     |
| 2033 | 9,13%  | 17,37% | —  | 0,0%   | —   | 26,5%  | −7,5%       | −R$ 29,6M     |

RESUMO DE IMPACTO:
  Carga AS IS: 34,0% (R$ 134,2M/ano)
  Carga TO BE (2033): 26,5% (R$ 104,6M/ano)
  Delta absoluto: −7,5pp
  Economia anual (base 2033): R$ 29,6M
  Classificação: REDUÇÃO SIGNIFICATIVA

  Com cenário 29,5%:
  Carga TO BE (2033): 29,5% (R$ 116,4M/ano)
  Economia anual: R$ 17,8M (ainda favorável)

CRÉDITOS NO NOVO SISTEMA:
  Crédito financeiro pleno: SIM
  Novos insumos creditáveis: energia (R$8,2M), aluguel (R$3,1M),
    TI (R$2,4M), limpeza (R$0,9M) — estimativa R$14,6M em créditos novos
  Saldo credor ICMS: R$ 12,4M → 240 parcelas (VP a 8% a.a.: ~R$5,0M)

ALERTAS:
  - Brake de receita 2030 pode reduzir CBS em até 1pp → economia adicional de ~R$4M
  - 15% dos fornecedores são Simples Nacional → crédito reduzido estimado em R$2,1M/ano
  - Split payment ativo a partir de 2027 → float perdido estimado R$1,8M/ano
```

### Como ler este exemplo

- **2026 = neutro:** CBS 0,9% + IBS 0,1% são teste, creditados contra PIS/COFINS/IPI. Carga não muda.
- **2027 = primeira economia real:** PIS/COFINS/IPI vão a zero, CBS plena assume. Economia de R$7,5M.
- **2029-2032 = transição gradual:** ICMS cai 10% ao ano, IBS sobe. Cada ano fica mais barato.
- **2033 = economia máxima:** R$29,6M/ano, principalmente por crédito financeiro pleno sobre insumos que antes não geravam crédito.

## Cenários what-if

Se solicitado, calcular variações:
- **Alíquota 26,5% vs 29,5%** — faixa de incerteza regulatória
- **Com vs sem brake de receita** — melhor caso vs caso base
- **Com vs sem fornecedores Simples Nacional** — impacto de mix de fornecedores
- **Com vs sem IS** — se setor sujeito a Imposto Seletivo
- **Migração de Simples para Lucro Real** — quando a empresa cresce além do limite

## Output padronizado

```
PROJEÇÃO TRIBUTÁRIA TO BE
=========================
Empresa: [nome]
Segmento: [id]. [nome] | Tier: [1-4]
Tratamento: [código] — [descrição]
Cenário de alíquota: [26,5% / 29,5%]

CRONOGRAMA ANO A ANO:

| Ano  | CBS   | IBS   | IS  | ICMS  | ISS  | TOTAL | Delta vs AS IS | R$ Delta |
|------|-------|-------|-----|-------|------|-------|----------------|----------|
| 2026 | 0,9%  | 0,1%  | —   | X%    | X%   | X%    | ±X%            | R$       |
| 2027 | X%    | 0,1%  | X%  | X%    | X%   | X%    | ±X%            | R$       |
| ...  |       |       |     |       |      |       |                |          |
| 2033 | X%    | X%    | X%  | 0%    | 0%   | X%    | ±X%            | R$       |

RESUMO DE IMPACTO:
  Carga AS IS: [X]%
  Carga TO BE (2033): [Y]%
  Delta absoluto: [±Z]%
  Delta em R$ (anual, base 2033): R$ [valor]
  Classificação: [REDUÇÃO / AUMENTO / NEUTRO]

CRÉDITOS NO NOVO SISTEMA:
  Crédito financeiro pleno: SIM/NÃO
  Novos insumos creditáveis: [lista com R$ estimados]
  Saldo credor ICMS: R$ [valor] → 240 parcelas (VP: ~40%)

ALERTAS:
  [lista de riscos, brakes, fornecedores Simples, IS, etc.]
```

## Disclaimer obrigatório

> *Projeção baseada em alíquotas de referência (Art. 130 LC 214), que podem ser revisadas pelo Senado. Valores calculados com base em receita bruta informada/estimada. Cenário com brake de receita é possibilidade, não certeza. Usar como referência para planejamento, não como certeza regulatória.*

## Regras da skill — e por que cada uma existe

1. **SEMPRE ano a ano (2026-2033)** — porque cada ano tem fórmula, alíquota e regra diferente; uma média única esconde que 2027 já muda e 2033 é radicalmente diferente
2. **NUNCA usar média única** do período — porque o empresário precisa saber QUANDO a mudança impacta, não só QUANTO; planejamento de caixa exige timing
3. **SEMPRE por dentro E por fora** — porque a comparação justa entre sistema atual (por dentro) e novo (por fora) exige ambos; sem isso, distorção de 2-5%
4. **Consultar mapa_aliquotas_transicao.md** — porque alíquotas por ano foram validadas contra Decreto 12.955; calcular de memória introduz erros que acumulam ao longo de 8 anos
5. **Disclaimer obrigatório** — porque alíquotas são de REFERÊNCIA e podem mudar; sem disclaimer, o cliente toma decisão definitiva com base em projeção indicativa
6. **IS não é opcional** — porque se o setor está no Anexo XVII (bebidas, tabaco, veículos, minerais), o IS integra a base de CBS/IBS (Art. 417); omitir subestima a carga em 5-20%
7. **Crédito financeiro pleno muda a conta** — porque para indústrias, creditar energia/aluguel/TI pode reduzir a carga efetiva em 5-10pp; sem isso, a projeção superestima o impacto
8. **Brake de receita é cenário, não certeza** — porque depende de arrecadação 2027-2028 vs teto; projetar com E sem mostra a faixa realista
9. **Delta em R$ é obrigatório** — porque "−7,5pp" é abstrato; "economia de R$29,6M/ano" é argumento de negócio
10. **Fornecedores Simples afetam a conta** — porque crédito reduzido (0,61% a 3,40% vs 26,5%) pode custar milhões; se >15% das compras vêm do Simples, alertar
