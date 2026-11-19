# Modelo oficial de e-mail ao parceiro — padrão RJF

Preencher com a população, as classificações e os agrupamentos da apresentação liberada. No rascunho, rotular a população de referência, indicar os campos que aguardam liberação e manter as cinco seções. O marcador de nome é intencional quando o parceiro ainda não foi identificado.

**Assunto:** Diagnóstico Tributário [tributo ou escopo] – [razão social]

A/C [nome do parceiro]

Prezados,

Concluímos o diagnóstico tributário de [empresa] para [período]. [Indicar documentos liberados e disponíveis para encaminhamento. Se ainda em revisão, informar a situação sem anunciar anexos.]

**1. Descrição da empresa**

| Dado | Informação |
|---|---|
| CNPJ | [CNPJ] |
| Atividade e CNAE | [atividade, código e como a empresa fatura: tomadores principais e modelo da receita, ex.: prefeituras, linha regular, escolar, locação] |
| Regime de tributação | [Regime confirmado, períodos de vigência e regime do tributo analisado, quando pertinente. Registrar lacunas na nota interna.] |
| Período analisado | [início a fim] |
| Faturamento médio mensal | [valor e unidade, com indicação de estimativa quando aplicável] |

[Cenários do setor analisados: um parágrafo ou lista curta com cada cenário setorial verificado (ex.: alíquota zero, crédito presumido, regime cumulativo) e o resultado em uma linha: aplica, não aplica ou depende de documento, com a base legal curta. Inclui o que NÃO se aplica à atividade. Fonte: `contexto.md` do diagnóstico.]

**2. Débitos mensais – Capacidade de monetização**

Débitos declarados na DCTFWeb, [mês inicial] a [mês final] ([n] meses):

| Grupo | Total em [n] meses | Média mensal |
|---|---|---|
| Previdenciário | [R$] | [R$ mi ou mil] |
| PIS e COFINS | [R$] | [R$] |
| IRRF e retenções na fonte | [R$] | [R$] |
| IRRF sobre JCP (código 5706) | [R$] | [R$] |
| IRPJ e CSLL | [R$] | [R$ ou —] |
| **Total** | **[R$]** | **[R$]** |

[Gerar com `scripts/capacidade_monetizacao.py "<pasta do cliente>"`. Manter todas as linhas, inclusive as zeradas. Explicar em uma ou duas frases o significado para a empresa: quais grupos absorvem o crédito de cada oportunidade. Se não houver débitos apurados, registrar a limitação, sem presumir saldo zero.]

**3. Oportunidades identificadas**

[Quantidade de linhas e total. No rascunho, indicar expressamente qual subtotal serve de base à distribuição e o que depende de liberação.]

| Classificação | Quantidade | Valor | Participação |
|---|---|---|---|
| [classificação no diagnóstico] | [n] | [R$] | [%] |
| Total [identificar a população] | [n] | [R$] | [100%] |

- **[Título da oportunidade] — [valor].** [Origem: operação, competência ou documento. Condição relevante para aproveitamento.]

[Repetir para cada oportunidade, na ordem do Sumário. Quando uma linha agrupar componentes, descrever seu alcance sem somá-los novamente.]

**Oportunidades estimadas e identificadas — pendentes de validação ([quantidade]).** [Bloco gerado por `scripts/estimadas_email.py`. Não integram o total confirmado nem a tabela de distribuição; sem subtotal conjunto.]

| Oportunidade | Período | Valor estimado | Risco | Situação |
|---|---|---|---|---|
| [título] | [período] | [valor, faixa ou "valor a apurar"] | [grau] | [estimada — pendente de validação / identificada — valor a apurar] |

- **[Título] — [valor ou faixa].** [Premissa principal. Subtotais à parte, se houver. Efeito esperado (ex.: aumento de saldo escritural). Possível sobreposição. O que falta para confirmar.]

**Riscos identificados — [quantidade e total].**

- **[Título do risco] — [valor].** [Origem e consequência documentada.]

[Repetir para cada risco. Se não houver oportunidades ou riscos apresentáveis, informar o resultado para aquela categoria. Evitar percentuais sobre total zero.]

**4. Documentos pendentes**

- **[Documento solicitado].** [Informar período, operações, finalidade e oportunidade afetada. Mencionar relação anexa após conferir sua disponibilidade, quantidade e conteúdo.]

[Repetir para os demais documentos necessários. Incluir os pedidos das oportunidades estimadas por nota, período ou documento, com o que será conferido em cada um. Se não houver pendências documentais, informar isso.]

**5. Termo de autorização**

Pedimos que apresentem o Sumário Executivo à [empresa] para que ela avalie as oportunidades e selecione aquelas que deseja implementar. Solicitamos que a empresa preencha [campo de autorização do Termo], assine o documento e nos encaminhe a via assinada. Com o Termo em mãos, iniciaremos os trabalhos referentes aos itens autorizados, observadas as pendências documentais aplicáveis.

[Adaptar ao escopo e à disponibilidade do Termo do projeto.]

Fico à disposição para quaisquer esclarecimentos.

Atenciosamente,

Diego Herrera Pinatti
