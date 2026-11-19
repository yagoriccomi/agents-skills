---
name: rt-plano-acao-fiscal
description: "Gera plano de ação com 5 ações priorizadas por ROI x urgência x viabilidade. Consolida todos os outputs anteriores em um roadmap executável com responsáveis, prazos regulatórios e impacto em R$. Use SEMPRE que o usuário mencionar: plano de ação, o que fazer, priorizar, roadmap tributário, ações recomendadas, próximos passos, por onde começar, action plan, to-do reforma, checklist reforma, cronograma reforma, timeline reforma, como se preparar, preparação reforma, o que fazer primeiro, urgente reforma, prioridade reforma, investimento necessário, payback reforma, retorno reforma, ROI reforma, quanto custa se preparar, quanto investir, contratar consultoria, preciso de plano, montar plano, gerar plano, consolidar análise, resumo executivo, consolidar resultados, quais ações tomar, como agir."
---

# Skill rt-plano-acao-fiscal

## O que esta skill resolve

Depois de rodar classificação, AS IS, TO BE, capital de giro e fornecedores, o cliente tem muitos números mas nenhuma DIREÇÃO. Esta skill transforma dados em decisões: seleciona as 5 ações de maior impacto e as ordena por ROI, urgência regulatória e viabilidade de execução.

**Por que exatamente 5:** Mais de 5 dispersa foco. Menos de 5 omite ações críticas. Cinco é o número que cabe numa reunião de diretoria e gera compromisso real.

## Pré-requisitos

Esta skill funciona melhor com todos os outputs anteriores disponíveis:
1. Classificação de segmento (tier, tratamento)
2. Carga AS IS (tributos atuais em % e R$)
3. Projeção TO BE (carga futura por ano)
4. Análise de capital de giro (float perdido, NCG)
5. Análise de fornecedores (perda de crédito, top 10)

Se não rodaram todos, a skill trabalha com o que tem e sinaliza lacunas.

## 3 Portas de Entrada

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | Outputs completos das 5 skills anteriores | Alta | Projeto completo de consultoria |
| **Manual** | Resumo: faturamento, carga AS IS, TO BE, top 5 fornecedores | Média | Reunião executiva |
| **Benchmark** | Só CNAE/tier -- sistema gera plano genérico do segmento | Estimativa | Prospecção / proposta comercial |

Nenhuma análise trava por falta de dados. Plano benchmark sinaliza claramente que é estimativa.

## Fluxo de Trabalho -- Por Onde Começar

```
1. Verificar quais outputs anteriores estão disponíveis:
   ├── Todos? --> Plano completo com dados reais
   ├── Parcial? --> Plano com estimativas para lacunas
   └── Nenhum? --> Rodar skills anteriores primeiro OU usar benchmark

2. Listar TODAS as ações candidatas (catálogo + específicas)

3. Pontuar cada ação: Score = (ROI x 0,4) + (Urgência x 0,3) + (Viabilidade x 0,3)

4. Selecionar top 5 por score (ações obrigatórias entram primeiro)

5. Detalhar cada ação: prazo, responsável, R$ impacto, base legal

6. Gerar timeline visual + estimativa de investimento + payback

7. Incluir DISCLAIMER
```

## Matriz de Priorização

Para cada ação candidata, calcular score:

```
Score = (ROI × 0,4) + (Urgencia × 0,3) + (Viabilidade × 0,3)
```

| Dimensão | Escala | Critério | Por que esse peso |
|----------|--------|----------|-------------------|
| ROI | 1-5 | 1 = <R$50k/ano; 2 = R$50-100k; 3 = R$100-250k; 4 = R$250-500k; 5 = >R$500k/ano | Peso 0,4: impacto financeiro é o driver principal |
| Urgência | 1-5 | 1 = pode esperar 2+ anos; 2 = 12-24 meses; 3 = 6-12 meses; 4 = 3-6 meses; 5 = prazo regulatório <3 meses | Peso 0,3: prazo regulatório não espera |
| Viabilidade | 1-5 | 1 = requer mudança estrutural; 2 = projeto complexo; 3 = projeto médio; 4 = ajuste operacional; 5 = ação administrativa simples | Peso 0,3: ação inviável não sai do papel |

**Por que essa fórmula:** ROI tem peso maior porque a empresa precisa ver retorno para investir. Urgência e viabilidade têm peso igual porque prazo regulatório sem viabilidade gera multa, e viabilidade sem urgência gera procrastinação.

## Catálogo de Ações Típicas

