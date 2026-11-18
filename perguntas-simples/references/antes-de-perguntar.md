# Antes de perguntar

Detalhe das seções 1 a 3 do `SKILL.md` da skill `perguntas-simples`: o corte da pergunta decorativa, a conferência de decisões já tomadas, o crivo e a ordenação. As seções citadas ("seção N") são as do `SKILL.md`.

## Cortar a pergunta decorativa

Para cada decisão, escreva para si mesmo: *o que eu faria de diferente conforme a resposta?* Se toda resposta levaria ao mesmo resultado, a pergunta é decorativa; corte. Concluído quando a lista tiver só decisões que mudam o que você vai fazer e nenhuma incógnita tiver ficado presumida em silêncio.

## Antes de perguntar, veja se já foi decidido

Decisão repetida entre chats irrita e abre espaço para o usuário se contradizer sem perceber. Antes de montar a rodada, procure cada decisão da lista em:

- `answers/` do projeto (os registros desta skill, seção 6), do mais novo para o mais antigo;
- os documentos de decisão do projeto: `COORDENACAO.md`, `CLAUDE.md` / `AGENTS.md` / `GEMINI.md`, planos em `docs/planos/`, contrato ou spec citados na conversa;
- a sua memória persistente, quando houver.

Decisão já tomada não vira pergunta nova: vira uma **confirmação** de uma linha, com a decisão anterior, a origem e a data, e as alternativas "continua valendo (Recomendado)", "mudar para <X>" e "mudar para <Y>". Se a decisão anterior conflita com algo dito agora, isso é uma contradição (seção 5), não uma confirmação.

## O crivo

Antes de enviar, cada pergunta passa pelo **crivo**:

| Checagem | Como validar |
|---|---|
| Uma decisão só | "Qual formato e onde salvar?" são duas perguntas. Separe. |
| Um leigo entende | Leia imaginando alguém do financeiro ouvindo. Jargão sem tradução? Reescreva. Termo inevitável (nome de tela, de campo, de sistema) fica, com uma analogia curta entre parênteses. |
| Pelo menos 3 alternativas concretas | Pergunta aberta devolve o trabalho ao usuário. Três caminhos reais, mutuamente exclusivos; a terceira costuma ser o "meio-termo" ou o "adiar sem perder nada". Se só existem dois caminhos de verdade, a terceira é "decidir depois, com <consequência>", nunca uma opção inventada. |
| Recomendação marcada | Você é o especialista: marque uma alternativa como recomendada e diga o porquê em uma linha. |
| Impacto em linguagem de negócio | Cada alternativa diz o que muda para quem usa: tempo, custo, risco, experiência, retrabalho. Não "usa Redis", mas "fica mais rápido, porém há um serviço a mais para manter". |
| Contexto em uma linha | Como é hoje, ou por que isto virou dúvida. Sem isso o usuário precisa reconstruir o problema para responder. |

## Ordenar: árvore, fronteira e peso

Pense nas decisões como uma **árvore**: algumas só fazem sentido depois que outra foi respondida. A **fronteira** é o conjunto de perguntas que podem ser feitas agora sem chutar respostas que você ainda não ouviu. Pergunta cuja resposta depende de outra ainda aberta pertence à rodada seguinte.

Dentro da fronteira, ordene da mais consequente para a menos, e etiquete cada pergunta com o peso dela:

- **Bloqueante**: sem a resposta, qualquer caminho pode estar errado.
- **Importante**: muda comportamento visível ou regra de negócio.
- **Detalhe**: afina o resultado, mas a recomendada serve bem.

A etiqueta deixa o usuário gastar atenção onde importa e responder "não sei" nos detalhes com tranquilidade.
