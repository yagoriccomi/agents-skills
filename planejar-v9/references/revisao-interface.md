# Revisão de interface

É o ticket R2 do [fechamento](fechamento.md), só quando o sistema tem tela; roda junto do code-review (R1), que não o bloqueia. Ela cobre o que os testes automatizados e a revisão de código não enxergam: rolagem, largura de tela, foco, contraste e textos de estado. Numa prova em 13/11/2026, um sistema com 53 testes passando e code-review feito tinha 22 problemas desse tipo, cinco deles graves.

## Quem revisa

Um subagente novo, do tipo `planejar-v9:implementador`, no modelo da sessão e não no modelo de execução: avaliar interface é trabalho do modelo mais forte. O revisor não corrige nada; só avalia e relata.

## O que ele recebe

- O caminho do repositório na branch de integração, `docs/decisoes.md` e a spec.
- O `DESIGN.md` do projeto, que traz a direção visual do produto (reescrito no ticket 02), e o `src/CLAUDE.md`, com as regras que têm teste: as telas devem segui-los.
- Uma pasta temporária própria, só dele, para scripts e capturas (o despacho diz qual).
- As seis perguntas abaixo, nesta ordem. Elas vêm do pacote Better Interface, de Jakub Krehel.

1. **Acessibilidade:** a pessoa consegue operar e entender os estados por teclado e por tecnologia assistiva? (nomes, semântica, foco visível e não encoberto, mensagens)
2. **Layout:** a informação e a ação prioritária cabem e continuam alcançáveis? (densidade, reflow, rolagem, conteúdo longo, larguras diferentes)
3. **Texto:** o texto explica o estado e promete a ação que realmente ocorre? (rótulos, mensagens, erros e recuperação)
4. **Tipografia:** texto e números mantêm hierarquia e legibilidade? (escala, quebras, valores longos, ampliação)
5. **Cor:** a cor respeita identidade, contraste e significado? (contraste medido, estados distinguíveis sem depender só de cor)
6. **Acabamento:** a composição e o acabamento ajudam o trabalho? (componentes consistentes, interação pertinente, nada decorativo que atrapalhe)

## Como ele olha

Sobe o sistema e abre as telas num navegador de verdade, em largura de celular (390 px, como a leva 1 da [direção visual](prototipo-design.md), seção 4) e de desktop, com capturas em 2x (`deviceScaleFactor: 2`), em claro e em escuro (a captura "escuro" liga a classe `dark`, como na [direção visual](prototipo-design.md), seção 5). Cria dados, exercita as ações principais de cada tela, inclusive com conteúdo longo e com listas vazias, e tira capturas. Lê o código para confirmar cada achado. Sobe o servidor na worktree dele, com porta própria, e o derruba ao terminar.

## O que ele entrega

Um arquivo `.scratch/<feature>/revisao-interface.md` com:

- Uma tabela de achados: pergunta, gravidade (alta, média, baixa), onde aparece, o que está errado, a evidência (captura ou trecho de código) e a correção sugerida em uma frase.
- Para cada pergunta sem achado, o que foi verificado.
- O que não foi possível verificar.

Só entra como achado o que foi observado. Opinião de gosto sem critério não entra.

## Correção

É o ticket C1. Um implementador novo corrige, numa rodada só, os achados do code-review, os desta revisão e os defeitos abertos das rodadas parciais do validador, no modelo de execução:

- Todos os de gravidade alta e média. Os de gravidade baixa, só os triviais e sem risco.
- Com teste onde um teste de comportamento for possível; no navegador, para o que o teste não enxerga.
- Quando um teste existente esperar o comportamento que a revisão apontou como defeito, o teste é atualizado e isso é relatado.
- Achado que pede decisão de produto que a spec não dá: a solução mais simples, registrada em `docs/decisoes.md`.
- Nada que a revisão não apontou é alterado.

Depois da correção, a suíte inteira e o build rodam de novo. É uma rodada só: o que sobrar vai para a entrega como pendência, com a gravidade, em vez de abrir um ciclo de revisões.

## Revisão aprofundada, a pedido

As sete skills completas do pacote estão em `references/catalogo/jakubkrehel/` (`better-interface` e os seis domínios). Na prova, lê-las inteiras dobrou o custo sem achar problemas graves a mais, por isso o padrão são as seis perguntas. Se o usuário pedir uma revisão aprofundada de um domínio, o revisor lê a skill daquele domínio.

## Custo esperado

Medido na prova, num CRM pequeno: revisão em Opus, cerca de 67 mil tokens e 4 minutos; correção em Sonnet, cerca de 93 mil tokens e 8 minutos, com 21 de 22 achados resolvidos.
