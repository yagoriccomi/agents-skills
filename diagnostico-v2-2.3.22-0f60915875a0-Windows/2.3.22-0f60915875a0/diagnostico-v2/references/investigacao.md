# Método de investigação: da hipótese ao crédito recuperável

Leia antes de propor o lote (passo 7 do fluxo) e sempre que uma oportunidade tiver valor relevante. As consultas do MA
(camada 1) mostram o que foi parametrizado para aparecer. As maiores oportunidades costumam estar fora delas: retenção
sofrida e não deduzida, débito quitado duas vezes, saldo parado, tese do setor. A camada 2 existe para que ninguém
precise pedir "procure mais": ela é obrigatória e o gate cobra.

## Índice
1. Conhecer a empresa antes de procurar crédito
2. Camada 2: a matriz de famílias
3. O ciclo de cada hipótese
4. Regras de prova
5. O que conta no valor (composição)
6. Monetização: como o crédito vira dinheiro
7. O que fazer sem perguntar, e quando parar
8. Foco: o que não investigar
9. Como registrar
10. Amplitude da descoberta, teses obrigatórias e hipóteses impedidas
11. Procedimentos permanentes da caso de referência
12. Evidência sobre o BAT e um item por assunto

## 1. Conhecer a empresa antes de procurar crédito

O crédito nasce do que a empresa faz, de como é tributada e de como paga. Sem esse retrato, a busca vira lista genérica.
Complete `contexto.md` (passo 1b) e o `perfil` da especificação com:

- **Atividade efetiva e receitas:** o que vende, a quem (pessoa jurídica privada, órgão ou estatal, pessoa física), com
  que contrato. Quem paga define quem retém.
- **Regime, por período:** forma de tributação do IRPJ e regime de PIS/COFINS em cada ano; benefícios em uso.
- **Despesas e folha:** principais custos, porte da folha, cessão de mão de obra.
- **Como paga:** quanto recolhe por mês e por grupo (previdenciário, PIS/COFINS, IRRF, IRPJ/CSLL) e quanto quita por
  compensação. Isso mede a capacidade de absorver crédito.
- **Histórico de compensações:** que créditos já pediu, em que situação estão, o que foi negado.
- **Processos administrativos e judiciais:** o que a empresa já discute. Decisão já tomada por ela não se rediscute (seção 8).

## 2. Camada 2: a matriz de famílias

`references/familias_oportunidades.json` lista as famílias que toda empresa tem de ter investigadas (retenções sofridas,
pagamentos indevidos, créditos não tomados, saldos parados, classificação, teses de base, IRPJ/CSLL, previdenciário,
benefícios, acessórios, economia futura). Cada família traz a pergunta, o gatilho, as fontes, o cruzamento obrigatório,
a contraprova, o que não conta e as vias de recuperação.

```
python -I scripts/familias.py propor "<especificacao.json>"     # esqueleto com a pergunta e as fontes de cada família
```

Dê um estado a cada uma na chave `familias` da especificação:

| Estado | Quando | Exige |
|---|---|---|
| `investigada` | gerou achado (confirmado, estimado, a apurar, risco, ou cancelado com motivo) | `achados: [ids]` |
| `sem_achado` | testada e nada encontrado | `verificacao {criterio, resultado, referencia}` |
| `inaplicavel` | a lei ou a atividade afasta | `motivo` estruturado (regime, atividade ou requisito legal) |
| `nao_investigada` | ainda não olhada | `pendente {descricao, destrava}`; deixa a versão preliminar |

Falta de documento não torna a família inaplicável nem sem achado. Se há indício e falta o dado, registre a
oportunidade como `a_apurar` (com o dado que destrava) e a família fica `investigada`. `TESE_OUTRAS` e `BENEF_FISCAL`
exigem pesquisa de verdade (legislação, repetitivos, repercussão geral, soluções de consulta do setor), com a fonte e a
data na verificação: a situação dos temas muda.

Família que tem script (`_script` no esqueleto) começa por ele: `retencoes_efd.py`, `iss_base.py`, `ecf_dctf_darf.py`.
O script dá o indício quantificado; o valor da oportunidade sai do ciclo abaixo.

## 3. O ciclo de cada hipótese

Hipótese → Evidência → Cruzamento → Fundamento → Quantificação → Validação → Monetização → Conclusão. Não pule etapa
e não devolva a pergunta ao Diego no meio: cada etapa tem uma saída mínima, e a seguinte é sempre sua.

