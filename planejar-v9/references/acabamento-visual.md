# Acabamento visual

Regras que dão à interface a nitidez e o acabamento das interfaces da Vercel e do v0, aplicadas **dentro** da direção do produto. Decisão do dono em 15/11/2026, depois de comparar três versões do Prosa (o design aprovado, estas regras com a identidade preservada e um "v0 puro" sem identidade): ficaram estas regras com a identidade. O "v0 puro" foi descartado porque troca o produto por um painel genérico.

Origem: a pesquisa `~/pesquisas/pesquisa-visual-v0-vercel-2026-11-15.md` (design system Geist, diretrizes de interface da Vercel, regras do system prompt do v0 e designers como Rauno Freiberg). Comparação: `planejar-v9-workspace/visual-v0/comparacao-3-versoes.html`.

A direção do produto vence: a estrutura copiada, a cor do produto, os detalhes de assinatura e as cores de apoio que a spec lista ficam. Estas regras mudam o **acabamento**, não a identidade.

## As regras

1. **Cinzas com papel fixo por degrau.** Uma escala neutra, cada degrau com um uso: fundo, fundo no hover, fundo selecionado, borda, borda no hover, texto secundário, texto principal. Nada de cinza escolhido no olho, tela a tela.
2. **Quase preto e quase branco.** Texto principal perto de `#171717` no claro e `#ededed` no escuro; nunca preto e branco puros no texto.
3. **Contraste de camadas.** Superfícies em degraus que se distinguem: nada de cartão branco sobre fundo quase branco (contraste perto de 1:1). No escuro, o cartão é mais claro que a coluna onde está.
4. **Contorno nítido.** Cartões, blocos, menus, diálogos e a barra de digitar usam um anel de 1px de baixa opacidade (cerca de 8%: preto no claro, branco no escuro) mais uma sombra em duas camadas curtas, só no eixo vertical, no lugar da borda cinza sólida e pesada. No hover, o anel fica mais forte. Defina como tokens (`--shadow-card`, `--shadow-pop`) e utilities, não à mão em cada tela.
5. **Poucas cores.** Uma cor primária (a do produto), os neutros e no máximo uma ou duas de destaque. As cores de apoio da direção (por exemplo, as de etapa e de pessoa) ficam, porque são identidade; cor nova, só com motivo. Sem gradiente e sem roxo de fábrica.
6. **Texto de leitura nunca em cinza fraco.** O cinza sutil é só para metadado, legenda e hora. Contraste de texto pelo menos 4,5:1.
7. **Tipografia com hierarquia.** No máximo duas famílias; Geist é a recomendada quando a direção não pede outra. Títulos com peso 600 (nunca 700) e espaçamento negativo (cerca de −0,02em); corpo 400 com altura de linha 1,5; rótulos de 13 a 14px. Tamanho, peso e espaçamento diferentes para o que tem importância diferente: tudo igual é o principal sinal de interface "gerada".
8. **Raios pequenos e concêntricos.** Controles 6 a 8px, cartões 12px; o raio de dentro nunca passa o de fora. Pílula só onde é assinatura da direção.
9. **Acabamento de texto.** `antialiased` na raiz, `tabular-nums` em números (valores, horas, contadores), `text-wrap: balance` nos títulos e `pretty` nos parágrafos.
10. **Estados com mais contraste que o repouso.** Hover, foco e ativo sempre mais visíveis que o estado normal; foco com `:focus-visible`.
11. **Ícones** de um só conjunto (lucide), em 16, 20 ou 24px, com traço uniforme; nunca emoji no lugar de ícone.
12. **Toda escrita responde.** Salvar, conectar, enviar e apagar mostram a confirmação e o próximo passo; formulário de configuração recolhe depois de salvo e mostra o que ficou gravado; lista vazia traz a ação que cria o primeiro item. Tela que salva e continua igual parece quebrada ("conectei e nada aconteceu").

## Capturas em 2x

Toda captura de design, de revisão e de comparação usa `deviceScaleFactor: 2`. Captura em 1x numa tela Retina fica borrada e esconde justamente o acabamento destas regras (fonte, anel de 1px, ícones): em 15/11/2026, a primeira comparação em 1x pareceu "opaca" ao dono, e a mesma em 2x mostrou a diferença.

## Onde entra

- **Ticket 02:** o implementador lê este documento junto com os recursos do catálogo e aplica as regras nos tokens e nas peças compartilhadas, antes de desenhar as telas.
- **`DESIGN.md` do produto:** as seções Colors, Typography, Elevation & Depth e Shapes registram os tokens resultantes (a escala de cinzas com os papéis, as sombras, os raios e a tipografia).
- **Revisão do design:** a leva 1 confere estas regras junto com a `better-interface`.
