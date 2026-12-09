# Modelo oficial de e-mail ao parceiro — padrão CLIENTE_037

Preencher com a população, as classificações e os agrupamentos da apresentação liberada. No rascunho, rotular a população de referência, indicar os campos que aguardam liberação e manter as cinco seções. O marcador de nome é intencional quando o parceiro ainda não foi identificado.

**Assunto:** [PRELIMINAR — NÃO VALIDADO, só se a cobertura não for completa] Diagnóstico Tributário [tributo ou escopo] – [razão social]

> [Faixa de cobertura: só quando a cobertura não for completa. Texto gerado por `scripts/estimadas_email.py`.]

A/C [nome do parceiro]

Prezados,

Concluímos o diagnóstico tributário de [empresa] para [período]. [Indicar documentos liberados e disponíveis para encaminhamento. Se ainda em revisão, informar a situação sem anunciar anexos.]

**Conclusão do diagnóstico**

[Bloco gerado por `scripts/conclusao_email.py "<versão>"` (ou pelo topo de `scripts/estimadas_email.py "<versão>"`). Colar sem editar títulos, valores, o que falta ou prazos. Abre o e-mail, antes da seção 1, com os quatro grupos nesta ordem:]

**Pode ser executado já ([n])**

| Oportunidade | Valor | O que falta | Prazo |
|---|---|---|---|
| [título] | [valor da memória ou da carteira] | [nada antes da execução; como executar] | [até dd/mm/aaaa] |

**Depende de retificação (EFD, ECF, DCTFWeb) ([n])**

[Mesma tabela: qual declaração retificar e como.]

**Depende de documentação ([n])**

[Mesma tabela: o documento pelo nome e o passo seguinte.]

**Exige decisão judicial ([n])**

[Mesma tabela: tese não pacificada, ação judicial ou hipótese impedida, com a data para ajuizar.]

**Riscos, à parte das oportunidades ([n])** — [cada risco com valor e efeito da sobreposição; exposição líquida da totalização do motor.]

[Nunca "a verificar" em item com monetização demonstrada, nem "prazo não demonstrado" em item com data limite: a via e a data saem da carteira. Item sem dado para classificar aparece em "Itens sem dados para classificar", com a causa. O conferente (`conferir_comunicacao.py`) reprova o e-mail que não abre por esta seção.]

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
| Pacificado | [n] | [R$] | [%] |
| Não pacificado (depende de ação judicial) | [n] | [R$] | [%] |
| Total [identificar a população] | [n] | [R$] | [100%] |

- **[Título da oportunidade] — [valor] — [Pacificado ou Não pacificado].** [Seis respostas em texto corrido e simples, para quem não acompanhou a análise: o que encontramos; quanto representa e o que ficou fora do valor; por que existe o direito; como comprovamos (os documentos, explicados); como se recupera, por qual grupo de débito e até quando; o que falta para aproveitar. Fonte: `carteira.json` da versão.]

[Repetir para cada oportunidade, na ordem do Sumário. Quando uma linha agrupar componentes, descrever seu alcance sem somá-los novamente.]

**Oportunidades estimadas e identificadas — pendentes de validação ([quantidade]).** [Bloco gerado por `scripts/estimadas_email.py`. Não integram o total confirmado nem a tabela de distribuição; sem subtotal conjunto.]

| Oportunidade | Período | Valor identificado | Classificação | Situação | Via de monetização | Prazo |
|---|---|---|---|---|---|---|
| [título] | [período] | [valor, faixa ou "valor a apurar"] | [Pacificado ou Não pacificado] | [estimada — pendente de validação / identificada — valor a apurar] | [via da carteira pelo nome — uso demonstrado / uso pelos débitos ainda não demonstrado / sem uso pelos débitos hoje] | [até dd/mm/aaaa; uso em cerca de N meses, quando demonstrado] |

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
