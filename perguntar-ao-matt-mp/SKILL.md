---
name: perguntar-ao-matt-mp
description: Pergunte qual skill ou fluxo se encaixa na sua situação. Um roteador sobre as skills deste conjunto.
disable-model-invocation: true
---

# Pergunte ao Matt

Você não lembra de cada skill, então pergunte.

Um **fluxo** é um caminho através das skills. A maior parte dos caminhos corre por um **fluxo principal**, e duas **entradas de acesso** desembocam nele. Todo o resto é avulso, ou uma camada de vocabulário que roda por baixo.

## O fluxo principal: ideia → entrega

A rota pela qual a maior parte do trabalho passa. Você tem uma ideia e quer que ela seja construída.

1. **`/sabatina-mp`** afia a ideia por entrevista. Comece aqui. Em um **diretório de trabalho** ela roda com documentação: tem estado, retendo o que aprende no `CONTEXT.md` e em ADRs pela `/modelagem-de-dominio-mp`. Sem diretório de trabalho, a mesma entrevista roda sem estado.
2. **Ramificação: você consegue resolver toda pergunta na conversa?** Se uma pergunta exige uma resposta executável (estado, regra de negócio, uma UI que você precisa ver), faça um desvio por um protótipo, com **`/handoff-mp`** fazendo a ponte nas duas direções (um protótipo vive no próprio diretório, que é exatamente para isso que serve o `/handoff-mp`; veja Fronteiras de fase):
   - **`/handoff-mp`** para fora, e então abra uma sessão nova contra aquele arquivo,
   - **`/prototipar-mp`** para responder à pergunta com código descartável,
   - **`/handoff-mp`** de volta com o que você aprendeu, e referencie isso a partir do fio original da ideia.
3. **Ramificação: esta construção é de múltiplas sessões?**
   - **Sim** → **`/gerar-spec-mp`** (transforme o fio em uma spec), depois **`/gerar-tickets-mp`** para quebrá-la em tickets do tipo bala traçante, cada um declarando suas **arestas de bloqueio**. Em um tracker local, isso é um arquivo por ticket em `.scratch/<funcionalidade>/issues/`, trabalhado na mão com os bloqueadores primeiro; em um tracker de verdade, as arestas viram links nativos de bloqueio, de modo que qualquer ticket cujos bloqueadores estejam concluídos pode ser pego: dispare **`/implementar-mp`** por ticket, **dando `/clear` no contexto entre um e outro**. Cada ticket é autocontido, então o contexto do último é descartável.
   - **Não** → **`/implementar-mp`** aqui mesmo, na mesma janela de contexto.

   De um jeito ou de outro, **`/implementar-mp`** constrói cada issue conduzindo **`/tdd-mp`** internamente (uma fatia vermelho-verde por vez) e encerra rodando **`/revisar-codigo-mp`**, uma revisão em dois eixos (Padrões + Spec) do diff, antes de comitar. Recorra a **`/tdd-mp`** sozinha quando você só quiser construir um comportamento concreto começando pelos testes, sem uma spec completa, e a **`/revisar-codigo-mp`** sozinha sempre que quiser revisar uma branch ou PR contra um ponto fixo.

### Higiene de contexto

Mantenha os passos 1–3 em **uma única janela de contexto ininterrupta** (não compacte nem limpe até depois do `/gerar-tickets-mp`), para que a sabatina, a spec e os tickets construam todos sobre o mesmo raciocínio. Cada `/implementar-mp` então começa do zero, trabalhando a partir do ticket.

O limite disso é a **[zona inteligente](https://www.aihero.dev/ai-coding-dictionary/smart-zone)**: a janela (~150 mil tokens nos modelos de ponta) dentro da qual o modelo ainda raciocina com nitidez. Se uma sessão se aproximar dela antes do `/gerar-tickets-mp`, não force com o desempenho degradado; dê `/compact` na fronteira de fase mais próxima e siga (veja Fronteiras de fase).

## Fronteiras de fase

Na fronteira entre duas fases há cinco opções: Continuar, `/clear`, `/handoff-mp`, Subagente e `/compact`.

Leia [references/fronteiras-de-fase.md](references/fronteiras-de-fase.md) para a árvore ordenada: as cinco perguntas, o raciocínio por trás de cada ramo, e por que o custo das fontes primárias faz de **Continuar** a primeira a ser descartada. Tome a decisão **na** fronteira; no meio de uma fase, continue ou divida o restante em subagentes.

Leia `references/fronteiras-de-fase-resumo.md` quando só precisar da definição de fase e do resumo de uma linha de cada uma das cinco opções.

## Fora do fluxo principal

Índice de uma linha por skill. A descrição completa fica no arquivo indicado; leia-o antes de recomendar ou explicar a skill.

Leia `references/entradas-e-apoio.md` quando a situação for uma entrada de acesso (issues cruas se acumulando, algo quebrado, empreitada grande demais para uma sessão), manutenção da base de código ou um problema de vocabulário:

- `/triagem-mp`: bugs e pedidos que você não criou se acumulando.
- `/diagnosticar-bugs-mp`: alguma coisa quebrou e resiste a uma primeira olhada.
- `/mapear-caminho-mp`: empreitada enorme e nebulosa, grande demais para uma sessão.
- `/melhorar-arquitetura-mp`: tempo livre para manter a base de código boa para agentes.
- `/modelagem-de-dominio-mp`: afiar a linguagem de domínio do projeto (`CONTEXT.md`, ADRs).
- `/design-de-codebase-mp`: vocabulário de módulos profundos para projetar o formato de um módulo.

Leia `references/skills-avulsas.md` quando a situação estiver totalmente fora do fluxo principal, ou antes do primeiro fluxo de engenharia (pré-requisito):

- `/sabatina-mp`: sozinha, a primitiva de entrevista, com ou sem estado.
- `/resolver-conflitos-merge-mp`: você já está no meio de um conflito de merge ou rebase.
- `/prototipar-mp`: pergunta de design difícil de resolver no papel.
- `/pesquisar-mp`: delegar o trabalho braçal de leitura a um agente em segundo plano.
- `/gerar-questionario-mp`: o que te trava está na cabeça de outra pessoa.
- `/mago-de-scripts-mp`: passos que só um humano pode dar.
- `/perguntas-simples`: corretivo para uma mensagem que não foi compreendida.
- `/ensinar-mp`: aprender um conceito ao longo de várias sessões.
- `/escrever-para-agentes-mp`: escrever documentos que agentes consomem.
- `/configurar-skills-matt-pocock-mp`: pré-requisito; rode antes do seu primeiro fluxo de engenharia.
