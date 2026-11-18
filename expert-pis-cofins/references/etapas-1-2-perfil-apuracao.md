# Etapas 1 e 2: perfil da empresa e apuração

## ETAPA 1 — Perfil da Empresa (Atividade Real)

**NÃO definir atividade pelo CNAE.** O CNAE é cadastral, pode não refletir a operação real.

1. Ler consulta 967 — dados cadastrais, filiais, CNAEs
2. Ler saídas (047) — agregar por CFOP, registro, natureza
3. Ler entradas (037) — agregar por CFOP, tipo item, natureza de crédito
4. **Conclusão:** a atividade real é definida pelo que entra e pelo que sai

Verificar:
- Quais registros predominam nas saídas (D200=transporte, C100=mercadoria, A100=serviço)
- Se há receitas mistas (cumulativo + não-cumulativo)
- Quantas filiais ativas, quais CNPJs

**Filiais novas:** Identificar primeiro mês de cada filial na 037. Filiais com gap entre SPED Fiscal e EFD-Contribuições são foco de oportunidade.

### Contexto Financeiro (ANTES de buscar oportunidades)

Extrair da apuração PIS/COFINS e confrontar com DARF ANTES de iniciar as etapas de oportunidade:

1. **Quanto a empresa deve por ano** — somar PIS + COFINS a recolher por ano
2. **Quanto pagou** — confrontar com DARFs do e-CAC (códigos 6912 PIS NC e 5856 COFINS NC)
3. **Proporção de saídas não tributadas** — CST 04/06/07/08/09 vs CST 01/02. Se > 50% não tributada → perfil cesta básica/monofásico (impacta diretamente oportunidade de crédito)
4. **Crédito acumulado?** — se empresa tem saldo credor recorrente + saídas não tributadas → pode caber PER/DCOMP (ressarcimento/compensação)
5. **Meses excluídos** — listar os meses zerados/faltantes identificados na ETAPA 0

O analista precisa desse contexto para calibrar expectativas. Se a empresa paga R$ 50K/ano de PIS+COFINS, uma oportunidade de R$ 500K é irreal. Se tem 60% de saídas não tributadas, os créditos são naturalmente limitados.

**Saída:** Apresentar perfil + contexto financeiro ao usuário para validação.

## ETAPA 2 — Apuração PIS/COFINS

Ler arquivos de apuração (004/005) — estrutura mensal com ~350 linhas x 58 colunas (meses).

**Linhas-chave a extrair (PIS — referência, COFINS tem offsets diferentes):**
- R20: Valor Total das Receitas
- R23: Receita COM Incidência
- R24: Receita SEM Incidência
- R47: Base da Contribuição Apurada
- R104: Débito Não Cumulativo
- R106: Base de Cálculo dos Créditos
- R244: (+) Valor dos Créditos
- R295: (-/+) Ajustes dos Créditos
- R300: Crédito Disponível
- R329: PIS/COFINS a Recolher

**IMPORTANTE:** As linhas da COFINS têm offsets DIFERENTES do PIS. Ler os labels (coluna A) para mapear corretamente.

**Créditos por Natureza (seção 9 da apuração):**
- Nat 01: Revenda
- Nat 02: Insumo bens
- Nat 03: Insumo serviços
- Nat 04: Energia elétrica
- Nat 05: Aluguéis prédios
- Nat 06: Aluguéis máquinas
- Nat 07: Armazenagem/frete venda
- Nat 09: Depreciação ativo
- Nat 10: Ativo aquisição
- Nat 11: Edificações
- Nat 12: Devolução vendas
- Nat 13: Outras operações
- Nat 14: Subcontratação transporte

**Alertas automáticos:**
- Natureza com valor ZERO que deveria ter (energia, aluguel para empresa com filiais)
- Natureza 01 (revenda) alta sem receita correspondente de venda
- Natureza 13 (outras) alta — investigar o que está dentro
- Ajustes de crédito altos — investigar M110/M510
- Diferença entre receita e base de contribuição — pode ser exclusão ICMS

**Saída — Visões obrigatórias da ETAPA 2 (apresentar nesta ordem):**

**DÉBITOS/RECEITAS:**
1. Lançamentos por Registro (C100/C170, C100/C175, F100) — sempre com linha de **TOTAL**
2. Valor Operacional por CST (01, 02, 04, 06, 08, 09) com % do total
3. Tipo de Contribuição/Alíquotas aplicadas (básica 1,65/7,60 vs diferenciada 0,65/4,00 vs outras)
4. Saídas COM incidência por registro e CFOP principal
5. Saídas SEM incidência por registro e CFOP principal
6. (-/+) Ajustes da Contribuição — **mesmo que zero, documentar** (seção 8 da apuração)

**Quando houver alíquota diferenciada (0,65%/4,00%):** investigar a fonte NA MESMA ETAPA. Verificar F100 nas saídas. Se receitas financeiras → confirmar Decreto 8.426/2015. Se outra natureza → documentar. Não deixar como "possivelmente".

**CRÉDITOS:**
7. **Registro x Natureza cruzado (pivot)** — dentro de cada registro, quais naturezas foram creditadas. Formato:
   - C100/C170: Nat 01 (revenda), Nat 02 (insumo), Nat 12 (devoluções)
   - C500: Nat 04 (energia)
   - D100: Nat 01, Nat 03, Nat 14
   - F100: Nat 04, Nat 05, Nat 06, Nat 07, Nat 14
   - F120: Nat 11 (edificações)
   - F130: Nat 10 (ativo aquisição)
8. CST dos créditos (50 = crédito MI, 60 = crédito presumido, 73 = alíquota zero)
9. CFOP das entradas COM incidência, ordenado por valor decrescente
10. **Painel mensal:** Período x Alíquota COFINS x Alíquota PIS x Base Cálculo COFINS x Crédito PIS+COFINS. Extrair da consulta 018 (C100/C170/0200). Destacar meses com alíquota divergente.
11. **Top 30 Fornecedores** por base de crédito (extrair da 018): Nome Participante, Base COFINS, Crédito PIS+COFINS, Qtd Itens
12. Créditos apurados por Natureza com valores PIS + COFINS separados e total

**AJUSTES:**
13. M110/M510 — estornos e acréscimos com cálculo do ajuste líquido
14. Crédito Disponível = Créditos brutos + Ajustes
15. Resultado: Débito - Crédito = A Recolher. DARF pago (e-CAC). Diferença.

**IMPORTANTE sobre divergência DARF:** usar UM ÚNICO valor de divergência DARF em todo o parecer. Calcular a divergência AJUSTADA (excluindo DARFs fora do período analisado) e usar esse valor em todas as seções. Não apresentar valor bruto em uma seção e ajustado em outra.

Validar com usuário.
