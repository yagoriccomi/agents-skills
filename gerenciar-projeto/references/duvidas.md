# Dúvidas: `questions/` e `answers/`

Detalhe da diretriz 1 da `gerenciar-projeto`. A ordem é trocada de propósito: a dúvida é gravada **antes** de se procurar a resposta, para que o usuário veja o que os agentes perguntam e o que se repete.

| Quem | Faz o quê |
|---|---|
| O chat (coordenador ou subagente) | Grava a dúvida em `questions/` e depois lê `answers/` |
| A skill `perguntas-simples` | Lê `questions/`, pergunta ao usuário e grava em `answers/` |

## Passo a passo

1. **Gravar.** Toda dúvida que só o usuário resolve vira uma linha em:

   ```
   <raiz do projeto>\questions\<AAAA_MM_DD> <tarefa> <NNN>.md
   ```

   Raiz: a pasta pai do `.git` devolvido por `git rev-parse --git-common-dir` (sobrevive a worktree apagada). Tarefa: a chave do Jira ou um slug curto. `NNN`: o maior número já usado para a tarefa mais um. Um arquivo por rodada; dúvidas da mesma rodada vão na mesma tabela.

2. **Conferir.** Procure cada dúvida em `answers/`, do arquivo mais novo para o mais antigo. Se a resposta existe, escreva na coluna `Resposta` o caminho do arquivo e o número da linha, e use a decisão sem perguntar de novo. Se não existe, a coluna fica `pendente`.

3. **Perguntar.** Com alguma linha `pendente`, use a `perguntas-simples`. Ela lê o arquivo, pergunta em lote, grava em `answers/` e devolve o caminho. Atualize a coluna `Resposta` com esse caminho.

Fato que o código, a configuração ou um comando de leitura respondem não é dúvida: leia, não grave.

## Conteúdo do arquivo

```markdown
# Dúvidas — <tarefa> — <AAAA-MM-DD>

**Quem pergunta:** <coordenador | agente <nível>, ticket <id>>
**Momento:** avaliação | planejamento | execução

| # | Peso | Dúvida | Por que surgiu | Recomendada | Resposta |
|---|---|---|---|---|---|
| 1 | Bloqueante | <uma decisão só> | <o que travou> | <opção e porquê> | pendente |
```

Pesos: **Bloqueante** (qualquer caminho pode estar errado sem a resposta), **Importante** (muda comportamento visível ou regra de negócio), **Detalhe** (a recomendada serve bem).

## Subagente

O subagente grava a dúvida no `questions/` da pasta principal, pelo caminho absoluto que o despacho traz, e a repete no relatório. Ele não pergunta ao usuário: quem leva a dúvida é o coordenador, na hora em que ela chega, sem parar os outros agentes.
