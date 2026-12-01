# Fechar a rodada e registrar

Detalhe das seções 5 e 6 do `SKILL.md` da skill `perguntas-simples`: o tratamento das respostas e o arquivo de registro em `answers/`. As seções citadas ("seção N") são as do `SKILL.md`.

## Tratar as respostas

Quando as respostas chegarem:

- Resposta que abre dúvida nova, ou que libera perguntas que dependiam dela, recalcula a fronteira: faça a rodada seguinte, recapitulando em uma linha cada resposta anterior.
- Resposta que contradiz algo já decidido na conversa, num documento citado ou num `answers/` anterior: aponte a contradição, com a origem e a data da decisão antiga, e pergunte qual das duas vale, em vez de seguir com as duas.
- "Não sei" vira a recomendada, marcada como **premissa**.

## Montar o caminho do registro

Toda sessão com pelo menos uma resposta termina gravada no projeto, para que handoffs, planos e o `COORDENACAO.md` apontem para o registro em vez de copiá-lo, e para que a seção 1 encontre a decisão da próxima vez. O caminho é:

```
<raiz do projeto>\answers\<AAAA_MM_DD> <tarefa> <NNN>.md
```

Resolva cada parte, criando a pasta se faltar:

1. **Raiz do projeto**: a pasta pai do `.git` devolvido por `git rev-parse --git-common-dir` (sobrevive a worktrees apagadas). Sem git, o diretório de trabalho atual.
2. **Data**: a de hoje.
3. **Tarefa**: a chave do Jira (`RT-626`), lida da branch, dos commits ou da conversa; sem chave, um slug curto em kebab-case do tema (`reservas-duplicadas`). Sem nenhum dos dois, pergunte.
4. **Contagem**: três dígitos, por tarefa: o maior `NNN` já existente para essa tarefa em `answers/` mais um; `001` se não houver nenhum. Liste a pasta antes de numerar.

Exemplo: `C:\repos\snake-server\answers\2026_10_07 RT-626 002.md`.

## Conteúdo do arquivo

```markdown
# Decisões — <tarefa> — <AAAA-MM-DD>

**Contexto:** <uma ou duas linhas sobre a tarefa e o que motivou as perguntas>
**Modo:** levantar | só bloqueantes | reformular

| # | Peso | Pergunta | Decisão | Consequência |
|---|---|---|---|---|
| 1 | Importante | <resumo da pergunta> | <alternativa escolhida> | <o que muda> |

**Confirmações** (decisões antigas que continuam valendo): <lista com origem e data, ou "nenhuma">
**Premissas** (recomendadas aceitas por "não sei" ou não perguntadas no modo só bloqueantes): <lista ou "nenhuma">
**Ainda em aberto** (dependiam de algo fora desta sessão): <lista ou "nenhuma">
```

## Fechar as dúvidas de `questions/`

Quando a rodada respondeu a linhas de `questions/`, troque em cada uma o `pendente` da coluna `Resposta` pelo caminho do arquivo de `answers/` e o número da linha (`answers/2026_10_07 RT-626 002.md #3`). Dúvida igual em mais de um arquivo de `questions/` recebe a mesma referência em todos, e a repetição é dita ao usuário em uma linha: é sinal de que a decisão merece ir para o arquivo de regras do projeto. Não apague arquivos de `questions/`: o histórico do que os agentes perguntam é o motivo de a pasta existir.

## Ao terminar

Termine informando o caminho do arquivo. Se outra skill ou tarefa chamou esta, devolva o caminho, a tabela e o controle a ela; se o usuário chamou esta skill sozinho, pare aí e espere o próximo pedido. Agir sobre as decisões é trabalho de quem pediu as perguntas, não desta skill.
