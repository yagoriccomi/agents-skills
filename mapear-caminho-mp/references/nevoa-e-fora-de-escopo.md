# Névoa da guerra e fora de escopo

Parte da skill `mapear-caminho-mp`. As seções citadas em negrito são as do corpo do mapa (`formato-do-mapa-e-tickets.md`).

## Névoa da guerra

O mapa é _deliberadamente_ incompleto: não trace o que você ainda não consegue enxergar. Além dos tickets vivos está a **névoa da guerra**: a visão turva de decisões e investigações que você percebe que estão vindo, mas ainda não consegue precisar, porque dependem de perguntas ainda abertas. Resolver um ticket dissipa a névoa à frente dele, graduando o que agora é especificável em tickets novos, um de cada vez, até que o caminho até o destino esteja claro e não reste nenhum ticket.

A seção **Ainda não especificado** do mapa é onde essa visão turva é anotada: a pergunta suspeita, a área a revisitar mais tarde. É a fronteira ainda não descoberta _em direção_ ao destino: tudo aqui está dentro do escopo, apenas não está nítido o bastante para virar ticket. Escreva de forma tão solta ou tão completa quanto a visão permitir; isso funciona também como uma placa de sinalização para colaboradores que queiram ler para onde a empreitada está indo.

**Névoa ou ticket?** O teste é se você consegue enunciar a pergunta com precisão agora, _não_ se consegue respondê-la agora.

- **Ticket quando** a pergunta já está nítida, mesmo que esteja bloqueada e você ainda não possa agir sobre ela.
- **Ainda não especificado quando** você ainda não consegue formulá-la com essa nitidez. Não pré-fatie a névoa em pedaços do tamanho de tickets: ela é mais grossa que um ticket, e um mesmo trecho pode se graduar em vários tickets, ou em nenhum, quando a fronteira chegar até ele.

**Ainda não especificado** exclui o que já foi decidido (Decisões até aqui), o que já é um ticket vivo, e o que está fora de escopo (a próxima seção).

## Fora de escopo

A névoa só se acumula _em direção_ ao destino. O destino fixa o escopo, então trabalho além dele está **fora de escopo**: não é névoa e não pertence a **Ainda não especificado**. Ele ganha a própria seção **Fora de escopo** no mapa: trabalho que você conscientemente excluiu _desta_ empreitada. É o escopo, e não a falta de nitidez, que o coloca aqui.

Trabalho fora de escopo nunca se gradua (a fronteira para no destino), então ele só retorna se o destino for redesenhado, e aí como uma empreitada nova, não como uma retomada.

Declarar algo fora de escopo é um ato de delimitação, não um passo da rota. Quando um ticket que já existe se revela além do destino (mal escopado durante o mapeamento, ou exposto por uma resolução), **feche-o** (um ticket fechado está inequivocamente fora da fronteira) e deixe uma linha na seção **Fora de escopo**: o resumo mais o motivo de estar fora de escopo, referenciando o ticket fechado. Ele fica de fora de **Decisões até aqui**, que registra a rota efetivamente percorrida; uma fronteira de escopo não é um passo dela.
