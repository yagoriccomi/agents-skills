# Decisões — redesenho-gerenciar-executar — 2026-12-01

**Contexto:** redesenho das skills `gerenciar-projeto` e `executar-projeto` para usar as skills do Matt Pocock e trazer melhorias da `planejar-v9`. As perguntas saíram do roteiro colado pelo usuário e do que a leitura da Master mostrou.
**Modo:** levantar

| # | Peso | Pergunta | Decisão | Consequência |
|---|---|---|---|---|
| 1 | Bloqueante | Qual versão das skills do Matt usar? | Apagar as dubladas (`-mp`) e instalar pelo plugin, que se atualiza sozinho. Um patch na raiz traduz só a `description`; nome e instruções ficam em inglês. | Criados `atualizar-matt-skills.ps1` e `matt-skills.descricoes.pt-BR.json`; as skills citam os nomes em inglês. |
| 2 | Bloqueante | Como dividir o roteiro entre as duas skills? | Gerenciar avalia, executar faz. | `gerenciar-projeto` cobre os passos 0 e 1; `executar-projeto` cobre o passo 2 e a entrega. |
| 3 | Importante | O Modelo V vale para qual tamanho? | Sempre, proporcional ao tamanho. | Tarefa simples passa pelas três fases em poucas linhas; complexa faz o modelo completo com relatório em arquivo. |
| 4 | Importante | Quais melhorias da `planejar-v9` entram? | Pacote completo. | Retomada pela situação dos tickets, regra de prova, despacho com "O dono decidiu", dúvida na hora, alcance, aviso de tempo e custo, limite de 2 agentes com servidor, merge só depois das provas, relatório separando provado de não provado. Sem modo aprendizado. |
| 5 | Importante | Onde mora a regra de `questions/` e `answers/`? | Gravar em `questions/` e ler `answers/` é do chat; ler `questions/` e gravar `answers/` é da `perguntas-simples`. | Regra descrita em `references/duvidas.md` das duas skills e na `perguntas-simples`. |
| 6 | Importante | Onde aplicar a tabela de modelos dos subagentes? | Todas as plataformas. | Agentes de Claude, Codex e Antigravity com esforço `low`; Codex com modelo por nível; tabela em `plataformas.md`. |
| 7 | Bloqueante | O que fazer com as `-mp` que não estão no plugin? | Apagar todas as `-mp`. | Saem também as 10 sem equivalente no plugin: pre-commit, guardrails-git, exercícios, shoehorn, três de escrita, loop, módulos TS e resolver-conflitos-merge. |
| 8 | Bloqueante | A `handoff-mp` adaptada ou o `/handoff` original? | Manter a adaptada, renomeada. | Virou `handoff-projeto`; o `handoff` do plugin fica para uso avulso. |
| 9 | Importante | Antigravity e OpenClaude, que não têm plugin com atualização automática? | Cópia renovada a cada sync. | O `atualizar-matt-skills.ps1` baixa o repositório e espelha as 27 skills nas duas plataformas. |
| 10 | Importante | Em quais máquinas instalar agora? | Só esta; script para as outras. | Plugin instalado e traduzido nesta máquina; a frota recebe no próximo sync. |

**Confirmações** (decisões antigas que continuam valendo): `SKILL.md` curto com o detalhe em `references/`; scripts `.ps1` em ASCII puro; PR nunca mergeado pelo agente.
**Premissas** (não perguntadas): o planejamento usa `wayfinder` quando o trabalho passa de uma sessão e `to-spec` com `to-tickets` quando cabe em uma; o template `plano-de-execucao` saiu, porque o plano agora mora no tracker do projeto; os agentes do Claude seguem com os apelidos `haiku`, `sonnet` e `opus`.
**Ainda em aberto:** rodar o `sync-skills.ps1` (o validador reprova três skills fiscais com mudanças em andamento que não são deste trabalho); push para o remoto; levar o plugin à frota.
