---
name: perguntas-simples
description: Levanta todas as dúvidas em aberto do chat ou da tarefa atual e as devolve ao usuário como perguntas de múltipla escolha, em lote, com no mínimo 3 alternativas, a recomendada marcada e o impacto de cada uma em linguagem leiga; registra as respostas em answers/ no projeto. Também reescreve, em termos simples, uma pergunta que o usuário não entendeu. Use sempre que houver decisão que só o usuário pode tomar antes de o trabalho seguir; quando ele disser "me pergunte tudo", "quais são as dúvidas", "o que falta decidir", "tem algo em aberto"; quando ele pedir perguntas mais simples, "explica para um leigo", "fala em português claro", "não entendi a pergunta", "o que você quer dizer com isso", "me dá opções"; quando um plano, spec, contrato, roadmap ou mockup deixar escolhas como padrão implícito ("vale se ninguém vetar"); e quando outra skill precisar zerar a ambiguidade antes de executar. Dispare mesmo que o usuário não use a palavra "pergunta".
argument-hint: "Opcional: o tema, documento ou lista de incógnitas; 'só bloqueantes' para perguntar apenas o que trava"
---

Transforme tudo o que ainda está em aberto neste chat em **decisões fáceis de tomar**. O usuário quer receber as escolhas como perguntas diretas, em lote, antes de o trabalho seguir; uma escolha deixada como "padrão" dentro de um documento longo passa sem ele ver, e ele discorda de parte delas quando enfim as vê. Perguntar é barato; descobrir depois que a premissa estava errada custa o trabalho inteiro.

**Quantidade não é problema; qualidade é.** Não existe limite de perguntas por rodada: faça todas as que a fronteira (seção 3) permitir. O que existe é o crivo (seção 2), e cada pergunta passa por ele.

Se o usuário passou argumentos, trate-os como o foco: concentre as perguntas nesse tema, documento ou lista de incógnitas e deixe o resto para depois.

Leia `references/protocolo-de-perguntas.md` quando a tarefa for de um tipo que você ainda não cobriu (funcionalidade nova, bug, tela, relatório, integração, dados, performance) ou quando uma pergunta reprovar no crivo e você não souber reescrevê-la.

## Três modos

- **Levantar**: o padrão. Há decisões em aberto e você vai encontrá-las, filtrá-las e perguntá-las (seções 1 a 6).
- **Só bloqueantes**: o usuário pediu com o argumento `só bloqueantes` ou disse que está com pressa. Siga as mesmas seções, mas pergunte apenas o que tem peso **Bloqueante**; o resto vira premissa com a recomendada, listada no registro para ele revisar depois.
- **Reformular**: o usuário disse que não entendeu uma pergunta, pediu algo mais simples ou "para leigo". Pegue a pergunta tal como foi feita (por você ou por outra skill), descubra qual decisão ela esconde e refaça-a passando pelo crivo da seção 2: uma decisão só, zero jargão, contexto em uma linha, 3 alternativas com impacto. Pergunta que carregava duas decisões vira duas. Não acrescente perguntas novas nesse modo; o usuário pediu clareza, não mais trabalho.
  Vale também quando o usuário não entendeu uma **mensagem** qualquer (não só uma pergunta) ou disse "como assim": reapresente a ideia com o contexto que faltou, na linguagem mais simples e direta possível, usando o vocabulário do `CONTEXT.md` do projeto quando existir (se o repositório tiver mais de um, siga o `CONTEXT-MAP.md` até o arquivo certo).

## 1. Levantar as incógnitas

Comece por `questions/` na raiz do projeto, quando existir: é onde o chat e os subagentes gravam as dúvidas antes de procurar a resposta. Toda linha com `Resposta` em `pendente` entra na lista desta rodada; ler `questions/` e gravar `answers/` é trabalho desta skill, gravar `questions/` é de quem tem a dúvida. Depois releia a conversa, os arquivos citados e o foco pedido. Para cada ponto em aberto, classifique:

- **Fato**: algo que existe no ambiente (código, configuração, documento, saída de um comando). Descobrir fatos é trabalho seu, nunca do usuário. Consulte, ou despache um subagente, e não pergunte nada que você mesmo consiga responder lendo.
- **Decisão**: algo que depende da vontade, da prioridade ou do conhecimento de negócio do usuário. Isto vira pergunta.

Leia `references/antes-de-perguntar.md` antes de montar a rodada: corte da pergunta decorativa e conferência de decisão já tomada (`answers/`, documentos do projeto, memória).

## 2. Passar cada pergunta pelo crivo

Regras que valem em toda pergunta:

1. **Lote**: a fronteira inteira em uma rodada.
2. **Uma decisão só**, que um leigo entende, com o contexto em uma linha.
3. **No mínimo 3 alternativas** concretas.
4. **Recomendada marcada**, com o porquê em uma linha.
5. **Impacto em linguagem leiga** em cada alternativa.
6. **Registro** das respostas em `answers/` (seção 6).

Leia o crivo em `references/antes-de-perguntar.md` quando não souber validar uma regra, só houver dois caminhos de verdade ou um termo técnico for inevitável.

## 3. Ordenar

Leia `references/antes-de-perguntar.md` antes de montar a rodada: define a **fronteira** (o que já pode ser perguntado), a ordem e os pesos **Bloqueante**, **Importante** e **Detalhe**.

## 4. Apresentar

Abra com uma **recapitulação** de duas a cinco linhas do que você já entendeu e vai tomar como certo. É aí que o usuário corrige um mal-entendido antes de responder vinte perguntas em cima dele.

Depois, faça a fronteira inteira em uma rodada, **pela ferramenta nativa de perguntas** (`AskUserQuestion` no Claude Code e OpenClaude, `request_user_input` no Codex, `ask_question` no Antigravity). Se ela estiver só na lista de ferramentas adiadas, carregue-a com `ToolSearch` antes. Escrever as perguntas no chat é só para quando a ferramenta de fato não existe na sessão.

Leia `references/apresentar-perguntas.md` antes de chamar a ferramenta nativa de perguntas (regras e campos por plataforma), quando ela faltar ou falhar (formato Markdown) ou quando quiser um exemplo de pergunta boa.

Feche toda rodada com a saída de emergência: *"Se não souber alguma, responda 'não sei': eu fico com a recomendada e registro como premissa para você revisar depois."*

## 5. Fechar a rodada

Leia `references/fechar-e-registrar.md` quando uma resposta abrir dúvida nova, contradisser algo já decidido ou for "não sei".

A sessão termina quando a fronteira estiver vazia.

## 6. Registrar em `answers/`

Leia `references/fechar-e-registrar.md` ao fim de toda sessão com pelo menos uma resposta: caminho e nome do arquivo, conteúdo e a quem devolver o controle.
