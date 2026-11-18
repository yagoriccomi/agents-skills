# Entradas de acesso, saúde da base de código e vocabulário

## Entradas de acesso

Uma situação inicial que gera trabalho e depois desemboca no fluxo principal.

- **Bugs e pedidos se acumulando** → **`/triagem-mp`**. Ela move issues pelos papéis de triagem e produz issues prontas para agente, que o **`/implementar-mp`** pega depois.

  A triagem é apenas para issues que **você não criou**: relatos de bug, pedidos de funcionalidade que chegam, qualquer coisa que aparece crua. Tickets produzidos pelo `/gerar-tickets-mp` já estão prontos para agente, então **não os triem**.

- **Alguma coisa quebrou** → **`/diagnosticar-bugs-mp`**. Para os difíceis: o bug que resiste a uma primeira olhada, a falha intermitente, a regressão que se infiltrou entre dois estados sabidamente bons. Ela se recusa a teorizar antes de ter um **ciclo de feedback apertado** (um comando que já fica vermelho *neste* bug), e então corrige com um teste de regressão. O post-mortem dela passa o bastão para **`/melhorar-arquitetura-mp`** quando o achado real é que não existe uma boa costura para travar o bug.

- **Uma empreitada enorme e nebulosa: um projeto do zero ou a construção de uma funcionalidade gigante, grande demais para uma sessão** → **`/mapear-caminho-mp`**, o fluxo cognitivamente mais exigente daqui. Quando o caminho daqui até o destino ainda não está visível, ele traça um **mapa compartilhado** de **tickets de decisão** no issue tracker e os resolve um por vez, produzindo **decisões, não entregáveis**, até a névoa recuar e o caminho ficar claro. Onde a **`/sabatina-mp`** afia uma ideia que cabe em uma sessão, o mapear-caminho é para a ideia que não cabe, e ele é mais lento e mais denso, então reserve-o exatamente para isso, nunca para uma funcionalidade bem delimitada.

  Quando o mapa clareia, **ele passa o bastão, não constrói**: desemboque no fluxo principal em **`/gerar-spec-mp`**, que colapsa as decisões encadeadas do mapa em um plano construível, e então `/gerar-tickets-mp` e `/implementar-mp` como de costume. Emendar o mapa direto no `/implementar-mp` pula esse colapso e joga fora o detalhe encadeado, então vá direto ao `/implementar-mp` apenas quando a empreitada se revelar genuinamente pequena.

## Saúde da base de código

Não é trabalho de funcionalidade, é manutenção.

- **`/melhorar-arquitetura-mp`** roda sempre que você tiver um tempo livre para manter a base de código boa para agentes operarem nela. Ela traz à tona **oportunidades de aprofundamento**; escolher uma _gera uma ideia_ que você pode levar ao fluxo principal em `/sabatina-mp`. Ela é o levantamento que encontra os candidatos; a **`/design-de-codebase-mp`** (abaixo) é a bancada em que você projeta o escolhido.

## Vocabulário por baixo

Duas referências invocadas pelo modelo que rodam *por baixo* das outras skills, cada uma sendo a fonte única da verdade do vocabulário dela. Recorra a elas diretamente quando o problema forem as **palavras**, não o processo; ou deixe que as skills acima as puxem.

- **`/modelagem-de-dominio-mp`**: afia a linguagem de *domínio* do projeto — questionar um termo impreciso, resolver uma palavra sobrecarregada ("conta" fazendo três trabalhos), registrar como ADR uma decisão difícil de reverter. É a disciplina ativa que a `/sabatina-mp` conduz para manter o `CONTEXT.md` um glossário limpo.
- **`/design-de-codebase-mp`** é o vocabulário de módulos profundos (módulo, interface, profundidade, costura, adaptador, alavancagem, localidade) para projetar o *formato* de um módulo: muito comportamento atrás de uma interface pequena, em uma costura limpa. Tanto `/tdd-mp` quanto `/melhorar-arquitetura-mp` falam essa língua.