| Etapa | Pergunta | Saída mínima |
|---|---|---|
| Hipótese | Que direito, e por que esta empresa o teria? | Uma frase com o fato gerador do crédito |
| Evidência | Onde o fato aparece? | Fonte primária lida inteira ("N de M documentos") |
| Cruzamento | Uma segunda fonte independente confirma? | Mesma grandeza em outra camada; divergência explicada |
| Fundamento | Que norma e que precedente sustentam? | Texto conferido na fonte oficial, ou dito que não foi; o precedente alcança o caso? |
| Quantificação | Quanto, mês a mês? | Fórmula à vista, só nos períodos em que o tributo foi devido, dentro dos 5 anos |
| Validação | O valor sobrevive à contraprova? | Composição: situação de cada parcela; sobreposições; o que a empresa já fez |
| Monetização | Como vira dinheiro, e até quando? | Via, o que precisa ser feito, quem absorve, data-limite |
| Conclusão | Qual o destino? | Confirmada, estimada, a apurar ou cancelada com motivo; texto para o cliente |

Desconfie do próprio resultado antes de fechar: procure o fato que derrubaria o valor (a contraprova da família) e
confira-o. Valor relevante que só tem uma fonte ainda é hipótese.

## 4. Regras de prova

- **Três camadas.** Escrituração fiscal (o que a empresa declarou), contabilidade e financeiro (o que aconteceu: razão,
  recebimento pelo valor líquido, pagamento), e terceiro (fonte pagadora, Receita: DIRF, Reinf, despacho decisório).
  Valor relevante pede pelo menos duas camadas. Diga qual prova cada parcela tem (`prova`: externa, interna, estimativa).
- **Ônus da prova.** Separe o que cabe à empresa provar do que é obrigação de terceiro. Nota com o destaque, a mesma
  retenção no razão e o cliente pagando o líquido provam a retenção sofrida; declarar e recolher é dever de quem reteve.
  Não escreva "falta comprovante": diga qual documento, de quem, para que serve, e se sem ele o crédito cai ou só fica
  mais discutível.
- **Leitura completa.** Ao extrair de um conjunto (despachos, declarações, notas), conte: lidos N de M. Amostra não vira
  total, e total parcial não se apresenta como total.
- **"Não consta no registro" não é "não existe".** Se o campo esperado está vazio, procure o mesmo fato em outro
  registro, na contabilidade e nos documentos antes de dizer que não dá para calcular.
- **Desproporção se investiga.** Duas fontes que deveriam bater e não batem (acima de 5%) são a pista, não a nota de
  rodapé. Cruze por cliente, por competência e por data de pagamento até achar a causa.
- **Base incompleta não é prova.** Antes de usar uma fonte como confirmação externa, saiba o que ela cobre.
- **Emissão × pagamento.** Retenção, crédito e indébito podem nascer na emissão ou no pagamento. Confira qual data rege
  o direito e em que período ele pode ser usado.
- **Citação.** Norma citada de memória ou lida em reprodução é dita como tal. Confira se a ementa alcança o tipo de
  fato da empresa: precedente sobre um tipo de retenção não cobre automaticamente outro.

## 5. O que conta no valor (composição)

A pergunta que evita superavaliar é: de que é feito o valor, e em que situação está cada parte? Registre em
`carteira.<id>.composicao` (obrigatória nas famílias de retenção, pagamento, saldo e Selic). Só entra no valor o que conta:

| Conta | Não conta |
|---|---|
| `pago_darf`: pago em DARF livre | `compensacao_nao_homologada`: o débito não foi quitado por ela |
| `retido_nao_deduzido` | `compensado_homologado`: o crédito usado não volta |
| `credito_nao_tomado` | `nao_pago`: débito em aberto ou em cobrança |
| `credito_reconhecido`, `saldo_disponivel` | `credito_nao_reconhecido`: o acessório cai com o principal |
| `compensado_em_analise`, `credito_em_analise` (condicional) | `ja_aproveitado`, `ja_pedido`, `prescrito`, `sobreposto`, `sem_direito` |

`carteira.py` reprova a versão quando o valor registrado difere da soma do que conta. Parcela condicional exige dizer
de que decisão depende (`monetizacao.condicao`); parcela estimada não entra em oportunidade confirmada. Crédito negado
em discussão é exposição do cliente, não crédito novo: não entra na carteira.

