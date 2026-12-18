---
name: executar-projeto
description: "Executa uma tarefa de software já avaliada, de ponta a ponta, pelo Modelo V: define os critérios de teste antes de codar, implementa e valida camada por camada. Tarefa planejada entra por implement-spec e tarefa direta por implement (skills do Matt Pocock), com subagentes em três níveis quando compensa, até o push e o PR. ACIONAR quando o usuário disser: executar tarefa, implementar PROJ-123, fazer esse card, resolver esse chamado, desenvolver essa funcionalidade, pegar essa demanda, executar projeto, tocar essa história, lançar agentes, paralelizar isso, continue de onde parou, revisar os PRs dos agentes."
---

# Executar Projeto

Entregue a tarefa funcionando e provada. O chat que recebe esta skill é o coordenador: executa o que é simples, distribui o que é complexo, confere e abre o PR.

**Entrada.** A tarefa chega avaliada pela `gerenciar-projeto` (tamanho, caminho, alcance, dúvidas zeradas). Chegou sem isso? Leia `../gerenciar-projeto/SKILL.md` e faça a seção 1 dela primeiro. Tarefa com chave do Jira em projeto que usa Jira: [`references/protocolo-jira.md`](references/protocolo-jira.md).

## Regras

1. **As regras do projeto vencem esta skill** (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`).
2. **Dúvida é sempre pela `perguntas-simples`**, depois de gravada em `questions/` e conferida em `answers/`: [`references/duvidas.md`](references/duvidas.md). O que o código responde, você lê.
3. **Commit por módulo, sempre**, em Conventional Commits, com a chave do Jira quando houver. O histórico conta o passo a passo.
4. **PR aberto, nunca mergeado.** O merge é do usuário. Ação destrutiva ou irreversível (apagar dados, `push --force`, deploy, ambiente real) pede o "sim" na hora, em qualquer alcance; quem a executa é a sessão principal, nunca um subagente.
5. **Só o que foi pedido.** Achado fora do escopo vai para o relatório, não para o código.
6. **Decisão vai para arquivo.** O que outra sessão ou agente precisa saber fica no tracker, no plano ou no arquivo de regras antes de delegar ou compactar.
7. **Skills do Matt Pocock** vêm do plugin `mattpocock-skills` e podem chamar ou recomendar outras: deixe. Como invocar em cada plataforma: [`references/plataformas.md`](references/plataformas.md).

## Caminho

| Como a tarefa chegou | Entra por | Quem implementa |
|---|---|---|
| Planejada (spec e tickets no tracker) | `implement-spec` | Subagentes por ticket; o coordenador orquestra e não implementa |
| Direta, sem plano | `implement` | O próprio chat, ou subagentes se houver fatias independentes |

Subagentes ou tudo neste chat? Decida e diga em uma linha. Vale subagente quando há fatias independentes, cada uma em um módulo e sem decisão em aberto. Níveis (`leve`, `medio`, `alto`), despacho, fila e merge: [`references/agentes-em-segundo-plano.md`](references/agentes-em-segundo-plano.md).

## Modelo V

Toda tarefa segue [`references/modelo-v.md`](references/modelo-v.md), no peso do tamanho dela: descida (requisitos, arquitetura e design, cada um com o plano de teste da sua camada), base (código) e subida (unitário, integração, sistema, na ordem inversa).

**Regra de ouro:** não comece a implementar sem os critérios de validação de cada camada, e não dê a tarefa como concluída sem a subida completa. Na base, a `tdd` do Matt é o jeito de escrever cada unidade: o teste falha antes de passar.

## Loop

Enquanto a tarefa ou o épico não terminar:

1. **Desenvolva o máximo que puder**: pegue tudo o que está desbloqueado, sem esperar cobrança entre um ticket e o seguinte.
2. **Dúvida nova vira pergunta na hora**, uma por vez, sem parar o que não depende dela. Guardar dúvida para o fim junta decisões na pior hora.
3. **Realidade contrariou o plano:** ajuste o ticket ou o plano, registre e avise.

## Lote e sessão
Uma sessão não carrega um épico inteiro: cada compactação apaga detalhe, e o chat refaz ou erra o que já tinha resolvido.
- **Orquestrador enxuto:** o chat só despacha e confere. Um subagente por ticket pequeno, cada um com contexto novo, o ticket e os arquivos dele. Ticket que não cabe em uma fatia (um módulo, uma prova) é dividido antes de despachar. O coordenador lê só o tracker e o relatório curto de cada agente (estado, commit, prova), nunca o trabalho inteiro, para o contexto dele não inchar.
- **Lote:** no máximo 8 tickets por sessão. Épico maior vira vários lotes, um tracker por lote e **uma sessão nova por lote**, aberta com `handoff-projeto`.
- **Hora de parar e passar o bastão:** 3ª compactação na sessão, 2 dias corridos ou 40 subagentes lançados. Grave o estado de cada ticket no tracker, rode o `handoff-projeto` e encerre; não siga na mesma sessão.
- **Rodada agendada** (`/loop`, `CronCreate`): só com fim mensurável ("tickets X, Y e Z em Concluído"), teto de 6 rodadas ou 12 horas e nenhuma rodada nova se a anterior não avançou ticket. "Até restarem só bloqueios" não é fim.
- **Bloqueio que só o usuário resolve** (celular, segundo PC, decisão): não pare. Grave a pergunta em `questions/` pela `perguntas-simples`, marque o ticket como `Bloqueado` no tracker com o caminho da pergunta e siga com os tickets desbloqueados. Quando o usuário voltar e a resposta estiver em `answers/`, redespache só o ticket que dependia dela. Só sobraram tickets bloqueados? Liste as perguntas pendentes e encerre sem agendar nova rodada.
- **Depois de compactar ou retomar:** releia o tracker e o `git log`; o resumo da conversa não é fonte de verdade.
- **Prova no app real:** ticket de tela, terminal, rede ou integração só fecha com conferência no app real, em instância isolada, **ao fechar o ticket**, não no fim do lote. Teste com mock ou só unitário não prova isso.
- **Verificação:** um agente de verificação por ticket. Não relance sem mudança de código desde a última.
- **Falha de API** (429, 503) repetida: não retente em laço; registre no tracker e pare a rodada.

**Pausa pedida ou limite de uso:** interrompa os agentes que esta sessão lançou, grave o estado de cada ticket no tracker e use `handoff-projeto`; cada subagente devolve o estado dele antes de parar. Medidor de limite e regra de parada estão em `references/plataformas.md`.

**Retomada** ("continue de onde parou"): confira que nenhum agente antigo ainda trabalha nas worktrees, leia o tracker e siga pelo que está desbloqueado. O que está concluído não se refaz.

## Entrega

Quando tudo estiver concluído e a subida do Modelo V passou:

1. **Relatório** por [`assets/relatorio-de-execucao.template.md`](assets/relatorio-de-execucao.template.md): "Tarefa concluída em X tempo, com Y tarefas", resumo da entrega, validações com o status de cada camada, pendências e percentual de conclusão. Separe o que foi provado por execução do que ficou de fora. Tarefa simples: o mesmo conteúdo, na mensagem final.
2. **Push** da branch e PR aberto.
3. **Confirmação:** pergunte se o usuário aprova o merge ou quer testar no app antes (`rodar-projeto` sobe o ambiente).
4. **Limpeza depois do merge:** lembre o usuário, na mesma mensagem, de que a branch pode sair do PC e do Docker assim que o merge estiver feito **e** a produção aprovada; ela continua no GitHub. Só apague com o "sim" dele: [`references/agentes-em-segundo-plano.md`](references/agentes-em-segundo-plano.md), "Limpeza depois do merge".

## Skills de apoio

Entram quando o caso pede, não por rotina. Leia `../<nome>/SKILL.md`: `design-de-interface-projeto` (tela nova) · `acessibilidade-projeto` · `banco-de-dados-projeto` (modelo, migration, LGPD) · `refatorar-codigo-projeto` · `testes-projeto` · `revisar-projeto` e `seguranca-projeto` (auditoria pedida) · `rodar-projeto` · `git-flow-projeto` · `jira-projeto` · `documentar-projeto` · `handoff-projeto`.

## Não faça

- Codar com decisão do usuário em aberto.
- Declarar pronto sem a subida completa, ou com teste que nunca falhou.
- Implementar você mesmo um ticket de tarefa planejada: quem orquestra e implementa mistura contextos.
- Marcar PR como pronto com pendência, ou mergear.
- Aproveitar a tarefa para refatorar ou otimizar o que ninguém pediu.
