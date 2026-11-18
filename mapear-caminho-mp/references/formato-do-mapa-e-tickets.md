# Formato do mapa e dos tickets

Parte da skill `mapear-caminho-mp`. As seções "Tipos de Ticket", "Névoa da guerra" e "Fora de escopo" citadas aqui estão em `tipos-de-ticket.md` e `nevoa-e-fora-de-escopo.md`; "Percorrer o mapa" está no `SKILL.md`.

## O destino

O destino varia a cada empreitada, e nomeá-lo é o primeiro ato do mapeamento: ele molda cada ticket. Pode ser uma spec para repassar e iterar, uma decisão a travar antes do planejamento começar, ou uma mudança feita no lugar, como uma migração de estrutura de dados. O mapa é agnóstico de domínio: trabalho de engenharia, conteúdo de curso, o que couber no formato.

## O mapa

O mapa é uma única issue no issue tracker deste repositório, com a label `wayfinder:map`, o artefato canônico. Os tickets dele são issues-filhas do mapa.

O mapa é um **índice**, não um depósito. Ele lista as decisões tomadas e aponta para os tickets que contêm os detalhes delas; uma decisão vive em exatamente um lugar, o ticket dela, então o mapa nunca a repete — apenas a resume e a referencia.

### O corpo do mapa

O mapa inteiro em baixa resolução, carregado uma vez por sessão. Tickets abertos **não** são listados: eles são issues-filhas abertas, encontradas por consulta.

```markdown
## Destino

<como é chegar ao fim deste mapa: a spec, decisão ou mudança que esta empreitada está buscando alcançar. Uma ou duas linhas; toda sessão se orienta por isso antes de escolher um ticket.>

## Notas

<domínio; skills que toda sessão deve consultar; preferências permanentes para esta empreitada>

## Decisões até aqui

<!-- o índice: uma linha por ticket fechado, o suficiente para julgar a relevância, e então o link amplia para o detalhe que o ticket guarda -->

- [<título do ticket fechado>](link): <resumo de uma linha da resposta>

## Ainda não especificado

<!-- veja "Névoa da guerra": névoa dentro do escopo que você ainda não consegue transformar em ticket; ela se gradua conforme a fronteira avança -->

## Fora de escopo

<!-- veja "Fora de escopo": trabalho declarado além do destino; encerrado, nunca se gradua -->
```

### Tickets

Cada ticket é uma **issue-filha** do mapa; o id da issue no tracker é a identidade dele. O corpo dele é a pergunta, dimensionada para uma sessão de agente de 100 mil tokens:

```markdown
## Pergunta

<a decisão ou investigação que este ticket resolve>
```

Cada ticket carrega uma label `wayfinder:<tipo>`, uma dentre `research`, `prototype`, `grilling`, `task` (veja [Tipos de Ticket](tipos-de-ticket.md)).

Uma sessão **reivindica** um ticket atribuindo-o ao desenvolvedor que conduz o mapa, **primeiro**, antes de qualquer trabalho, para que sessões concorrentes o pulem. Esse responsável _é_ a reivindicação: um ticket aberto e sem responsável está sem dono.

O bloqueio usa a relação de dependência **nativa** do tracker: essencial porque ela renderiza a fronteira _visualmente_ na própria interface do tracker, para que o humano veja o que é pegável sem abrir o mapa. Somente um tracker que não tenha bloqueio nativo recorre a uma convenção no corpo do texto. Um ticket está **desbloqueado** quando todo ticket que o bloqueia está fechado; a **fronteira** são os filhos abertos, desbloqueados e não reivindicados — a borda do que se conhece.

A resposta não faz parte do corpo; ela é registrada na resolução (veja [Percorrer o mapa](../SKILL.md#percorrer-o-mapa)). Artefatos criados ao resolver um ticket são referenciados a partir da issue, não colados dentro dela.