## 6. Monetização: como o crédito vira dinheiro

Oportunidade sem via de recuperação não está pronta. Pesquise a via e, quando houver mais de uma, simule o efeito.

| Tipo de crédito | Vias a examinar | O que conferir |
|---|---|---|
| Retenção de contribuição não deduzida | abater nos meses seguintes (com retificação), compensar, restituir | regra vigente em cada período e para cada tipo de retenção; se o saldo foi transportado; o que já foi pedido |
| Pagamento indevido ou a maior | restituição ou compensação | DARF livre; declaração coerente com o pedido |
| Débito pago e também compensado | retificar ou cancelar a compensação em análise; restituir o DARF | situação de cada compensação: em análise libera, homologada não volta, não homologada não quitou |
| Retenção previdenciária | pedido próprio de restituição; dedução | o que já foi reconhecido em outros pedidos |
| Crédito escritural | escrituração extemporânea; ressarcimento ou compensação onde a lei permite | vedações e prazo |
| Efeito em IRPJ/CSLL (exclusão, dedução) | aumenta saldo negativo do ano | o pedido do ano ainda está em análise (dá para aumentar) ou já teve decisão (não dá) |
| Tese não pacificada | ação judicial | o que prescreve antes do ajuizamento; modulação |
| Mudança de procedimento | economia futura | fica fora do total; apresentar por ano |

Simule quando a via for abater ou compensar: mês a mês, quanto o saldo cobre do que ficou a recolher e como cada mês
foi quitado (isso define o que volta). Compare com a capacidade de absorção: débitos mensais por grupo, líquidos das
deduções (`email-diagnostico-tributario/scripts/capacidade_monetizacao.py`). Informe a data em que a primeira
competência prescreve: é ela que ordena o trabalho.

Não confunda quatro coisas: saldo contábil (o que o balanço diz), crédito tributário (o direito), valor estimado
(a conta ainda sem prova completa) e crédito disponível para compensação (reconhecido ou de aproveitamento direto).

### Regras de valor por família

O catálogo traz a regra de quantificação de cada família (`_quantificacao` no esqueleto). As que mais erram:

- **Pagamento (indevido, a maior, em duplicidade, sobre base indevida):** só conta o que foi pago. `python -I scripts/quitacao_debitos.py
  "<pasta>" --codigos <códigos>` mostra, débito a débito, guia, guia já pedida, compensações e aberto, e dá o esqueleto da composição.
  O débito escriturado é teto. A situação de cada compensação vem da consulta de processamento.
- **Retenção:** tire o que já foi deduzido depois e o que já foi levado a compensação, inclusive por formulário e em processo.
- **Saldo de crédito:** saldo livre é o reconhecido menos os débitos já aplicados em declarações posteriores.
- **Selic e outros acessórios:** abra por pedido de origem; recalcule o imposto do ano em vez de aplicar alíquota cheia.
- **Tese de base:** parta da contribuição devida de cada mês na apuração, não da coluna da consulta.
- **Sobreposição:** parcela que já conta em outra oportunidade entra como `sobreposto`, com `ref` para o achado que a conta.

### Tese judicial: verificar antes de recomendar

Não realizar pesquisa automática de processos ou pedir abertura de PJe. Ler processos e decisões já existentes no acervo. Registrar `nao_verificada` quando a existência de ação anterior não estiver demonstrada; isso não bloqueia outras conclusões. As teses continuam com fundamento, condições jurídicas, alcance do título disponível e proibição de dupla recuperação. Só pesquisa processual explicitamente solicitada em outro pedido altera esse padrão.

## 7. O que fazer sem perguntar, e quando parar

Faça sem perguntar, porque são o passo seguinte do ciclo: cruzar por fonte, competência e razão; testar todos os anos
(não um ano e "quer os demais?"); calcular o pendente que já tem dado; pesquisar a via de recuperação e simular; conferir
o uso anterior de cada pagamento ou crédito; ler documentos já coletados; rodar os papéis autorizados da Central; rodar a
revisão independente no fechamento. Não termine a resposta oferecendo o próximo passo do ciclo: execute-o.
Ressalva que dá para testar ("não conferi se já foi pedido", "não verifiquei o texto oficial") testa-se antes de
responder; só fica como ressalva o que depende de terceiro. Em trabalho longo, diga a cada passo qual oportunidade ele valida.

