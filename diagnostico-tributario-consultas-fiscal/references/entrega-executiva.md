# Padrão de entrega executiva

Leia antes de montar o Sumário e de escrever o e-mail. O padrão visual das abas está em `planilha.md`; aqui ficam o
conteúdo e os critérios de comunicação. O padrão é um só para todos os clientes: não crie modelo por empresa.

## 1. Tudo sai do motor

O Sumário, o Termo e as abas de evidência são gerados por `diagnosticar.py` → `apresentar.py`. Mudou um valor, um texto
ou uma linha? Mude a base, os recortes ou a especificação e gere de novo. **Não edite o arquivo entregue à mão**: a
edição direta tira o Sumário do padrão, descola o arquivo do registro e some na próxima montagem. Se o padrão pedir
algo que o motor ainda não faz, não improvise no arquivo: entregue o que o motor gera, registre a limitação e avise o Diego.

## 2. O que compõe a entrega

| Peça | De onde sai |
|---|---|
| Sumário Executivo, com as abas de evidência | `apresentar.py` (linhas e evidências da especificação) |
| Carteira de oportunidades | `carteira.md` e `carteira.json` da versão (`diagnosticar.py`) |
| Classificação e viabilidade | `carteira.<id>.natureza`, `monetizacao`, `prescricao` |
| Pendências documentais | quadro de pendentes do Sumário e seção 4 do e-mail |
| Termo de Autorização | `apresentar.py` + `conferir_termo.py` |
| E-mail ao parceiro | skill `email-diagnostico-tributario`, a partir da versão e da carteira |

O Sumário começa pelas oportunidades, na ordem de prioridade da carteira (prazo que vence primeiro, depois pacificado,
confirmado e valor). Riscos vêm depois e só os que pedem decisão do cliente. Risco que a empresa já assumiu por decisão
própria não vira linha: uma frase nas limitações.

## 3. As seis respostas de cada oportunidade

| Pergunta do cliente | Onde responde |
|---|---|
| O que encontramos? | `linhas[].item` (título do fato) e primeira frase de `situacao` |
| Quanto representa? | valor da linha, igual ao da aba e ao do registro |
| Por que existe o direito? | base legal da linha e `carteira.<id>.fundamento` |
| Como comprovamos? | aba de evidência: tabela, **Fonte**, **Cálculo**, **Verificação** |
| Como recuperamos? | `carteira.<id>.monetizacao.como` (vai ao e-mail; na planilha, só a via em uma frase, sem roteiro) |
| O que falta para aproveitar? | `monetizacao.condicao`, `pendencia` e documentos a enviar |

Se uma das seis ficar sem resposta, a oportunidade não está pronta para o Sumário.

## 4. Classificação que vai ao cliente

- **Só duas palavras: Pacificado ou Não pacificado.** Não use risco baixo, médio ou alto para oportunidade (o grau
  fica interno). Não pacificado depende de ação judicial, aparece assim no Termo e nunca nasce autorizado.
- **Validação do valor:** Confirmada, Estimada (pendente de validação) ou A apurar. Estimada e a apurar ficam fora do
  total confirmado.
- **Realização:** direta ou condicionada. Condicionada diz de que decisão de terceiro depende (compensação em análise,
  homologação do crédito de origem).
- O total se chama pelo que soma. Não rotule de "confirmado" um total que traz item estimado ou não pacificado sem
  abrir a composição.

### Quatro dimensões, sempre separadas

| Dimensão | Pergunta | De onde vem |
|---|---|---|
| Situação jurídica | O direito está pacificado? A empresa já tem ação ou título? | `natureza` e `verificacao_judicial` |
| Risco de realização | O valor está validado? Depende de decisão de terceiro? Com que prova? | validação, realização e `prova` da composição |
| Potencial econômico | Quanto é, quanto era bruto e o que ficou fora? | valor e composição |
| Monetização | Por qual via, absorvido por qual grupo de débito, até quando? | `monetizacao` e `prescricao` |

`carteira.md` traz as quatro em colunas e, para as teses, o quadro: tese, processo localizado, situação, potencial, caminho e próxima ação.
Não funda as dimensões numa palavra só: tese pacificada pode ter realização condicionada, e crédito provado pode depender de ação.

### Estimada na tabela principal

A estimada com valor e evidência pode ir à tabela principal: liste-a em `linhas` do layout, com a sua aba. Ela sai marcada na coluna de
classificação ("estimada, fora do total"), não entra no total confirmado nem no Termo, e deixa de aparecer no quadro inferior. Uma linha
não mistura confirmada com estimada.

## 5. Texto para quem não acompanhou a análise

O leitor é o cliente ou o parceiro, não quem fez a conta. Releia cada texto como alguém que nunca viu a pasta.

- **Explique o documento antes de usá-lo como prova.** Em vez de citar "despachos decisórios de saldo negativo", diga o
  que são e por que provam: "ao analisar os pedidos de crédito da empresa, a Receita conferiu, fonte por fonte, o imposto
  retido; essa conferência confirma que a retenção foi recolhida".
- **Sem identificador interno, nome de coluna ou de arquivo de trabalho.** `conferir_entrega.py` reprova.
- **Colunas com nome de gente:** "Retenção disponível", não `Retencao_disponivel`.
- **Diga o que falta com nome e finalidade:** qual documento, de quem, para conferir o quê. "Falta confirmação" sozinho
  não informa; e não peça à empresa a prova que é dever de terceiro.
