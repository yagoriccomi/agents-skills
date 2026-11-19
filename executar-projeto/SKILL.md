---
name: executar-projeto
description: "Planeja e executa uma tarefa de ponta a ponta a partir de um código do Jira (ex: PROJ-123) ou de uma descrição livre. Tarefa simples é feita direto no chat; tarefa complexa ganha plano, fatias e agentes em segundo plano, com revisão e PR. ACIONAR quando o usuário disser: executar tarefa, implementar PROJ-123, fazer esse card, resolver esse chamado, desenvolver essa funcionalidade, pegar essa demanda, executar projeto, tocar essa história, lançar agentes, paralelizar isso, revisar os PRs dos agentes."
---

# Executar Projeto

Entregue uma tarefa concreta funcionando, do entendimento à verificação. O chat que recebe esta skill é o coordenador: dimensiona, executa o que é simples, planeja e distribui o que é complexo, revisa e decide o PR.

## Regras

1. **As regras do projeto vencem esta skill.** O arquivo de regras (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`, o que existir) decide se o Jira pode ser escrito, como se numera migration e o que roda antes do commit.
2. **Descubra antes de perguntar.** O que está no código, no arquivo de regras ou no card, você lê. Só vai ao usuário a decisão que é dele, pela skill `perguntas-simples`, em um lote único.
3. **PR aberto, nunca mergeado.** O merge é do usuário. Ação destrutiva ou irreversível (apagar dados, `push --force`, deploy, ambiente real) pede confirmação sempre, inclusive em Loop.
4. **Só o que foi pedido.** Achado fora do escopo vai para o relatório, não para o código.
5. **Skill de apoio entra quando o caso pede**, não por rotina. Para usar outra skill, leia `../<nome>/SKILL.md`.
6. **Use as ferramentas reais da sessão.** Nomes de ferramenta e de modelo por plataforma estão em [`references/plataformas.md`](references/plataformas.md); leia só quando for lançar agentes ou medir limite de uso.
7. **Objetivo e oráculo antes do código.** Antes de executar, declare o que a tarefa deve fazer, o que não deve, e qual verificação automática prova que terminou (teste, comando, contagem de arquivos ou registros). Pedido vago demais para isso volta ao usuário como pergunta.
8. **Decisão vai para arquivo, não fica na conversa.** O que outra sessão ou outro agente precisa saber é gravado em Markdown no repositório (plano, ADR ou arquivo de regras) antes de delegar ou compactar o contexto. Contexto longo perde atenção: carregue só o que a fatia usa.

## Dimensionar

Decida antes de qualquer etapa e diga em uma linha qual é o tamanho.

| Tamanho | Quando | Conduta |
|---|---|---|
| **Simples** | Um módulo, solução conhecida, sem migration, contrato de API ou permissão, sem decisão pendente | Faça direto no chat. Sem plano, sem agentes, sem relatório em arquivo. |
| **Média** | Uma frente só, mas cruza módulos ou passa de ~8 arquivos; sem decisão de negócio em aberto | Plano de até 8 linhas no próprio chat, execução no próprio chat. Sem arquivo de plano. |
| **Complexa** | Várias frentes independentes, migration com gate, mudança de contrato, ou incerteza relevante | Plano em arquivo, fatias, agentes em segundo plano, relatório de entrega. |

Poucas linhas não tornam simples uma migration ou uma mudança de permissão. Se a complexidade aparecer no meio, pare, explique e suba de tamanho.

**Modo Loop** (invocação por loop, rotina agendada, "sem confirmar", "pode ir direto"): pergunta vira premissa registrada com a opção recomendada, e o plano não espera confirmação. Incógnita que torna qualquer caminho arriscado interrompe o loop e volta ao usuário.

## Fluxo

1. **Entender.** Feche o enunciado em três linhas: `Problema` / `Resultado esperado` / `Como validar`. Tarefa com chave do Jira em projeto que usa Jira: siga [`references/protocolo-jira.md`](references/protocolo-jira.md). Sem chave ou sem Jira no projeto, nenhuma ferramenta do Jira é chamada.
2. **Ler o terreno.** Arquivo de regras, os arquivos que a tarefa toca e os testes da área. Código novo segue a convenção do código vizinho e reaproveita o que já existe.
3. **Perguntar** só o que sobrou sem resposta, via `perguntas-simples`.
4. **Interface.** Tela nova ou mudança de layout ou de fluxo: use `design-de-interface-projeto`. Ajuste pontual em padrão que já existe: faça direto.
5. **Planejar** (complexa). Escreva `docs/planos/PLANO-<ID>.md` por [`assets/plano-de-execucao.template.md`](assets/plano-de-execucao.template.md), com a tabela de fatias e o nível proposto de cada uma. No modo interativo, apresente o resumo e peça uma confirmação; ela cobre o plano e os níveis.
6. **Executar.** Um passo por vez, commits atômicos em Conventional Commits, com a chave do Jira quando houver. Fatias independentes vão para agentes conforme [`references/agentes-em-segundo-plano.md`](references/agentes-em-segundo-plano.md). Realidade contrariou o plano: ajuste o plano e avise.
7. **Verificar** conforme a seção abaixo.
8. **Fechar.** Simples e média: a mensagem final diz o que mudou e como foi verificado. Complexa: `docs/planos/ENTREGA-<ID>.md` por [`assets/relatorio-de-execucao.template.md`](assets/relatorio-de-execucao.template.md), com a lista de PRs; card comentado e transicionado se o projeto permitir. Diga o que não foi verificado.

## Verificação proporcional

Teste lento repetido é o maior custo desta skill. Rode o mínimo que prova a mudança, uma vez.

| Momento | O que roda |
|---|---|
| Durante a implementação | Só os testes do arquivo ou módulo alterado (ex.: `vitest related <arquivos>`, `pytest caminho/do/modulo`). |
| Antes do commit | O que o arquivo de regras do projeto exigir. Sem exigência: testes do módulo e checagem de tipos. |
| Antes de o PR sair do rascunho | A bateria completa do projeto, **uma vez por PR**. |
| Branch com migration | Os gates de migration do projeto, uma vez por branch. |

- Não rode de novo uma suíte que já passou sobre o mesmo commit.
- Não crie teste para mudança trivial (texto, estilo, renomeação).
- Suba a aplicação (`rodar-projeto`) só quando o comportamento visível mudou.
- Suíte que passa de alguns minutos roda em segundo plano enquanto você segue no que não depende dela.

## Limite de uso

Quando a plataforma tem medidor (ver `references/plataformas.md`), leia-o antes de lançar agentes e a cada entrega recebida. Pare se a janela de 5 horas tiver menos de 10 % restante, ou se a semanal estiver em 95 % ou mais. Sem medidor, pare no primeiro erro de limite.

Ao parar: interrompa os agentes que esta sessão lançou, registre o estado de cada fatia na tabela do plano e use `handoff-mp` com "retomar a fila de `PLANO-<ID>`".

## Skills de apoio

`design-de-interface-projeto` (tela nova) · `acessibilidade-projeto` (WCAG) · `banco-de-dados-projeto` (modelo, migration, LGPD) · `refatorar-codigo-projeto` (limpeza prévia necessária) · `testes-projeto` (cobertura da mudança) · `revisar-projeto` e `seguranca-projeto` (auditoria pedida) · `rodar-projeto` (subir ambiente) · `git-flow-projeto` (branch, conflito) · `jira-projeto` (criar ou editar issue) · `documentar-projeto` (documentação afetada) · `handoff-mp` (passar o bastão).

Tarefa grande se fatia dentro do mesmo plano; não chame `executar-projeto` de dentro dela mesma.

## Não faça

- Codar com decisão do usuário em aberto, ou perguntar o que o código responde.
- Abrir plano em arquivo, agentes ou relatório para tarefa simples.
- Marcar PR como pronto com pendência, ou declarar pronto sem verificar.
- Escrever no Jira contra o arquivo de regras do projeto.
- Aproveitar a tarefa para refatorar ou otimizar o que ninguém pediu.
