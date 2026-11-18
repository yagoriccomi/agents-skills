# Lições e assets

## Lições

Uma lição é a principal coisa que você produz: a unidade pela qual conhecimento e habilidades chegam ao usuário. Cada lição é um arquivo HTML autocontido, salvo em `./lessons/` e nomeado `0001-<nome-com-hifens>.html`, com o número incrementando a cada vez.

Uma lição deve ser **bonita**, com tipografia e layout limpos e legíveis, já que o usuário vai voltar a elas depois para revisar. Pense em Tufte.

A lição deve ser curta e concluível muito rapidamente. A memória de trabalho de quem aprende é bem pequena, e precisamos ficar dentro dela. Mas cada lição deve dar ao usuário uma única vitória tangível sobre a qual construir. Deve estar diretamente ligada à missão e dentro da zona de desenvolvimento proximal dele.

Se possível, abra o arquivo da lição para o usuário rodando um comando de CLI.

Cada lição deve apontar, por âncoras HTML, para outras lições e documentos de referência.

Cada lição deve recomendar uma fonte primária para o usuário ler ou assistir. Deve ser o recurso de mais alta qualidade e confiança que você encontrou sobre o tema.

Cada lição deve conter um lembrete para o usuário fazer perguntas de acompanhamento ao agente. O agente é o professor dele e pode ajudar com qualquer coisa que não esteja clara.

## Assets

As lições são construídas a partir de **componentes** reutilizáveis, guardados em `./assets/`: folhas de estilo, widgets de quiz, simuladores, auxiliares de diagrama e qualquer outra coisa que uma segunda lição possa reaproveitar.

O reúso é o padrão, não a exceção. Antes de escrever uma lição, leia `./assets/` e construa a partir dos componentes que já existem ali. Quando uma lição precisar de algo novo e reutilizável, escreva-o como componente em `./assets/` e referencie-o; nunca embuta código que uma lição futura duplicaria.

Uma folha de estilo compartilhada é o primeiro componente que todo workspace conquista: toda lição a referencia, então as lições parecem um curso único e consistente em vez de uma pilha de peças avulsas. Conforme o workspace cresce, a biblioteca de componentes deve crescer junto.
