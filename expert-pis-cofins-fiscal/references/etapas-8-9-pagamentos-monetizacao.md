# Etapas 8, 8B e 9: pagamentos, monetização e conciliação

## ETAPA 8 — Conciliação de Pagamentos (029/031)

Se disponível:
1. Extrair PIS e COFINS a pagar da apuração, mês a mês
2. Filtrar DARFs por código de receita: 6912 (PIS NC) e 5856 (COFINS NC)
3. **Excluir DARFs fora do período analisado** (ex: pagamentos de competências anteriores ao início da análise)
4. **Calcular o VALOR LÍQUIDO PAGO de cada DARF — REGRA OBRIGATÓRIA:**
   - **Valor Líquido = Vlr Principal (col R) − Vlr Restituído (col J)**
   - **NÃO usar `Vlr Total`** (col U) — Vlr Total inclui juros e multa, que são acessórios e não são contribuição. Confrontar a contribuição declarada contra principal pago é o que importa.
   - **NÃO usar `Vlr Líquido`** (col V) sem antes confirmar a fórmula da planilha — em algumas extrações `Vlr Líquido` já vem calculado, em outras não. Sempre recalcular como `Principal − Restituído`.
   - DARF com `Vlr Restituído > 0` significa que parte do principal foi devolvida ao contribuinte (restituição/compensação retroativa) — o pagamento efetivo é o líquido.
5. Confrontar declarado (apuração) vs pago líquido (DARF) — calcular divergência AJUSTADA por competência e por ano
6. **Usar UM ÚNICO valor de divergência em todo o parecer.** Não apresentar valor bruto em uma seção e ajustado em outra. A divergência ajustada (com líquido) é o valor oficial.
7. Diferenças: pagou mais (restituição já reflete na fórmula), pagou menos (risco/débito em aberto), não pagou (passivo)
8. Verificar se há pagamento com juros/multa (indica atraso) ou via PER/DCOMP (compensação — pode explicar parte da divergência)

## ETAPA 8B — Estratégia de Monetização das Oportunidades (OBRIGATÓRIO)

**Crédito identificado ≠ dinheiro disponível.** Toda oportunidade precisa de um caminho explícito até o caixa do cliente. Esta etapa decide, por oportunidade, qual mecanismo é viável.

### 8B.1 Os 3 caminhos de monetização

| Caminho | Mecanismo | Restrição | Velocidade |
|---|---|---|---|
| **(a) PER/DCOMP — Restituição** | Pedido de restituição em dinheiro até o teto efetivamente pago em DARFs | Limitado ao Vlr Líquido pago em DARFs PIS NC (6912) + COFINS NC (5856) na janela | Rápida — semanas a meses |
| **(b) Saldo credor / compensação** | Crédito abate débito mensal de PIS/COFINS futuro | Depende de débito mensal recorrente. Encerra junto com o regime em 12/2026 | Mensal, distribuído |
| **(c) Ressarcimento em dinheiro** | PER/DCOMP de ressarcimento (sem que tenha sido pago em DARF) | Tipicamente cabe quando saldo vincula-se a receita não-tributada / exportação. Para créditos básicos, usar (b) primeiro. | Lenta — meses a >1 ano |

### 8B.2 Cálculo dos limites

**Teto PER/DCOMP imediato (caminho a):**
- Soma do `Vlr Líquido = Principal − Restituído` da 031 na janela analisada, filtrado por código DARF (6912 PIS NC + 5856 COFINS NC)
- Esse é o piso superior do que pode ser restituído imediatamente

**Capacidade de consumo via saldo credor (caminho b):**
1. Calcular **média 6 meses** do PIS+COFINS a recolher (campo `a_recolher_nc` da apuração, últimos 6 meses fechados)
2. Calcular **meses futuros até 12/2026** (DEZ/2026 é o último mês do regime — depois IBS/CBS)
3. **Capacidade = média × meses futuros**

**Excedente:**
- `Excedente = Crédito identificado − Teto PER/DCOMP − Capacidade saldo credor`
- Se `> 0` → recomendar caminho (c) para o saldo. Se a empresa não tem perfil de receita não-tributada, alertar que ressarcimento em dinheiro pode demorar > 1 ano.

### 8B.3 Decisão por oportunidade

Construir matriz "Decisão por Oportunidade" (uma linha por oportunidade) com:
- Valor total
- Caminho recomendado (a / b / c ou combinação)
- Justificativa (crédito de tese vs crédito básico, prazo, perfil de receita)

**Heurística padrão:**
- **Teses** (Tema 69, Tema 1125) → caminho (a) até o teto + (c) o excedente. Súmula CARF 231/2025 viabiliza administrativamente o Tema 1125.
- **Créditos básicos** (energia, aluguel, fretes, Simples Nacional, imobilizado) → caminho (b) — abate débito mensal.
- **Excedente acima do teto + capacidade** → recomendar (c), sinalizar prazo IBS/CBS.

### 8B.4 Alerta sobre prazo IBS/CBS

**O regime PIS/COFINS encerra em 12/2026** (transição para IBS/CBS — Reforma Tributária). Saldos credores **NÃO consumidos** até essa data têm aproveitamento incerto na nova sistemática (depende de regulamentação complementar). A skill deve:

1. **Sinalizar com ⏰** todo capítulo de monetização
2. Recomendar **priorizar PER/DCOMP e ressarcimento em dinheiro** sobre acúmulo via saldo credor — se o saldo é grande, melhor liquidar antes de DEZ/2026
3. **Calcular o gap:** se `Capacidade < Excedente`, registrar quantos R$ ficam expostos ao risco de aproveitamento incerto

### 8B.5 Capítulo no parecer Word

Capítulo dedicado "**Estratégia de Monetização das Oportunidades**" com 3 sub-seções:
- **X.1 Teto de Restituição Imediata** — tabela DARF PIS + COFINS líquido pago, total
- **X.2 Capacidade de Consumo via Saldo Credor** — tabela últimos 6 meses + média + projeção até 12/2026
- **X.3 Plano de Monetização** — tabela 4 linhas: Teto PER/DCOMP / Saldo credor / Ressarcimento / Total identificado, com observação por linha

E uma **matriz de decisão por oportunidade** apontando qual caminho vai cada uma.

### 8B.6 Excel de evidência: `OP_NN_Estrategia_Monetizacao.xlsx`

6 abas:
1. Resumo (espelho do capítulo)
2. Pagto_DARF_031 (mês a mês)
3. Media_6m (últimos 6 meses fechados)
4. Projecao_122026 (mês a mês futuro até DEZ/2026 com saldo decrescente)
5. Decisao_Por_Oportunidade (matriz)
6. Memoria_Calculo

## ETAPA 9 — Conciliação 037 × Apuração

Validação fundamental:
1. Somar créditos PIS da 037 por mês → comparar com M100 (valor do crédito)
2. Somar créditos COFINS da 037 por mês → comparar com M500
3. Se bate (diff < 0,5%): tudo que está na 037 entra na apuração
4. Se não bate: investigar o que entra/sai por fora