Pare e pergunte só quando: a ação tem efeito externo ou irreversível (transmitir, retificar, cancelar, responder ou
**abrir** intimação: a abertura conta como ciência e inicia prazo); a decisão é comercial (o que vai ao Termo); muda uma
regra tributária do projeto; ou o dado só existe com o cliente. Neste último caso, registrar documento e parcela afetada no painel e concluir todas as frentes independentes antes de devolver para revisão.
O que é portão pede-se cedo e de uma vez: no inventário, diga se a empresa está na Central e se há sessão do e-CAC, em vez de
trabalhar horas sobre coleta antiga. Documento só entra em "pedir ao cliente" depois de procurado no acervo e nas coletas.

## 8. Foco: o que não investigar

O objetivo é oportunidade com evidência. Investigação que não muda o valor, a prova ou a via de alguma oportunidade
não se faz. Em especial:

- **Decisão já tomada pela empresa** (benefício que ela usa e discute, exclusão que já pratica): constate em uma linha
  nas limitações e siga. Não vira linha de risco nem tema de pesquisa. Mas os efeitos dessa decisão que geram crédito
  (retenção sem débito para absorver, compensação feita sem necessidade) são investigados até o fim.
- **Exposição não é oportunidade.** Crédito negado, multa possível e processo em curso só interessam no que afetam o
  valor ou a via de um crédito.
- **Precedente desfavorável não encerra a hipótese sem a análise do alcance (Diego, 25/11/2026).** Verifique a questão
  efetivamente decidida, a lei do período, as características da operação, as distinções fáticas e jurídicas, regimes
  especiais e exceções, decisões próprias do contribuinte e argumentos a favor e contra. Restando fundamento, a
  hipótese é não pacificada (grau Alto ou Muito alto) e vai à carteira com valor. Se o precedente ou a norma
  impedir de fato, registre como juridicamente impedida (§10) com o valor teórico. `nao_conta` das famílias diz o que
  não soma no valor disponível; não é ordem de não registrar.
- **Materialidade se mede pela soma da família**, não por item: dezenas de pagamentos a maior pequenos formam uma
  oportunidade; só é imaterial a família cuja soma fica abaixo do limite.

## 9. Como registrar

1. `familias` e `carteira` na especificação (o esqueleto vem do `propor`; o contrato da carteira está no topo de
   `scripts/carteira.py`).
2. `diagnosticar.py` confere tudo e grava `carteira.json` e `carteira.md` na versão. Pendência de família ou de
   carteira deixa a versão PRELIMINAR, como qualquer pendência de cobertura.
3. No fechamento: revisão independente (`references/revisao-independente.md`) e `conferir_entrega.py`.

## Triagem de monetização: o esforço de cada frente (19/11/2026)

Toda oportunidade entra na carteira. O que a triagem decide é **quanto investigar**, logo depois de identificar o indício e
antes de abrir investigação longa, convocar subagente, processar milhares de documentos ou pedir material ao cliente.
Use primeiro o que já está na pasta (apuração mensal, guias pagas, declarações, pedidos anteriores).

| Pergunta | O que responder | Onde olhar primeiro |
|---|---|---|
| **Passado** | Com o tratamento correto, que pagamento efetivo teria sido menor? Conte o transporte do saldo para os meses seguintes. Diferencie imposto destacado, débito apurado, guia paga e débito já compensado. | apuração mês a mês × guias pagas × compensações |
| **Futuro (últimos 6 meses)** | Nos últimos seis meses completos, a empresa efetivamente desembolsou esse tributo, teve débitos que um crédito novo poderia absorver ou apenas aumentou saldo credor? Por tributo e via de aproveitamento. | apuração mensal × guias × compensações das 6 competências |
| **Outra via** | Sem absorção própria: há ressarcimento, restituição, transferência ou outra realização aplicável a este crédito e a esta empresa? Qual, e o que falta comprovar? | pedidos anteriores e seu resultado; regra do tributo e da UF |

