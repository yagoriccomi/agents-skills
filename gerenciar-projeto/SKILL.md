---
name: gerenciar-projeto
description: 'O orquestrador central da suíte. Analisa o estado atual do projeto, avalia a necessidade do usuário e invoca a skill especializada adequada (ou cadeia de skills) terminadas em "-projeto". ACIONAR sempre que o usuário disser: gerenciar projeto, o que devo fazer, preciso de ajuda com o projeto, analisar projeto, orquestrar tarefas.'
---

# Gerenciar Projeto

O usuário quer saber **o que fazer e em que ordem**. Diagnostique o estado do projeto, monte a cadeia mínima de skills `-projeto` que resolve o pedido, confirme e conduza a cadeia até o fim.

## Regras

1. **Só a suíte `-projeto`.** Monte o roteiro com skills cujo nome termina em `-projeto` (descubra as disponíveis no catálogo da sessão). Pedido fora da suíte: diga isso e aponte o caminho mais próximo dentro dela. Não chame `gerenciar-projeto` de dentro dela mesma.
2. **Cadeia mínima.** Cada skill carregada custa tempo e contexto. Inclua uma etapa só quando o pedido ou uma lacuna concreta do diagnóstico a justifica. "Fluxo completo" significa todas as etapas **aplicáveis**, não as 16.
3. **Ordem do pipeline.** Qualquer subconjunto respeita a ordem relativa e as precedências abaixo.
4. **Tarefa concreta vai para `executar-projeto`.** Um card do Jira ou uma demanda descrita não ganha roteiro aqui: delegue. Roteiro de projeto é desta skill; execução de tarefa é dela.
5. **Cada skill faz só o seu trabalho.** Quando uma etapa precisa do que outra skill cobre, encaminhe para ela em vez de improvisar. O que passa de uma etapa à seguinte vai por arquivo no repositório, não pela memória da conversa.

## Pipeline

| # | Skill | Quando entra |
|---|---|---|
| 1 | `criar-projeto` | Projeto novo: scaffold, stack, ambiente local |
| 2 | `git-flow-projeto` | Versionar desde o commit inicial; branches, hooks, `.gitignore` |
| 3 | `jira-projeto` | Projeto que usa Jira: épicos, histórias, rastreabilidade |
| 4 | `executar-projeto` | Uma tarefa concreta; ela mesma aciona as skills de 5 a 16 que precisar |
| 5 | `banco-de-dados-projeto` | Modelagem, migrations, dados hardcoded, LGPD |
| 6 | `refatorar-codigo-projeto` | Acoplamento ou duplicação que atrapalha o trabalho pedido |
| 7 | `design-de-interface-projeto` | Tela nova ou mudança de layout |
| 8 | `acessibilidade-projeto` | Depois de a interface existir |
| 9 | `testes-projeto` | Depois de o código existir |
| 10 | `otimizar-performance-projeto` | Só com gargalo medido |
| 11 | `revisar-projeto` | Auditoria de código, segurança e LGPD |
| 12 | `seguranca-projeto` | Auditoria de segurança aprofundada |
| 13 | `auditar-licencas-projeto` | Risco jurídico das dependências |
| 14 | `configurar-ci-cd-projeto` | Depois dos testes; pipeline com gate |
| 15 | `documentar-projeto` | Perto do fim |
| 16 | `rodar-projeto` | Subir o ambiente e entregar o link |

**Precedências:**

- Em projeto novo, `criar-projeto` → `git-flow-projeto` vêm antes de qualquer trabalho de banco, código ou interface. `jira-projeto` entra depois do Git, e só se o projeto usa Jira.
- `testes-projeto`, `revisar-projeto` e `otimizar-performance-projeto` exigem código existente.
- `acessibilidade-projeto` depois de `design-de-interface-projeto`.
- `configurar-ci-cd-projeto` depois de `testes-projeto`.
- `revisar-projeto` ou `seguranca-projeto` antes de deploy de produção. As duas juntas só quando o usuário pede auditoria profunda; `revisar-projeto` já cobre o básico de segurança.
- `otimizar-performance-projeto` nunca por prevenção.

Projeto existente: só as etapas pedidas ou faltantes. Etapa pulada por já estar pronta é dita no roteiro ("Git já existe").

## Fluxo

1. **Diagnosticar.** Leia o arquivo de regras do projeto (`CLAUDE.md`, `AGENTS.md` ou `GEMINI.md`), o `README.md`, os manifestos e a árvore de pastas no primeiro nível. Não abra código-fonte nesta etapa. Anote o que existe e o que falta: Git, testes, CI, documentação, banco.
2. **Decidir.** É tarefa concreta? Delegue a `executar-projeto` e pare. Caso contrário, monte a cadeia mínima na ordem do pipeline.
3. **Apresentar**, em uma tela:
   - diagnóstico em 2 a 4 linhas;
   - roteiro numerado, uma linha por skill com o motivo;
   - lacunas críticas que o usuário não pediu (sem testes, segredo exposto, sem documentação), marcadas como **opcional**, fora da cadeia;
   - pedido de confirmação.
4. **Executar a cadeia aprovada inteira**, uma skill por vez: leia `../<nome>/SKILL.md`, aplique, confirme o resultado em uma linha e siga para a próxima sem esperar nova cobrança. Pare antes do fim só se o usuário pedir, se uma falha invalidar as etapas seguintes ou se uma etapa revelar algo que muda o roteiro; nesse caso proponha o ajuste e retome.
5. **Fechar.** O que rodou, o que ficou pendente e qual é o próximo passo natural.

## Não faça

- Propor as 16 etapas por padrão.
- Empurrar auditoria, otimização ou documentação que ninguém pediu para dentro da cadeia.
- Montar roteiro para uma tarefa pontual em vez de delegar a `executar-projeto`.
- Executar antes da confirmação, ou parar depois da primeira skill da cadeia aprovada.
