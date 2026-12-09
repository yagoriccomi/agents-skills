# Decisões — padrao-evidencias-wgm — 2026-12-09

**Contexto:** Transformar o trabalho do padrão WGM (ver `001`) em spec e tickets em `.scratch/padrao-evidencias-wgm/` para rodar o `/implement-spec`.
**Modo:** levantar

| # | Peso | Pergunta | Decisão | Consequência |
|---|---|---|---|---|
| 1 | Bloqueante | O que a spec cobre? | Tudo; o que já foi feito entra como ticket concluído | Histórico completo; a revisão final confere o padrão inteiro. |
| 2 | Bloqueante | A pasta do pacote não está no git; como rodar o `/implement-spec`? | Commitar a pasta do pacote na main antes de criar a branch de integração | Agentes em paralelo, cada um na sua worktree; a pasta passa a ocupar espaço no repositório. |
| 3 | Importante | Onde o teste prova o padrão WGM? | Conferidor rodando numa planilha de exemplo montada no Excel; passa só com N de N | Testa o que vai ao cliente; exige Excel na máquina. |
| 4 | Importante | Base do achado sem coluna de competência | Quadro de coluna única "Período" com o total | A aba fica no padrão, sem quebra por mês. |
| 5 | Importante | Divisão dos tickets | Separar o teste no Excel por layout (com dinâmica e mensal) | 9 tickets: 5 feitos e 4 abertos; os dois testes correm em paralelo. |
| 6 | Importante | Quem remonta as 3 planilhas dos clientes | Um agente, com os caminhos passados pelo usuário | O ticket 09 fica `needs-info` até chegarem os caminhos. |

**Confirmações** (decisões antigas que continuam valendo): todas de `answers/2026_12_09 padrao-evidencias-wgm 001.md`.
**Premissas:** nenhuma
**Ainda em aberto:** nenhuma
