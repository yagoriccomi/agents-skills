# Roteiro de skills `-projeto`

Use quando o pedido é sobre o projeto inteiro, não sobre uma tarefa: projeto novo, auditoria, "o que falta", "em que ordem faço". Monte a **cadeia mínima** que resolve o pedido, confirme com o usuário e conduza a cadeia até o fim.

## Regras

1. **Cadeia mínima.** Cada skill carregada custa tempo e contexto. Uma etapa entra só quando o pedido ou uma lacuna concreta do diagnóstico a justifica. "Fluxo completo" significa todas as etapas **aplicáveis**, não as 16.
2. **Ordem do pipeline.** Qualquer subconjunto respeita a ordem relativa e as precedências abaixo.
3. **Tarefa concreta não ganha roteiro.** Um card do Jira ou uma demanda descrita segue pelas seções 1.1 ou 1.2 do `SKILL.md`.
4. **Cada skill faz só o seu trabalho.** Quando uma etapa precisa do que outra cobre, encaminhe para ela em vez de improvisar.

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

- Em projeto novo, `criar-projeto` e `git-flow-projeto` vêm antes de qualquer trabalho de banco, código ou interface. `jira-projeto` entra depois do Git, e só se o projeto usa Jira.
- `testes-projeto`, `revisar-projeto` e `otimizar-performance-projeto` exigem código existente.
- `acessibilidade-projeto` depois de `design-de-interface-projeto`.
- `configurar-ci-cd-projeto` depois de `testes-projeto`.
- `revisar-projeto` ou `seguranca-projeto` antes de deploy de produção. As duas juntas só quando o usuário pede auditoria profunda.
- `otimizar-performance-projeto` nunca por prevenção.

Projeto existente: só as etapas pedidas ou faltantes. Etapa pulada por já estar pronta é dita no roteiro ("Git já existe").

## Fluxo

1. **Diagnosticar** sem abrir código-fonte: arquivo de regras, `README.md`, manifestos e a árvore no primeiro nível. Anote o que existe e o que falta: Git, testes, CI, documentação, banco.
2. **Apresentar**, em uma tela: diagnóstico em 2 a 4 linhas; roteiro numerado, uma linha por skill com o motivo; lacunas críticas que o usuário não pediu, marcadas como **opcional**, fora da cadeia; pedido de confirmação.
3. **Executar a cadeia aprovada inteira**, uma skill por vez: leia `../<nome>/SKILL.md`, aplique, confirme o resultado em uma linha e siga para a próxima. Pare antes do fim só se o usuário pedir, se uma falha invalidar as etapas seguintes ou se uma etapa revelar algo que muda o roteiro.
4. **Fechar:** o que rodou, o que ficou pendente e o próximo passo natural.
