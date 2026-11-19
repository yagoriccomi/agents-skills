---
name: rt-classificador-segmento-fiscal
description: "Classificador de segmento tributário para a reforma tributária brasileira. Mapeia CNAE/NCM para um dos 54 setores (51 + 3 extras) com tier de impacto 1-4 e tratamento tributário (AZ/RD/RE/CP/IS/NG/IM). SEMPRE a primeira skill a rodar — é pré-requisito obrigatório de todas as outras. Use SEMPRE que o usuário mencionar: classificar, classificar empresa, qual segmento, qual tier, qual setor, enquadrar, enquadrar atividade, mapear atividade, mapear CNAE, mapear NCM, identificar segmento, sector mapping, tax classification, qual tratamento, regime tributário, benefício fiscal, redução de alíquota, é ganhador ou perdedor, tier de impacto, impacto da reforma no meu setor, meu CNAE, meu segmento, como fica minha empresa, onde me encaixo, analisar CNAE, analisar NCM, qual a alíquota do meu setor, verificar enquadramento, diagnóstico setorial, classificação tributária."
---

# Skill rt-classificador-segmento-fiscal

## O que esta skill resolve

A reforma tributária (LC 214/2025 + LC 227/2026 + Decreto 12.955/2026) cria 54 setores com tratamentos tributários distintos — de alíquota zero até imposto seletivo. Classificar errado significa calcular tudo errado: carga AS IS, projeção TO BE, precificação, impacto em margem.

Esta skill é o **primeiro passo obrigatório** de qualquer análise. Sem ela, nenhuma outra skill produz resultado confiável. É como um diagnóstico médico: se erra o diagnóstico, o tratamento inteiro falha.

## Pré-requisitos

Nenhum — esta skill roda primeiro. Todas as demais dependem dela:
- `rt-calculo-as-is-fiscal` precisa do tier e segmento
- `rt-calculo-to-be-fiscal` precisa do tratamento tributário
- `rt-precificacao-fiscal` precisa da redução aplicável

## Fonte de verdade

Use EXCLUSIVAMENTE `.Codex/memory/mapa_segmentos_51.md` como referência. São 54 setores (51 + 3 extras), cada um com CNAE, NCMs típicos, tier, tratamento, artigos LC 214, dor principal e nota de análise. **Não inventar segmentos fora do mapa.**

**Por que esta regra existe:** o mapa foi validado contra a legislação integral (LC 214, Decreto 12.955) com QA report. Classificar "de memória" introduz erros que se propagam por todas as análises subsequentes.

## 3 Portas de Entrada

Toda classificação aceita três níveis de precisão:

| Porta | Input | Precisão | Quando usar |
|-------|-------|----------|-------------|
| **Upload** | Cartão CNPJ + cadastro ERP (CSV/XML) com CNAE e NCMs | Alta | Consultoria formal, cliente com dados prontos |
| **Manual** | Informar CNAE, NCMs ou descrever a atividade | Média | Reunião rápida, diagnóstico de oportunidade |
| **Benchmark** | Só nome da empresa ou setor genérico → sistema sugere CNAE provável | Estimativa | Prospecção, palestrante no evento, dúvida rápida |

Nenhuma análise trava por falta de dados. Se o dado exato não existe, usar a melhor aproximação e sinalizar confiança baixa.

## Fluxo de Trabalho — Por Onde Começar

```
1. Receber input do usuário:
   ├── Tem CNAE exato? → Passo 1 (Match por CNAE)
   ├── Tem NCMs mas não CNAE? → Passo 2 (Match por NCM)
   ├── Só descrição da atividade? → Buscar CNAE no mapa por palavras-chave
   └── Só nome da empresa? → Perguntar atividade OU usar Porta Benchmark

2. Classificar:
   ├── Match único e claro → atribuir segmento + tier
   ├── Match ambíguo (2+ setores) → listar candidatos e perguntar
   └── Sem match → reportar "CNAE não mapeado" + sugerir mais próximo

3. Validar cruzando CNAE × NCM:
   ├── Ambos batem → confiança alta
   ├── CNAE bate, NCM diverge → investigar mix de segmentos
   └── Nenhum bate bem → confiança baixa, sinalizar

4. Gerar output padronizado
```

## Processo de classificação

### Passo 1 — Match por CNAE

Buscar no mapa o setor cujo campo `cnae` mais se aproxima do CNAE informado.

Regras de match (em ordem de prioridade):
1. Match exato da divisão (2 dígitos) = prioridade alta
2. Match do grupo (3 dígitos) = prioridade média
3. Match por palavras-chave da descrição = prioridade baixa
4. Se nenhum match: reportar "CNAE não mapeado" e sugerir setor mais próximo

**Por que a hierarquia importa:** a CNAE tem estrutura (divisão > grupo > classe > subclasse). Match na divisão certa já filtra 90% dos casos. Match por palavra-chave é fallback para atividades novas ou CNAEs atípicos.

### Passo 2 — Confirmação por NCM

Cruzar NCMs informados com `ncm_tipicos` do setor candidato:
- NCMs batem → confirma classificação
- NCMs divergem → verificar se empresa atua em mix de segmentos
- Mix detectado → reportar segmentos múltiplos com % estimado

**Por que cruzar:** Algumas empresas têm CNAE genérico (ex: 46.49 — comércio atacadista de outros produtos) mas seus NCMs revelam o setor real (alimentos, químicos, etc.).

### Passo 3 — Atribuir tier e tratamento

Do mapa, extrair:
- `tier` (1-4): Ganhador / Ambíguo / Perdedor / Crítico
- `tipo_tratamento` (AZ/RD/RE/CP/IS/NG/IM)
- `tratamento_descricao`
- `dor_principal`
- `artigos_lc214` vinculados