**Janela de 6 meses (obrigatória).** Use os últimos 6 meses completos disponíveis, por tributo e via. Informe as seis
competências e a data-base; se a última apuração é set/2026, a janela é abr a set/2026 e a defasagem até a data da análise é
sinalizada. Para cada competência: débito apurado, créditos utilizados na própria apuração, saldo credor anterior e saldo
transportado, imposto a recolher, valor pago em dinheiro, valor quitado por compensação (com a origem do crédito) e débito
aberto. Débito bruto, imposto a recolher e pagamento são coisas diferentes. Capacidade mensal = pago em dinheiro; o que foi
compensado já foi absorvido por outro crédito e não é capacidade para um crédito novo. Débito aberto é estoque: entra uma
vez, pelo saldo elegível do último mês (depois dos créditos existentes e da fila); o mesmo débito repetido em vários meses
não vira capacidade mensal. Recorrência: 4 de 6 competências com pagamento na apuração mensal; na trimestral
(`periodicidade: "trimestral"`), pagamento em todos os vencimentos que caíram na janela (`vencimentos`). Dado ausente não é
zero: a janela fica incompleta e a frente vai para checagem pontual. Os seis meses avaliam a situação de hoje; não são limite
de recuperação.

`scripts/monetizacao.py` decide (contrato no cabeçalho do script; `python -I scripts/monetizacao.py triagem "<especificacao.json>"`):

- **Aprofundar agora**: guia paga vinculada à oportunidade (teria sido menor por causa dela; aprofunda a recuperação do
  passado), capacidade recorrente na janela, débito em aberto disponível (uma vez) ou, sem absorção própria, outra via
  concreta. Proporcional ao benefício possível. Um pagamento isolado não demonstra capacidade recorrente nem projeta
  economia futura: a projeção usa só a recorrência observada. A projeção de prazo coloca antes deste crédito os créditos existentes (saldo
  transportado do último mês) e as oportunidades do mesmo tributo e via, cada valor uma vez, e mostra as premissas. Não há
  corte automático de prazo.
- **Checagem pontual**: uma informação resolve a dúvida (janela incompleta, passado a verificar, ou outra via possível ainda
  não comprovada). Informe em `checagem` a verificação de menor esforço (conciliar a apuração mensal com as guias pagas vem
  antes de pedir milhares de XML).
- **Registrar e seguir**: sem absorção própria e sem outra via demonstrada depois da checagem. A oportunidade fica na
  carteira e no painel com descrição, valor de referência, `motivo`, `retomar_se` e "prazo não demonstrado" (nunca uma
  data); o aprofundamento termina, não se pedem documentos extensos e ela fica fora de qualquer soma monetizável. As
  verificações obrigatórias e os riscos relevantes continuam sendo tratados.

Débito quitado por compensação não é pagamento: o acerto só libera o crédito consumido, que vale se tiver uso. Estado técnico
e perspectiva de monetização são informações independentes: crédito comprovado pode ter baixa utilidade hoje; estimativa pode
ter prioridade porque há guia relevante a recuperar. Falta de monetização não é motivo de descarte nem de improcedência.


## Estratégia consolidada por tributo (21/11/2026)

“Via e prazo” pertence ao tributo: PIS/COFINS, IRPJ/CSLL, Previdenciário, ICMS e IPI. Grupos de despesa mostram prova, competência, valor, uso anterior, impedimento e documento que destrava cada parcela. A estratégia não se repete por nota ou cartão.

Registrar `painel.estrategia_tributos`: composição sem dupla contagem, pagamentos individualizados, pedidos e decisões datadas, débitos livres, ressarcimento por trimestre de origem e capacidade líquida dos seis meses completos. Separar crédito novo, saldo já pedido, pagamento e destino. Soma de referências condicionadas não é crédito confirmado. A seleção editorial não muda a classe técnica.

Cada rota informa conclusão documental, prova, valor alocado e condição/prazo. Dado não demonstrado fica nulo. Não alocar estimativa; não reutilizar o mesmo recurso em dois tributos; não contar DCOMP já vinculada como débito livre. “Em análise” não prova cancelabilidade, e “análise concluída” não prova homologação ou pagamento. Conferir intimação, decisão, consumo e restituição de cada pedido. Cancelamento pode reabrir o débito; não equivale automaticamente a restituição.

Crédito extemporâneo mantém período de origem. Ausência de pedido em trimestre recente não autoriza deslocar crédito antigo. Receita não tributada não equivale a alíquota zero: conferir CST, hipótese legal, rateio e pedidos por trimestre. Não estimar prazo de caixa sem capacidade líquida ou andamento documental.

