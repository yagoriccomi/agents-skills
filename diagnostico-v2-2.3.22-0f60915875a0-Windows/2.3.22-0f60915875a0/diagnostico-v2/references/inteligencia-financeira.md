# Inteligência financeira e estratégia tributária (Diego, 25/11/2026)

A skill lê o efeito econômico das oportunidades sobre a operação, a liquidez, o capital de giro e o endividamento, com a
visão de um diretor financeiro. Não substitui a decisão do Diego e não muda classe, natureza, grau ou valor de nenhum
achado: acrescenta a leitura econômica para a decisão estratégica.

## 1. Diagnóstico econômico-financeiro (automático na preparação)

`scripts/perfil_financeiro.py` (etapa `perfil_financeiro` do `preparar.py`) lê o ECD da base e grava
`_Análise das consultas/perfil_financeiro.json` e `.md`, por ano:

- dívida bancária no início e no fim;
- despesas financeiras bancárias, sem JCP e sem taxa de administradora de cartão;
- custo implícito, igual às despesas financeiras divididas pela dívida média;
- disponibilidades;
- passivos tributários no balanço;
- juros e multas sobre tributos;
- receita e resultado aproximados.

Cada conta usada aparece com o valor, porque a classificação é feita pela descrição da conta: confira antes de usar.

Sem dívida no período, o custo é "não identificável". Nesse caso:
- não use taxa de mercado nem taxa média setorial no lugar;
- registre a lacuna;
- peça ao cliente o contrato ou o extrato do empréstimo, se a decisão depender disso.

Empresa com perfil que pede análise mais funda (tese relevante não pacificada) entra na nota da carteira. Exemplos:
- dívida bancária relevante com custo alto;
- passivo tributário com juros e multas;
- caixa baixo frente ao potencial das teses.

## 2. Quando fazer a análise econômica

Faça a análise para toda tese **não pacificada relevante** (a partir de R$ 100.000) que tenha **via juridicamente
sustentável**: ação judicial, consulta ou outra via legal demonstrada.

- Sem análise, a validação dá o aviso `ANALISE_ECONOMICA_AUSENTE`.
- Hipótese juridicamente impedida não tem análise de viabilidade: o valor é teórico.

## 3. Premissas (`carteira.<id>.analise_economica.premissas`) — nada é presumido

| Premissa | Origem aceitável |
|---|---|
| `valor_principal` | o principal do achado, sem Selic |
| `horizonte_anos` | simulação; use 4 anos como referência mínima, sem presumir duração do processo, cobrança ou desconto |
| `selic_anual {taxa, fonte}` | taxa publicada pelo BCB/RFB na data da análise; a mesma regra atualiza o crédito e o débito |
| `custo_capital_anual {taxa, fonte}` | `perfil_financeiro.json` (ano e contas citados) ou contrato de empréstimo; `null` se não comprovado |
| `cenarios [{nome, probabilidade, fracao_recuperada, ano_caixa}]` | êxito integral, êxito parcial e perda; probabilidades somam 1 e vêm da análise jurídica registrada (argumentos a favor e contra); `ano_caixa` é o momento **legal** do caixa (ex.: compensação só após o trânsito em julgado, art. 170-A do CTN) |
| `perda {principal_exigivel, multa_percentual, fonte_multa, ano_exigencia}` | o que seria exigido na perda (crédito já usado e glosado). Multa legal cheia (mora 20%; ofício 75%, qualificada 150%, conforme a conduta) com o dispositivo citado. **Cenário conservador: sem desconto e com pagamento integral.** |
| `custos {honorarios_percentual_exito, custas, garantia_percentual_anual, fonte}` | contrato, tabela de honorários, custas do tribunal, cotação de seguro-garantia |
| `transacao {elegivel, desconto_percentual, fonte}` | só quando a empresa for elegível a edital vigente; é informativa e nunca entra no cenário conservador |

## 4. Cálculo e apresentação

O cálculo é feito por `scripts/analise_economica.py`, que o `carteira.py` executa a partir das premissas. Ele produz:

- fluxo de caixa por cenário e por ano;
- VPL de cada cenário ao custo de capital e o VPL esperado ponderado;
- valor esperado nominal;
- exposição na perda (principal, multa e Selic até a exigência);
- cenário conservador;
- comparação com o financiamento equivalente (custo de oportunidade).

Faça a sensibilidade variando probabilidade e prazo em cenários adicionais.

No PF, a análise aparece no quadro "Viabilidade econômica (análise interna, fora do Sumário)", com o resumo de cada
tese. O Sumário principal não recebe a análise.

## 5. Limites que não mudam

- **Crédito indevido:** a vantagem econômica nunca autoriza constituir ou usar crédito juridicamente indevido.
- **Financiamento:** não homologação provocada de propósito, ou transação futura, nunca é tratada como mecanismo
  garantido de financiamento.
- **Taxas:** não se inventa taxa de juros nem condição financeira; premissa sem fonte é erro de cálculo
  (`CARTEIRA_ANALISE_ECONOMICA_INVALIDA`).
- **Autorização:** a seleção de uma tese para apresentação não é autorização de compensação. O Termo continua só com
  tese pacificada autorizada.


## 6. Monetização na entrega comercial

O Painel Final e o e-mail mostram 12 competências fechadas e os seis meses mais recentes, ancorados na data da carteira.
A apresentação reaproveita a apuração do papel de capacidade e a conciliação de guias, declarações e PER/DCOMP.
Valores de fontes diferentes para o mesmo fato ficam lado a lado. Séries incompletas mostram a cobertura disponível.
Para publicar capacidade líquida, informe em `capacidade` o tributo, a via e `base_debito: "bruta"` no bloco mensal conciliado.
Deduções, compensações e créditos concorrentes são abatidos uma vez. Capacidade histórica não é garantia de uso futuro.

O cenário A apresenta a recuperação sem uso nos passivos. O cenário B usa somente os riscos aprovados para o e-mail e
marcados para simulação por solicitação do cliente. Use a alocação já existente em `estrategia_tributos.rotas`.
Para dar destino ao crédito em um passivo, o recurso informa o cartão `risco`, o identificador estável `debito_id`,
`compatibilidade_comprovada`, o `fundamento` e as `provas`, além do limite líquido. A alocação usa parcela confirmada.
Duas referências ao mesmo débito ou créditos incompatíveis com a conciliação não entram no cálculo do cenário.
Registre `regularizacao.desembolso` com `prova_desembolso` e as `obrigacoes` a corrigir no próprio cartão do risco.
O prazo exige capacidade mensal recorrente comprovada na via do crédito, considerada a base confirmada remanescente.

A seleção é de planejamento. Execução de compensação, pedido, parcelamento, escrituração ou medida judicial exige
validação e autorização próprias. Sem prova da via, o e-mail mostra o próximo passo e a condição pendente.