| # | Ação | Aplicável quando | Prazo | ROI típico | Viab. |
|---|------|-----------------|-------|-----------|-------|
| 1 | Recuperar créditos PIS/COFINS últimos 5 anos | Sempre | Antes 12/2026 | Alto (R$1-10M) | 4 |
| 2 | Recuperar créditos IPI acumulados | IPI > 0 | Antes 12/2026 | Médio | 4 |
| 3 | Recuperar ICMS saldo credor | Saldo > R$100k | Antes 01/2033 | Médio-Alto | 3 |
| 4 | Negociar opção SN com fornecedores-chave | Fornecedores SN > 20% compras | Antes 09/2026 | Médio-Alto | 3 |
| 5 | Revisar contratos com cláusula tributária | Contratos > 2 anos | 6-12 meses | Variável | 3 |
| 6 | Adequar NF-e (NT 2025.002) | Sempre | Antes 10/2025 | Obrigatório | 4 |
| 7 | Implementar controles de split payment | Sempre | Antes 01/2027 | Obrigatório | 2 |
| 8 | Reavaliar cadeia logística (destino vs origem) | Operações interestaduais | 12-24 meses | Alto | 2 |
| 9 | Criar comitê interno reforma tributária | Faturamento > R$50M | Imediato | Estrutural | 5 |
| 10 | Simular migração SN para Lucro Real | Empresas SN perto do teto | Antes 01/2027 | Variável | 3 |

**Por que antes de 12/2026 para PIS/COFINS/IPI:** Créditos dos tributos antigos prescrevem ou perdem base legal após a extinção. Recuperar ANTES garante o direito. Depois, entra em discussão judicial incerta.

**Por que antes de 09/2026 para fornecedores SN:** Resolução CGSN 186/2026 fecha a janela de opção. Fornecedor que não optar até setembro fica mais um ciclo gerando crédito parcial.

## Exemplo Completo -- Klockner Pentaplast

