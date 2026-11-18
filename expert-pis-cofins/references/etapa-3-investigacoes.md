# Etapa 3: investigações específicas

## ETAPA 3 — Investigações Específicas

### 3.1 Ajustes M110/M510
Se houver ajustes de crédito relevantes:
1. Verificar CNPJ — é da matriz ou filial?
2. Extrair mês a mês com base implícita (÷1,65% PIS / ÷7,60% COFINS)
3. Verificar código do ajuste e descrição
4. **Agregar M510 por CFOP de origem** (col 21 = Descrição Ajuste contém CFOP): classificar 5202/5411/6202/6411 = devolução (estorno correto), 5927 = lançamento de valor (avaliar se crédito deve ser mantido), 5949 = outras saídas. Isso alimenta o mapa anti-duplicação da ETAPA 4.
5. Cruzar com exclusão ICMS (032) para ver se correlaciona
6. Cruzar com 865 (oportunidades) para ver se cobre

### 3.1B Abertura Completa do F100 (OBRIGATÓRIO)
O F100 é um registro genérico onde pode estar "escondido" qualquer tipo de crédito. Precisa ser decomposto ANTES da ETAPA 4 para evitar dupla contagem.

1. Filtrar todos os registros F100 na 037 (col Registros = "F100")
2. Decompor por Natureza usando a apuração (M100/M500) — quais naturezas (04, 05, 06, 07, 14) foram creditadas via F100
3. Verificar se os registros F100 têm descrição (compliance — EFD exige descrição)
4. **Gerar "Mapa de Cobertura F100":** tabela mostrando Base F100 por natureza e impacto na ETAPA 4
5. **CONCLUSÃO OBRIGATÓRIA:** "Há insumo (Nat 02/03) no F100? Se NÃO → oportunidade da 865 está intacta. Se SIM → descontar da oportunidade."

O F100 nas SAÍDAS também deve ser investigado — pode conter receitas financeiras (alíquota diferenciada) ou aluguéis recebidos.

### 3.1C Detecção de Alíquotas Anômalas (OBRIGATÓRIO)
Processar a consulta 018 (C100/C170/0200) para identificar itens com alíquota divergente:
1. Filtrar entradas onde alíquota PIS (col 75) ≠ 0 E ≠ 1,65, OU alíquota COFINS (col 81) ≠ 0 E ≠ 7,60
2. Listar cada anomalia com: período, fornecedor, item, NCM, alíquota encontrada
3. Classificar: "Alíquota zero PIS legítima (NCM cesta básica)" vs "ERRO de parametrização"
4. Erros de parametrização → alerta de compliance com instrução para corrigir na EFD

### 3.2 Natureza 13 (Outras Operações)
Abrir por fornecedor + mês. Classificar cada fornecedor:
- Pedágio (Sem Parar, Roadcard) → OK, vinculado
- Metalúrgicas/construção → Edificação (reclassificar)
- Consultoria/advogado → RISCO (administrativo)
- Recapagem pneus → OK, insumo
- TI/software → AMARELO

### 3.3 Natureza 01 (Revenda) quando não há venda
Investigar se os itens classificados como revenda são realmente revenda ou se é erro de natureza.
**Tratar pela essência, não pela natureza lançada.** A natureza errada é alerta de compliance, não muda o direito ao crédito.

### 3.4 NCM Genéricos (00000000)
Não olhar NCM nem descrição — ir direto ao fornecedor.
- Se é posto de combustível → combustível
- Se é metalúrgica → estrutura/manutenção
- Se é escritório de advocacia → RISCO (administrativo)
- Se é pessoa física → RISCO (Art.3,§3,I — vedado)
- Se valor fixo mensal recorrente → pode ser aluguel (Nat 05 que está faltando)

### 3.5 Exclusão ICMS (032)
Verificar:
- A empresa JÁ exclui ICMS dos débitos? (BC Informada < Vlr Operacional)
- Qual o gap? (ICMS não excluído = oportunidade)
- Qual o valor sem SELIC (pagamento não confirmado)

### 3.6 Energia Elétrica (015)
Se consulta vazia: a empresa NÃO escritura energia. Solicitar contas ao cliente.
Se tem dados: verificar se todos os medidores/filiais estão contemplados.