## Códigos de tratamento tributário

| Código | Significado | Impacto | Base Legal |
|--------|------------|---------|-----------|
| AZ | Alíquota zero (cesta básica, Anexo I) | Mantém créditos — ganhador | Art. 125 LC 214 |
| RD | Redução de alíquota (30%, 40%, 60%, 70%) | Carga abaixo da geral — ambíguo | Arts. 128-132 LC 214 |
| RE | Regime específico (combustíveis, financeiros, imóveis) | Regras próprias — analisar caso a caso | Arts. 172+ LC 214 |
| CP | Crédito presumido | Compensação parcial — ambíguo | Arts. 168, 170, 171 LC 214 |
| IS | Incidência de Imposto Seletivo | Camada extra de tributo — perdedor | Livro II LC 214, Anexo XVII |
| NG | Alíquota geral (sem benefício) | 26,5% cheio — depende da carga AS IS | Art. 14 LC 214 |
| IM | Imune | Sem tributação — ganhador | Arts. 8-9 LC 214 |

**Por que os códigos importam:** cada código determina fórmulas diferentes no cálculo TO BE. AZ com crédito pleno é completamente diferente de IM sem crédito. Errar o código distorce toda a projeção.

## Exemplo completo — Indústria de embalagens plásticas

```
CLASSIFICAÇÃO DE SEGMENTO
=========================
Empresa: Klöckner Pentaplast do Brasil
CNAE: 22.21-8/00 — Fabricação de embalagens de material plástico
NCMs: 3920.10, 3923.21, 3923.30 (filmes e embalagens plásticas)

SEGMENTO: 8. Plásticos e Borrachas
TIER: 1 — GANHADOR
TRATAMENTO: NG — Alíquota geral com crédito financeiro pleno
ARTIGOS LC 214: Arts. 14, 47 (alíquota geral + crédito financeiro)

DOR PRINCIPAL:
Cumulatividade atual (PIS/COFINS embutido em toda a cadeia)
se extingue com crédito financeiro pleno. Indústria intensiva
em insumos materiais se beneficia enormemente.

NOTA DE ANÁLISE:
Apesar de carga geral de 26,5% parecer alta, o crédito financeiro
pleno sobre TODOS os insumos (inclusive energia, aluguel, TI)
compensa com folga a carga atual que inclui tributos cumulativos
não creditáveis. Carga efetiva líquida cai de ~34% para ~26,5%.

CONFIANÇA DA CLASSIFICAÇÃO: Alta
JUSTIFICATIVA: CNAE 22.21 é match direto com setor 8 (Plásticos).
NCMs 39xx confirmam. Sem ambiguidade — indústria transformadora
pura, sem regime especial, sem IS, sem redução.
```

## Empresas com múltiplos segmentos

Se a empresa opera em mais de um segmento (ex: indústria + varejo próprio):

```
SEGMENTO PRIMÁRIO (est. 70%): 8. Plásticos e Borrachas — Tier 1 GANHADOR
SEGMENTO SECUNDÁRIO (est. 30%): 36. Comércio Varejista — Tier 2 AMBÍGUO
RECOMENDAÇÃO: Analisar separadamente por linha de produto/receita.
A carga AS IS e TO BE será diferente para cada segmento.
```

**Por que segregar:** misturar dois segmentos na mesma análise gera uma média que não representa nenhum dos dois. O segmento primário pode ser ganhador enquanto o secundário é perdedor — a média mostra "neutro" e esconde o problema.

## Output padronizado

```
CLASSIFICAÇÃO DE SEGMENTO
=========================
Empresa: [nome ou CNAE]
CNAE: [informado]
NCMs: [informados]

SEGMENTO: [id]. [nome]
TIER: [1-4] — [GANHADOR/AMBÍGUO/PERDEDOR/CRÍTICO]
TRATAMENTO: [código] — [descrição]
ARTIGOS LC 214: [lista]

DOR PRINCIPAL:
[texto do mapa]

NOTA DE ANÁLISE:
[texto do mapa + observações complementares]

CONFIANÇA DA CLASSIFICAÇÃO: [Alta/Média/Baixa]
JUSTIFICATIVA: [por que este segmento e não outro]
```

## Distribuição dos tiers (referência rápida)

| Tier | Qtd | Perfil |
|------|-----|--------|
| 1 — Ganhador | 12 setores | Indústria intensiva em insumos, crédito pleno compensa |
| 2 — Ambíguo | 22 setores | Depende da estrutura da empresa, mix de operações |
| 3 — Perdedor | 14 setores | Serviços com poucos insumos creditáveis, carga sobe |
| 4 — Crítico | 6 setores | IS, regime específico, mudança radical de modelo |

## Regras da skill — e por que cada uma existe

1. **SEMPRE consultar mapa_segmentos_51.md** — porque classificar de memória introduz erros que se propagam para todas as skills seguintes (AS IS, TO BE, precificação)
2. **NUNCA inventar segmento** fora do mapa — porque os 54 setores cobrem 99% das atividades econômicas brasileiras e um setor "inventado" não tem benchmarks, artigos ou tratamento validado
3. **Se CNAE não encontrado, informar explicitamente** — porque forçar um match fraco é pior do que admitir incerteza; o usuário pode corrigir
4. **Classificação é pré-requisito obrigatório** — porque tier e tratamento determinam fórmulas, alíquotas e regras diferentes em todas as skills seguintes
5. **Reportar confiança** — porque uma classificação com confiança baixa precisa ser validada antes de gerar cálculos de milhões de reais
6. **Cruzar CNAE × NCM** — porque CNAE sozinho pode ser genérico demais; NCM confirma ou revela o setor real
7. **Segregar múltiplos segmentos** — porque a média de dois setores diferentes engana; cada um precisa de análise própria