- **Uma frase por ideia, número com unidade e período, sigla explicada na primeira vez.**

## 6. Evidência que sustenta o valor

- **Cada linha do Sumário tem a sua aba, e a aba prova o valor daquela linha.** Duas linhas não dividem a mesma aba, e
  aba que só mostra o resíduo de outra não é evidência.
- **Prova documental se mostra documento a documento:** número, data, valor e situação de cada declaração, guia ou
  nota, com a marca do que entra e do que não entra na soma. Para pagamento, mostre também se a guia já foi usada em
  pedido anterior.
- **Cálculo em fórmula**, do dado de origem ao valor final, e não número digitado.
- **O que ficou fora aparece:** as parcelas que não contam (composição) ficam na aba ou na verificação, com o motivo.
- **Fonte, Cálculo e Verificação** dizem, nesta ordem: de onde veio cada dado e quando foi coletado; a conta em uma
  frase; o que foi cruzado, o resultado, e o que ainda depende de terceiro.

## 7. E-mail ao parceiro

Segue o modelo da skill de e-mail. A seção de oportunidades traz, para cada uma, as seis respostas em texto corrido e
simples, com a forma de recuperar e o grupo de débito que absorve o crédito. A seção de capacidade de monetização traz
os débitos por grupo. Os totais e os valores são os da carteira; todas as oportunidades com valor aparecem.

## 8. Fechamento

1. Revisão independente, uma rodada (`revisao-independente.md`), com os apontamentos em `revisao_independente.json`.
2. Correções objetivas, pelo motor.
3. `python -I scripts/conferir_entrega.py "<versão>" --email "<E-mail.html>" --sumario "<Sumário oficial>"`: cobertura
   completa, linguagem, nenhuma oportunidade omitida no e-mail, revisão tratada e Sumário igual ao que o motor montou. Com falha, a entrega não sai.

## Valor identificado, via de monetização e prazo (19/11/2026)
No Sumário e no e-mail são três informações distintas, nunca um número só: **valor identificado**, **valor com via de
monetização demonstrada** e **prazo estimado de realização**. O quadro de estimadas e a apurar traz a perspectiva de cada
linha na coluna de efeito; o e-mail traz, por linha, a via (demonstrada, a verificar, sem uso demonstrado hoje) e o prazo.
Oportunidade registrada sem perspectiva de uso continua visível, com o motivo e a condição de retomada, não gera pedido de
documento e não entra em soma apresentada como monetizável. Estimativas seguem sem subtotal conjunto.
A frase da perspectiva também entra na situação das linhas da tabela principal, inclusive das estimadas. Prazo só com as
premissas (janela dos últimos 6 meses completos, capacidade média, créditos existentes e fila do mesmo tributo e via); sem
perspectiva, "prazo não demonstrado", nunca uma data. A defasagem da última apuração disponível é sinalizada.


## Estratégia consolidada por tributo (21/11/2026)

“Via e prazo” pertence ao tributo: PIS/COFINS, IRPJ/CSLL, Previdenciário, ICMS e IPI. Grupos de despesa mostram prova, competência, valor, uso anterior, impedimento e documento que destrava cada parcela. A estratégia não se repete por nota ou cartão.

Registrar `painel.estrategia_tributos`: composição sem dupla contagem, pagamentos individualizados, pedidos e decisões datadas, débitos livres, ressarcimento por trimestre de origem e capacidade líquida dos seis meses completos. Separar crédito novo, saldo já pedido, pagamento e destino. Soma de referências condicionadas não é crédito confirmado. A seleção editorial não muda a classe técnica.

Cada rota informa conclusão documental, prova, valor alocado e condição/prazo. Dado não demonstrado fica nulo. Não alocar estimativa; não reutilizar o mesmo recurso em dois tributos; não contar DCOMP já vinculada como débito livre. “Em análise” não prova cancelabilidade, e “análise concluída” não prova homologação ou pagamento. Conferir intimação, decisão, consumo e restituição de cada pedido. Cancelamento pode reabrir o débito; não equivale automaticamente a restituição.

Crédito extemporâneo mantém período de origem. Ausência de pedido em trimestre recente não autoriza deslocar crédito antigo. Receita não tributada não equivale a alíquota zero: conferir CST, hipótese legal, rateio e pedidos por trimestre. Não estimar prazo de caixa sem capacidade líquida ou andamento documental.

O módulo `estrategia_tributos.py` alimenta o painel e o e-mail a partir da seleção do respectivo canal. As composições recalculam por parcela. Antes de entregar, conferir rotas visíveis, prova individual, persistência e geração real. Não preencher lacunas com conclusão favorável. Identificar o documento exato e a parcela dependente.


Antes de concluir duplicidade, comparar CNPJ, código completo/extensão, PA, periodicidade (mensal versus 13º), vencimento e principal. Coincidência do código-base e mês não basta. Aplicar o mesmo limite líquido ao recurso em todas as rotas e tributos. Valores de oportunidade do e-mail e documentos pendentes devem acompanhar as parcelas selecionadas; contexto histórico de pagamentos/saldos é rotulado e não entra na soma selecionada.