```
PLANO DE ACAO -- REFORMA TRIBUTARIA
====================================
Empresa: Klockner Pentaplast do Brasil
Segmento: 8. Embalagens plásticas | Tier: 2
Gerado em: 29/04/2026

RESUMO EXECUTIVO:
  Carga AS IS: 34,2%  |  TO BE (2033): 26,5%  |  Delta: -7,7%
  Capital de giro impactado: R$ 23,1M/ano (custo financeiro)
  Créditos recuperáveis: R$ 5,99M (PIS/COFINS/ICMS acumulados)
  Perda potencial fornecedores SN: R$ 17,5M/ano

=====================================================

ACAO 1: RECUPERAR CREDITOS ACUMULADOS ICMS/PIS/COFINS  Score: 4,7/5
  Score: ROI [5] × 0,4 + Urgência [5] × 0,3 + Viabilidade [4] × 0,3
  Prazo: até 31/12/2026 (antes da extinção dos tributos)
  Responsável: Tributário + Contábil
  Impacto: R$ 5.990.000 (recuperação única)
  Descrição: Levantar saldos credores de ICMS (R$3,2M), créditos
    extemporâneos de PIS/COFINS (R$2,1M) e IPI (R$690k) dos últimos
    5 anos. Protocolar pedidos administrativos antes da transição.
  Base legal: Art. 150 §4 CTN (decadência 5 anos), LC 214 transitórios
  Por que é prioridade 1: Dinheiro que já é da empresa, basta pedir.
    Após 2026, base legal muda e recuperação fica incerta.

ACAO 2: NEGOCIAR OPCAO SN COM TOP 20 FORNECEDORES  Score: 4,1/5
  Score: ROI [4] × 0,4 + Urgência [5] × 0,3 + Viabilidade [3] × 0,3
  Prazo: até setembro/2026 (Resolução CGSN 186/2026)
  Responsável: Compras + Tributário
  Impacto: R$ 5.990.000/ano (se top 5 optarem)
  Descrição: Identificar os 20 fornecedores SN com maior volume de
    compras. Enviar comunicação formal explicando impacto. Oferecer
    suporte na análise de viabilidade da opção pelo regime regular.
  Base legal: Resolução CGSN 186/2026, LC 214 Art. 41
  Por que é prioridade 2: Prazo regulatório curto (setembro/2026).
    Cada mês de atraso = R$500k em créditos perdidos.

ACAO 3: PREPARAR CONTROLES DE SPLIT PAYMENT  Score: 3,8/5
  Score: ROI [3] × 0,4 + Urgência [4] × 0,3 + Viabilidade [3] × 0,3
  Prazo: até 01/01/2027 (início Fase 1 - Pix/boleto)
  Responsável: TI + Financeiro + Tesouraria
  Impacto: Evitar R$ 23,1M/ano em custo financeiro descontrolado
  Descrição: Mapear faturamento por meio de pagamento. Projetar
    necessidade de capital de giro adicional. Negociar linhas de
    crédito pré-aprovadas. Ajustar processos de tesouraria.
  Base legal: Art. 471-D LC 227, Decreto 12.955/2026 Arts. 579-580
  Por que é prioridade 3: Split payment é obrigatório. Não se
    preparar = custo financeiro surpresa + risco de penalidades.

ACAO 4: REVISAR CONTRATOS COM CLAUSULA TRIBUTARIA  Score: 3,5/5
  Score: ROI [3] × 0,4 + Urgência [3] × 0,3 + Viabilidade [4] × 0,3
  Prazo: 6-12 meses (antes das primeiras alíquotas relevantes)
  Responsável: Jurídico + Comercial
  Impacto: Variável -- protege contra repasse indevido de carga
  Descrição: Revisar contratos de venda e compra com prazo >2 anos.
    Incluir cláusula de reequilíbrio tributário. Prever mecanismo
    de ajuste automático conforme transição 2027-2033.
  Base legal: Art. 317 CC (teoria da imprevisão), LC 214 transitórios
  Por que é prioridade 4: Contratos sem cláusula = risco de absorver
    aumento de carga sem repasse, ou perder cliente por repasse indevido.

ACAO 5: ADEQUAR NF-e PARA NT 2025.002  Score: 3,4/5
  Score: ROI [1] × 0,4 + Urgência [5] × 0,3 + Viabilidade [4] × 0,3
  Prazo: até outubro/2025 (obrigatório)
  Responsável: TI + Fiscal
  Impacto: Obrigatório -- não é ROI, é compliance
  Descrição: Atualizar sistema emissor de NF-e para incluir campos
    de IBS/CBS. Testar em ambiente de homologação. Treinar equipe
    fiscal nos novos campos.
  Base legal: NT 2025.002 SEFAZ
  Por que é prioridade 5: Obrigatório. Sem adequação, não emite NF-e.

=====================================================

TIMELINE:
  | Ação | Q2/2026 | Q3/2026 | Q4/2026 | Q1/2027 | 2027-28 | 2029+ |
  |------|---------|---------|---------|---------|---------|-------|
  | 1    | ██████  | ██████  | ██████  |         |         |       |
  | 2    | ██████  | ██████  |         |         |         |       |
  | 3    |         | ██████  | ██████  | ██████  |         |       |
  | 4    |         |         | ██████  | ██████  | ██████  |       |
  | 5    | ██████  | ██████  |         |         |         |       |

INVESTIMENTO ESTIMADO:
  Honorários profissionais (tributário + jurídico): R$ 150.000 - 300.000
  Sistemas/TI (NF-e + split payment + ERP): R$ 200.000 - 500.000
  Treinamento e capacitação: R$ 30.000 - 80.000
  Total estimado: R$ 380.000 - 880.000
  Payback: 2-4 meses (considerando R$ 5,99M em créditos recuperáveis)

DISCLAIMER:
  Cálculo indicativo baseado em dados disponíveis e alíquotas de
  referência (26,5%). Alíquotas podem ser revisadas pelo CGIBS.
  Este plano deve ser validado com assessoria jurídica e contábil
  especializada. Não substitui parecer técnico individualizado.
```

## Output padronizado

Seguir o formato do exemplo acima, SEMPRE com:
1. Resumo executivo com AS IS, TO BE, delta, capital de giro, créditos
2. Exatamente 5 ações com score, prazo, responsável, R$, base legal e "por que"
3. Timeline visual com barras
4. Estimativa de investimento com faixa (min-max)
5. Payback estimado
6. Disclaimer

## Regras invioláveis

1. **Exatamente 5 ações** -- nem mais, nem menos
2. **Cada ação com prazo regulatório** explícito -- nunca "em breve"
3. **ROI em R$** -- nunca só percentual
4. **Ações obrigatórias entram primeiro** -- NF-e e split payment entram mesmo com ROI baixo
5. **Disclaimer SEMPRE** -- nunca substituir assessoria jurídica
6. **Responsável sugerido** -- tributário, contábil, jurídico, TI, compras, financeiro
7. **"Por que" em cada ação** -- o tomador de decisão precisa entender a lógica
8. **NUNCA usar só benchmark quando tem dado real** -- se rodou as skills anteriores, usar outputs reais

## Fontes de consulta

- Outputs de todas as skills anteriores (classificador, AS IS, TO BE, capital de giro, fornecedores)
- `.Codex/memory/mapa_aliquotas_transicao.md` -- cronograma e alíquotas
- `.Codex/memory/mapa_segmentos_51.md` -- benchmarks por segmento
- LC 214/2025 (base legal das ações)
- Decreto 12.955/2026 (regulamentação CBS)
- Resolução CGSN 186/2026 (janela opção SN)
- NT 2025.002 (adequação NF-e)
