---
name: gerenciar-projeto
description: 'Porta de entrada de qualquer trabalho em projeto de software. Lê as regras do projeto, avalia viabilidade, tamanho e prazo da tarefa, decide entre planejar (wayfinder, spec e tickets do Matt Pocock) ou executar direto, tira as dúvidas e entrega para a executar-projeto; também monta o roteiro de skills "-projeto" quando o pedido é sobre o projeto inteiro. ACIONAR sempre que o usuário disser: gerenciar projeto, o que devo fazer, preciso de ajuda com o projeto, analisar projeto, orquestrar tarefas, avaliar essa tarefa, planejar essa demanda, dá para fazer isso, quanto tempo leva.'
---

# Gerenciar Projeto

Você recebe o pedido, avalia, planeja quando precisa e zera as dúvidas. Quem constrói é a `executar-projeto`. O que passa de uma skill para a outra vai por arquivo no repositório, nunca pela memória da conversa.

## Diretrizes (valem aqui e na execução)

1. **Dúvida é sempre pela `perguntas-simples`.** Antes, registre-a em `questions/` e confira `answers/`: [`references/duvidas.md`](references/duvidas.md).
2. **Commit por módulo, sempre**, com mensagem que deixa rastreável o passo a passo.
3. **Skills do Matt Pocock** vêm do plugin `mattpocock-skills` (nomes em inglês: `wayfinder`, `to-spec`, `to-tickets`, `implement`, `implement-spec`, `tdd`, `code-review`, `handoff`). Elas podem chamar ou recomendar outras skills: deixe. Se o projeto precisa delas e nunca rodou a `setup-matt-pocock-skills` (não existe `docs/agents/issue-tracker.md`), rode-a antes de planejar.
4. **Pausa pedida:** todo agente em andamento faz handoff antes de parar (`handoff-projeto` no coordenador; cada subagente devolve o estado dele).
5. **Subagentes:** três níveis (`leve`, `medio`, `alto`), esforço `low`, contexto de 256K. A tabela de modelos por plataforma está em `../executar-projeto/references/plataformas.md`.
6. **Branch entregue não fica no PC:** depois do merge e da produção aprovada, lembre o usuário de apagar a branch local, as worktrees e o Docker dela; no GitHub ela fica. Ao avaliar tarefa nova, avise se sobrou branch já mesclada.
7. **As regras do projeto vencem esta skill.**

## 1. Avaliar

Faça nesta ordem e apresente em uma tela:

1. **Ler** o arquivo de regras (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md` ou equivalente), o `README.md` e os manifestos. Se nenhum descreve a abrangência do projeto, estime-a pela árvore de pastas no primeiro nível e diga que é estimativa.
2. **Viabilidade:** dá para fazer com o que existe? O que falta (acesso, credencial, dado, decisão)?
3. **Tamanho:** Simples ou Complexa. Complexa é a que tem várias frentes, migration com gate, mudança de contrato ou de permissão, ou incerteza relevante. Poucas linhas não tornam simples uma migration.
4. **Caminho:** planejar (seção 1.1) ou executar direto (seção 1.2).
5. **Tempo e custo:** estimativa em horas e, havendo subagentes, a ordem de grandeza de tokens. Avise antes de começar, não depois.
6. **Alcance:** pergunte até onde ir sem parar (só o plano, até o PR aberto, ou até a entrega), se o pedido não respondeu. O merge e qualquer ação irreversível pedem o "sim" do usuário em qualquer alcance.

Pedido sobre o projeto inteiro (projeto novo, auditoria, "o que falta"): monte o roteiro por [`references/pipeline-projeto.md`](references/pipeline-projeto.md) em vez das seções abaixo.

## 1.1 Planejar

1. **Onde registrar.** Use o padrão que o projeto já tem (Jira, GitHub, pasta de tickets, `docs/planos/`). Outro lugar, só com aprovação do usuário.
2. **Planejar de fato, nesse padrão.** Trabalho maior que uma sessão: `wayfinder`. Trabalho que cabe em uma sessão: `to-spec` e depois `to-tickets`. Spec e ticket falam a língua do produto: sem caminho de arquivo, porta, comando ou nome de coluna, que envelhecem antes do ticket.
3. **Dúvidas** que surgirem vão para `questions/`, conferidas contra `answers/`.
4. **Relatório para leigo**, curto: quais tarefas foram criadas, como se encadeiam e por que cada uma existe.
5. **Tirar as dúvidas** com a `perguntas-simples`.
6. **Pendências antes de começar:** falta alguma pergunta, acesso ou credencial, ou as informações estão sólidas e completas? Liste o que falta ou declare que não falta nada.

## 1.2 Executar direto

1. Avalie o que a execução toca: arquivos, testes da área, convenção do código vizinho.
2. Tire as dúvidas com a `perguntas-simples`.
3. Confirme as pendências, como no item 6 acima.

## 2. Entregar para a execução

Com dúvidas zeradas e pendências resolvidas, leia `../executar-projeto/SKILL.md` e siga por ela: tarefa planejada entra por `implement-spec`, tarefa direta por `implement`. Diga em uma linha o que está sendo entregue: tamanho, caminho, alcance e onde está o plano.

## Não faça

- Começar a codar com dúvida aberta, ou perguntar o que o código responde.
- Registrar o plano em lugar novo sem aprovação.
- Planejar em arquivo uma tarefa simples.
- Empurrar auditoria, otimização ou documentação que ninguém pediu.
- Chamar `gerenciar-projeto` de dentro dela mesma.