O módulo `estrategia_tributos.py` alimenta o painel e o e-mail a partir da seleção do respectivo canal. As composições recalculam por parcela. Antes de entregar, conferir rotas visíveis, prova individual, persistência e geração real. Não preencher lacunas com conclusão favorável. Identificar o documento exato e a parcela dependente.


Antes de concluir duplicidade, comparar CNPJ, código completo/extensão, PA, periodicidade (mensal versus 13º), vencimento e principal. Coincidência do código-base e mês não basta. Aplicar o mesmo limite líquido ao recurso em todas as rotas e tributos. Valores de oportunidade do e-mail e documentos pendentes devem acompanhar as parcelas selecionadas; contexto histórico de pagamentos/saldos é rotulado e não entra na soma selecionada.

## 10. Amplitude da descoberta, teses obrigatórias e hipóteses impedidas (Diego, 25/11/2026)

A skill é agressiva na descoberta, rigorosa na comprovação, transparente na classificação dos riscos e neutra quanto à
decisão comercial. O conservadorismo jurídico não decide o que aparece: decide a classificação.

**Cobertura obrigatória, quando aplicável** (`references/teses_obrigatorias.json`; ponto do checklist não se encerra por
fundamento jurídico sem a hipótese registrada — `DESCARTE_JURIDICO_SEM_REGISTRO`):

| Tese | Onde começa | O que quantificar |
|---|---|---|
| REPORTO / crédito na compra com alíquota zero (art. 17 da Lei 11.033/2004) | 017_REPORTO, 010/017 por CST 70/73 e fornecedor | base das compras sem crédito, fornecedor fora do Simples, por competência |
| Bebidas frias, monofásicos e regimes especiais | 017_BEB, 010_BEBIDAS, FRETE_MONOFASICO | compras e fretes sem crédito; créditos tomados (risco) separados |
| Boi vivo e carne (crédito presumido agroindustrial, Lei 10.925/2004, art. 8º; Lei 12.058/2009, arts. 32–37) | 017_BOI_VIVO | aquisições de animais vivos, produto final, percentual presumido aplicável e cenário |
| PIS/COFINS na própria base | PROPRIA_BASE (024) | principal, Selic só do pagamento efetivo e segregação da extinção por competência (ADR 0001), período integral do corte |
| ICMS-ST e ISS na base | 011_ST, ISS_BASE | base por competência, meses já excluídos fora |
| Composição da base dos créditos, insumos controversos, benefícios não aproveitados | AP_base_credito, 017_INS, SUBVENCAO_BENEFICIO | diferença de base, insumo por atividade, benefício por período |
| Outras teses da investigação aberta | camada 3 | idem |

**Quantificação de cada hipótese aplicável:** universo de operações, base de cálculo, competências, valor principal,
atualização quando pertinente, valores já aproveitados, potencial remanescente, cenários alternativos (ex.: alíquota
cheia × presumida; com e sem modulação) e sobreposição com outras linhas (`sobreposicao`). Sem valor integral, estimativa
fundamentada com o dado exato que falta. O risco jurídico não impede quantificar um cenário hipotético identificado.

**Classificações independentes:** classe (prova do valor), natureza (pacificado/não pacificado), grau (Baixo, Médio,
Alto, Muito alto), perspectiva de monetização e aprovação comercial (PF). Um valor pode ser exato e a tese, de risco
muito alto.

**Juridicamente impedida:** só quando o precedente ou a norma alcança a operação e não resta fundamento consistente.
Registre o achado com `apresentacao.impedimento` = {`precedente_ou_norma`, `questao_decidida`, `alcance`,
`distincoes_avaliadas` (lista), `argumentos_favoraveis`, `argumentos_contrarios`}, natureza não pacificada e grau Alto
ou Muito alto. No PF fica no quadro "Hipóteses juridicamente impedidas (consulta)", com o valor teórico fora de todo
total, fora do Termo e fora do Sumário e do e-mail até o Diego incluir.

**Painel:** confirmado e estimado do PF somam só tese pacificada; tese não pacificada tem quadro próprio; cenários
incompatíveis e sobreposições nunca se somam ao disponível.

## Sustentação do valor (2.2.7, aprendizados da 444)

A auditoria de assertividade da caso de referência (26/11/2026) achou, depois do fechamento, cinco erros que nasceram na
frente. As rotinas e o aceite passaram a cobrar o que faltou; a regra é de investigação, não de valor.

