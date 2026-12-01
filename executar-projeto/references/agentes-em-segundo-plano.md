# Agentes em segundo plano

Detalhe da seção "Caminho" da `executar-projeto`. O coordenador despacha, administra a fila, confere e decide o PR; cada agente executa um ticket. Nomes de ferramenta e de modelo por plataforma: [`plataformas.md`](plataformas.md).

Em tarefa planejada, siga a `implement-spec` do Matt como está escrita; esta página acrescenta o que ela não diz. Onde as duas conflitam, vale a do Matt.

## 1. O que vai para agente

Um ticket ou fatia vai para agente quando passa nas quatro checagens:

- **Um módulo** (pasta ou pacote com dono claro). Cruzou dois: vira duas fatias ou fica com o coordenador.
- **Nenhuma decisão em aberto.** O que o agente precisaria decidir já está no ticket ou no despacho.
- **Pronto verificável** por um comando ou por leitura objetiva.
- **Independente** do que está em andamento, ou com o bloqueio nomeado.

O que exige conversa com o usuário fica com o coordenador.

## 2. Nível

Escolha o mais barato que resolve. Os três rodam com esforço `low`.

| Nível | Serve para |
|---|---|
| `leve` | Mecânica com padrão já decidido: renomear, mover, replicar o mesmo ajuste, rodar e relatar. |
| `medio` (padrão) | Implementação dentro do módulo seguindo convenção visível: componente, endpoint, teste, migration aditiva. |
| `alto` | Decisão de desenho, regra de negócio, migration com gate, defeito sem causa conhecida. |

## 3. O ticket: três campos do coordenador

Além do que a `to-tickets` escreve, cada ticket carrega:

- `Blocked by:` os tickets que o bloqueiam. Ele está na **fronteira** quando todos estão `done`. O item `sim do usuário` só sai com o sim.
- `Status:` `ready-for-agent` ao criar; `claimed` quando o coordenador o pega, gravado **antes** de qualquer trabalho; `done` ao mesclar. Só o coordenador grava este campo. É ele que permite retomar sem refazer.
- `Nível:` `leve`, `medio` ou `alto`; ou `coordenador`, para o que não é despachado (publicação, conversa com o usuário).

Em tracker que tem estado próprio (Jira, GitHub), use o estado nativo equivalente em vez da linha `Status:`.

## 4. O despacho

O despacho é a única entrada do agente. Comunique por **ponteiros** (ticket, spec, notas, commits); não copie o que já está acessível. Caminhos, portas e comandos vão no despacho, nunca no ticket, porque envelhecem.

```
TICKET: <caminho ou chave>          SPEC: <caminho ou chave>
OBJETIVO: <uma frase, resultado esperado>
FORA DO ESCOPO: <o que ele vai ver e deve deixar quieto>
BRANCH: <nome>   WORKTREE: <caminho absoluto>   PORTAS: <se sobe servidor>
PASTA TEMPORÁRIA: <própria; ninguém lê nem grava na de outro agente>
PASTA PRINCIPAL: <caminho absoluto; relatórios e questions/ ficam lá>
SKILLS A LER: <caminhos absolutos dos SKILL.md: tdd e as que o ticket usa>
BATERIA: <comando literal, restrito ao módulo>
O DONO DECIDIU: <só o que está em answers/, na spec ou no arquivo de regras>
ORIENTAÇÃO DO COORDENADOR, A CONFIRMAR: <o resto>
REGRA DE PROVA: código de saída medido sem pipe; saída do teste vermelho antes do verde.
```

- As duas listas ficam separadas, com esses títulos: agente que recebe tudo junto relata orientação do coordenador como "decisão do dono".
- **Lacuna de regra de negócio é relatada, não decidida.** O agente segue no que não depende dela, grava a dúvida em `questions/` da pasta principal e a devolve no relatório.
- Subagente pode não ter a ferramenta de skills: por isso os caminhos absolutos dos `SKILL.md`.
- O campo `Status` do ticket não é dele.

## 5. Preparar e lançar

Cada ticket tem branch e worktree próprias. A worktree é irmã do checkout, nunca dentro dele:

```bash
git worktree add "../<repo>-<CHAVE>-<modulo>" -b "<tipo>/<CHAVE>-<modulo>-<slug>" <branch de integração>
```

