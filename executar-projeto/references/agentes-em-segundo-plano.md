# Agentes em segundo plano

Referência do passo 6 da `executar-projeto` para tarefa complexa. O coordenador planeja, lança, administra a fila, revisa e decide o PR. Cada agente executa uma fatia e entrega PR em rascunho. Nomes de ferramenta e de modelo estão em [`plataformas.md`](plataformas.md).

## 1. Fatia

Uma fatia vai para agente quando passa nas quatro checagens:

- **Um módulo** (pasta ou pacote com dono claro). Cruzou dois módulos: vira duas fatias ou fica com o coordenador.
- **Nenhuma decisão em aberto.** O que o agente precisaria decidir já está no brief.
- **Definição de Pronto verificável** por um comando ou por leitura objetiva.
- **Independente** das fatias em andamento, ou com a dependência nomeada.

O que reprova fica com o coordenador, assim como tudo que exige conversa com o usuário.

## 2. Nível

Escolha o nível mais barato que resolve. O nível entra na tabela de fatias do plano; a confirmação do plano cobre a escolha, sem pergunta separada.

| Nível | Serve para |
|---|---|
| `leve` | Mecânica com padrão já decidido: renomear, mover, replicar o mesmo ajuste, rodar e relatar. |
| `medio` (padrão) | Implementação dentro do módulo seguindo convenção visível: componente, endpoint, teste, migration aditiva. |
| `alto` | Decisão de desenho, regra de negócio, migration com gate, defeito sem causa conhecida. |

Em Loop, use o nível da tabela e registre como premissa.

## 3. Preparar

Cada fatia tem branch e worktree próprias. A worktree é irmã do checkout, nunca dentro dele:

```bash
git worktree add "../<repo>-<CHAVE>-<modulo>" -b "<tipo>/<CHAVE>-<modulo>-<slug>" main
```

Copie para a worktree os arquivos ignorados pelo git que ela precisa para rodar (o arquivo de regras do projeto lista quais). Pule a instalação de dependências quando a fatia não precisa subir a aplicação.

O brief é a única entrada do agente:

```
FATIA: <nome curto>
OBJETIVO: <uma frase, resultado esperado>
MÓDULO: <pasta>   ARQUIVOS: <lista, ou "os do módulo">
FORA DO ESCOPO: <o que ele vai ver e deve deixar quieto>
CHAVE: <PROJ-123 ou "sem Jira">
BRANCH: <nome>   WORKTREE: <caminho absoluto>
BATERIA: <comando literal, restrito ao módulo. Ex.: npx vitest run src/lib/x.test.ts>
DEFINIÇÃO DE PRONTO:
- <item verificável>
DECISÕES JÁ TOMADAS: <premissas e respostas do usuário que afetam a fatia>
```

A `BATERIA` do brief cobre só o módulo da fatia. A bateria completa do projeto é do coordenador (seção 6).

## 4. Lançar

Lance pelo mecanismo de subagentes da plataforma (`plataformas.md`), em segundo plano, com o brief como prompt. Até 3 agentes ao mesmo tempo; o quarto espera na fila. Se a sessão não tem subagentes, execute as fatias em sequência no próprio chat, na ordem das dependências.

## 5. Fila

A fila é a seção "Fatias" do plano, uma linha por fatia:

| Fatia | Nível | Depende de | Branch | Estado |
|---|---|---|---|---|

Estados: `na fila` → `rodando` → `entregue` → `revisada: pendente` ou `revisada: pronta`.

- Entrega chegou: revise e, no mesmo turno, lance a próxima fatia cuja dependência esteja pronta. Não espere cobrança.
- Pergunta no relatório do agente: responda quando o plano responde; leve ao usuário quando não. Relance a mesma fatia, na mesma branch, com a decisão no brief.
- A fila termina com todas as fatias em `revisada: pronta`.

## 6. Revisar

Na worktree da fatia, nesta ordem. Pare na primeira reprovação.

1. **Escopo.** `git diff main...<branch> --stat` mostra só o módulo do brief.
2. **Commits.** `git log main..<branch> --oneline`: atômicos, Conventional Commits, chave do Jira.
3. **Bateria da fatia.** Leia o resultado literal no relatório do agente. Rode de novo só se o relatório veio sem a saída ou se houve commit depois dela.
4. **Definição de Pronto**, item a item.
5. **Migrations**, quando a branch traz alguma: os gates que o arquivo de regras do projeto nomeia.

Aprovada nas cinco, rode a **bateria completa do projeto uma vez** sobre o que vai virar PR. Quando várias fatias entram no mesmo PR, a bateria completa roda uma vez, no fim, não por fatia.

- Tudo verde: marque o PR como pronto para revisão (`gh pr ready <n>`). Estado `revisada: pronta`.
- Qualquer pendência: o PR segue rascunho com as pendências no corpo. Estado `revisada: pendente`. Relance a fatia com a lista de pendências como brief.

## 7. PR e limpeza

Um PR por módulo. Duas fatias no mesmo módulo: a segunda rebaseia sobre a primeira e entra no PR dela. Fatia que cruzou módulos apesar do brief: separe por `cherry-pick` antes de revisar.

O merge é do usuário. Fatia pronta: `git worktree remove "../<repo>-<CHAVE>-<modulo>"`; a branch fica até o merge.