| Caso da 444 | O que faltou na frente | Rotina | O aceite cobra |
|---|---|---|---|
| Diesel: R$ 339,9 mil = 464,6 mil L × ad rem × 70% | Investigar por que o diesel custava 139% da receita antes de supor que todo litro foi consumido em prestação tributada | `combustivel` (teto ad rem, receita D190, contábil × fiscal, CFOP de entrada, frota, subcontratação, estoque) | `valores` (teto, estimado, comprovado), `coerencia` (causa investigada), `premissas` com fonte |
| CIAP do caminhão: NF 29741 sem C100 nem G125, prazo 04/01/2027 | Item "a apurar" com data limite; ficou só "pendente de documento" | `imobilizado` (`IM-CIAP-PRAZO`, data limite da 1ª parcela) | indício com prazo não fica só como pendência |
| Saldo credor de ICMS R$ 19.123,25 parado (débito pago no fato gerador) | Item próprio, realização condicionada | `saldo_credor_icms` (ponto `ICMS_SALDO_CREDOR`) | destino do indício (achado, descarte com contraprova ou pendência) |
| Serviços de PJ: ECD R$ 352,7 mil, EFD sem A100/F100/D100 | Confrontar a ECD com a escrituração de créditos | `servicos_tomados` (grupos pelo histórico; pedágio como controverso) | destino do indício |
| PIS/COFINS na própria base: Tema 1.067 pendente | Registrar como não pacificada com valor teórico; não "sem achado" | — | `teses_controvertidas.json` (PIS_COFINS_PROPRIA_BASE): sem achado só com `verificacao.sem_fato` |

**Teto, estimado e comprovado são distintos.**
- **Teto teórico** é o máximo que a norma permite sobre a base bruta, por exemplo litros × ad rem.
- **Estimado** é o que as premissas sustentam.
- **Comprovado** é o que tem documento.

Nenhum substitui o outro, e o valor do item é o estimado, com o teto e o comprovado ao lado.

**Sinal de incoerência não é limite.** Combustível maior que a receita, contábil diferente do fiscal, ou crédito acima
do débito das operações que ele serve: cada um é razão para investigar a causa nos dados da empresa. Confronte, nesta
ordem de preferência:

1. documentos;
2. compras × consumo;
3. estoque;
4. frota própria × terceirizada;
5. receita fiscal × contábil;
6. viagens e UF competente;
7. subcontratação;
8. créditos já apropriados;
9. alíquota e ad rem por competência.

A causa decide o valor:
- consumo provado mantém o valor;
- combustível fornecido a terceiros sai do crédito;
- receita omitida gera risco e pode sustentar o crédito.

Parâmetro setorial só entra quando faltar dado da empresa, com a fonte do parâmetro e o motivo da falta, e nunca como
faixa obrigatória. Limitar o crédito ao débito só com norma que diga isso.

**Reconciliação de quantidades na 444 (para não repetir):**
- 464.597,34 L: grupo "Diesel" do BAT, consulta 034.
- 467.438,77 L: a mesma consulta, filtrada por NCM. Acrescenta 7 linhas sem grupo, uma delas ARLA cadastrado com o NCM
  do diesel.
- 475.916,50 L: C170 da EFD, que é a fonte primária. Acrescenta 09/2026, que a consulta não cobre.

A rotina parte da EFD e exclui o ARLA pela descrição.

## 11. Procedimentos permanentes da caso de referência (29/11/2026)

Os três documentos operacionais da caso de referência viraram regra da skill. A pauta de validação, o pedido de documentos
específicos e o resultado da revalidação vão para o mecanismo que já existe ou para um controle novo. Nenhum
procedimento ficou só em texto de projeto.