Worktree nova não tem dependências, arquivos ignorados pelo git nem banco: o agente que precisa rodar a aplicação prepara a dele.

Lance em segundo plano, com o despacho como prompt.

- **Até 3 agentes ao mesmo tempo; no máximo 2 que sobem servidor ou navegador.** Acima disso a máquina sobrecarrega e o teste de ponta a ponta falha por tempo, sem defeito real. Os de só leitura não contam.
- Sessão sem subagentes: execute os tickets em sequência no próprio chat, na ordem dos bloqueios.
- **Espere cada agente terminar antes de encerrar o turno.** Parar a sessão coordenadora não para os agentes que ela criou; antes de apagar ou reaproveitar uma worktree, confira que nenhum processo trabalha nela.

## 6. Fila e dúvidas

- Entrega chegou: confira (seção 7), mescle e, no mesmo turno, lance o que a fronteira liberou.
- **Dúvida relatada vira pergunta na hora**, uma por vez, sem parar os outros tickets. Responda você quando a spec ou `answers/` respondem; leve ao usuário quando não. Relance o mesmo ticket, na mesma branch, com a decisão em "O dono decidiu".
- **Pausa ou limite de uso:** peça a cada agente o estado dele (o que fez, o que falta, o que está sem commit), grave o `Status` de cada ticket e use `handoff-projeto` no coordenador.

## 7. Conferir e mesclar

Na worktree do ticket, nesta ordem. Pare na primeira reprovação e devolva o ticket com a lista.

1. **Escopo.** `git diff <integração>...<branch> --stat` mostra só o módulo do despacho.
2. **Commits** por módulo, em Conventional Commits, com a chave do Jira.
3. **Prova.** O relatório traz a saída literal da bateria, com código de saída, e o vermelho antes do verde. Rode de novo só se veio sem a saída ou se houve commit depois dela.
4. **Pronto**, item a item, contra o ticket.
5. **Migrations**, quando a branch traz alguma: os gates que o arquivo de regras nomeia.

**Merge só depois das provas.** Se a integração não andou desde que a branch saiu dela e as provas rodaram naquele commit, o merge é um fast-forward, sem repetir nada. Senão, mescle a ponta da integração na branch do ticket, rode ali a bateria do módulo e só então avance a integração. A bateria completa do projeto roda uma vez por onda de tickets paralelos e uma vez antes de o PR sair do rascunho, não a cada merge.

Tickets paralelos que criam migration com o mesmo número: o segundo a mesclar regenera a dele sobre a integração; nunca se edita a migration já mesclada.

## 8. Retomada

Antes de tudo, confira que nenhum agente de outra sessão ainda trabalha nas worktrees. Depois, leia a fronteira: `done` não se refaz. Ticket `claimed` sem agente vivo é conferido (worktree e commits) e volta a `ready-for-agent`, ou é mesclado se estava pronto. Trabalho sem commit numa worktree fica guardado como referência: não se mescla (ninguém o provou) nem se apaga às cegas; pergunte ao usuário se aproveita ou descarta.

## 9. PR e limpeza

Um PR por spec, na branch de integração; em tarefa direta com fatias, um PR por módulo. Com tudo `done`, rode a `code-review` do Matt na branch do PR e corrija os achados em um agente só. O PR sai do rascunho com a bateria completa verde; com pendência, segue rascunho com a lista no corpo. O merge é do usuário.

Ticket mesclado: `git worktree remove` da worktree dele; a branch fica até o merge do PR.

## Limpeza depois do merge

Vale com duas condições juntas: o PR foi mesclado **e** o usuário aprovou a produção. Antes disso a branch local é o caminho mais curto para corrigir. Com o "sim" do usuário, apague só o que é local; no GitHub a branch fica como histórico.

1. Confira que nada ficou só no PC: `git status` limpo e `git log origin/<branch>..<branch>` vazio. Commit sem push: faça o push antes.
2. Worktrees da tarefa: `git worktree remove <pasta>` e `git worktree prune`.
3. Branch local: volte para a branch principal, `git pull`, depois `git branch -d <branch>`. Se o `-d` recusar, pare e avise; não use `-D`. Não rode `git push origin --delete`.
4. Docker da branch: `docker compose -p <projeto da branch> down` e as imagens criadas para ela. Volume com dados (`down -v`) só com um "sim" à parte, dizendo o que se perde.
5. Diga em uma linha o que saiu e o que ficou.