| Etapa | Procedimento | Onde vale |
|---|---|---|
| Investigação | Consulta é índice: antes de chamar algo de "crédito não aproveitado", descer ao registro de origem e somar o crédito já escriturado em qualquer registro (C170/C191/C501/D101/A170/F100/F120/F130 e E111 no ICMS) | `scripts/creditos_escriturados.py` (R43); `memoria.cruzamento_efd` com natureza ou chave; rotinas `imobilizado` (R45) e `combustivel` (R46) |
| Investigação | Indício de rotina chega com `natureza` e `trabalho_residual`: cálculo determinístico se confere e aprova, sem refazer; heurística não exclui nem confirma sozinha; interpretação controvertida vai à decisão jurídica; pendência documental vira pedido | `_comum.NATUREZAS`, `TRABALHO_RESIDUAL`; `_base/papeis/indice.json` (`resolucao`, `residual`) |
| Investigação | Regra "não parametrizada" (UF sem tabela) não é resultado negativo: o ponto fica aberto para a IA | `papel.inaplicabilidade = nao_parametrizado`; `recibos_checklist.das_rotinas` |
| Solicitação documental | Pedido por item, nunca genérico. Cada linha diz: documento, período, chave (NF, CNPJ, conta, bem), valor de referência e o que destrava. Exemplo: "XML das NF 333270, 340130 e 386367 (Laponia, CNPJ ...), para saber quais parcelas de CIAP já entraram" | R25 (`controle_estimadas`, documento genérico reprovado); `revisao_expressa.estimadas_sem_documento` |
| Planilha | Linha cancelada sai da planilha, das abas e do Termo. Renumerar refazendo o lote a partir do modelo vazio, preservando evidências e links | `planilha.md`; `armadilhas.md` (gravador não apaga linha) |
| Planilha | Principal sem juros. "Valor atualizado" só com índice e data-base na memória. A caso de referência recusou os R$ 438 mil de "Totais Recuperar" da 024, que traziam acréscimo de Selic sem memória, e usou o principal de R$ 332,5 mil | `controle_valor_atualizado` (VALOR_ATUALIZADO_SEM_INDICE); `controle_selic_escritural` |
| Comunicação | Valores de naturezas diferentes não se somam. Referências "a conferir, fora do Sumário" são NÃO ADITIVAS. Exemplo: os escopos do diesel (R$ 1,40 mi, R$ 149 mil e R$ 342 mil) contra o recorte provado | `carteira.md` (estimadas e a apurar separadas); R46 (meses sem crédito); totalização do Sumário |
| Comunicação | E-mail e painel só mudam depois que a proposta é validada. Situação e recomendação seguem o padrão executivo, sem fundamento jurídico | `comunicacao.py` (executivo); `conferir_canais.py` (P1-31) |
| Organização | Pauta de validação com quatro blocos: aprovado e gravado; próxima proposta; a conferir fora do Sumário; fechamento. O arquivo principal contém só o que foi aprovado | `decisoes.md`; `revisao_expressa.md`; `carteira_congelada.json` |
| Organização | Ausência local não é falta de entrega. Obrigação não encontrada no acervo é lacuna de acervo e vira pedido, nunca risco de omissão sem consulta à fonte oficial | `principios.md` (lacuna); caso de regressão T19 da 453 |
| Conferência final | O cabeçalho diz a cobertura real: fontes lidas, períodos faltantes (ex.: EFD-Contribuições 01/2025, DCTF após 01/2022) e o que não foi verificado | `cabecalho_sumario.py`; `cobertura.md` |
| Conferência final | Conferir a versão pelo hash. A revisão aprova um pacote identificado (sha256), e o que vai ao cliente é esse pacote | `versoes.py`; `conferir_entrega.py` |
| Conferência final | Decompor o valor: principal, juros e o que é estimado. Cada parcela com a fonte | `principios.md` (decomposição); R09; R26/R27 |

**Cópia de teste.** Pasta com `_COPIA_DE_TESTE.txt` (em si ou acima) tem dados alterados para testar a apresentação,
como itens `[fixture]` e "tese não pacificada" simulada. Nada dela é conclusão tributária. A medição de regras recusa a
pasta, e o papel leva `copia_de_teste: true`. Caso real: os R$ 135.465,14 da caso de referência são saldo negativo aprovado
e pacificado. Só a cópia `geracao_sk` os marcava como não pacificados.

## 12. Evidência sobre o BAT e um item por assunto (Diego, 04/12/2026)

O BAT já gera as tabelas dinâmicas, como a 017, que separa revenda, insumos, devolução e compra do Simples. A
evidência parte delas. O SPED e os papéis próprios só validam o BAT.

Caso que originou a regra: a caso de referência (2.3.15) saiu com 67 itens e 57 abas montadas do SPED, sem nenhuma
dinâmica. Só a energia virou 5 itens. Regras e controles: [despacho](despacho.md), seção "Evidência sobre o BAT e um
item por assunto"; `controles_deterministicos.controle_fonte_bat` e `controle_pontos_fragmentados`; tabela de assuntos
em `assuntos_bat.json`.
