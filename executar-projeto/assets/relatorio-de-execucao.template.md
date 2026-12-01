# ENTREGA — <ID>

> Salvar onde o projeto guarda seus relatórios (padrão: `docs/planos/ENTREGA-<ID>.md`).
> Tarefa simples ou média: o mesmo conteúdo vai na mensagem final, sem arquivo.

**Tarefa concluída em <X tempo>, com <Y tarefas>.**

| Campo | Valor |
|---|---|
| **Tarefa** | `<PROJ-123>` / `<slug>` |
| **Plano** | <spec e tickets no tracker, com link ou caminho / "execução direta"> |
| **Alcance combinado** | <só o plano / até o PR / até a entrega> |
| **Data** | `<AAAA-MM-DD>` |
| **Branch e PR** | `<branch>` — <url do PR> |
| **Status** | Entregue / Entregue com pendências / Bloqueado |
| **Conclusão** | <NN> % da tarefa original |

## 1. Resumo da entrega

<2 a 4 linhas em linguagem de negócio: o que mudou na prática para quem usa o sistema.>

## 2. Tarefas

| # | Tarefa ou ticket | Quem fez (nível) | Commits | Estado |
|---|---|---|---|---|
| 1 | <título> | <coordenador / leve / medio / alto> | `<hash>` | <concluída / pendente> |

## 3. Validações executadas (Modelo V)

| Camada | O que foi provado | Comando | Resultado real |
|---|---|---|---|
| Unitário | <cenários do passo 3> | `<comando>` | <N passaram, M falharam; saida=0> |
| Integração | <contratos do passo 2> | `<comando ou "validado à mão: como">` | <resultado> |
| Sistema | <critérios de aceite do passo 1> | `<comando>` | <resultado> |
| Linter, tipos e build | Ausência de regressão | `<comandos>` | <resultado> |

> Registre o resultado **real**, com o código de saída. O que falhou ou foi pulado é dito aqui.

## 4. Provado e não provado

- **Provado por execução:** <lista>
- **Não testado neste ambiente:** <o que ficou de fora e por quê; "nada" se for o caso>

## 5. Pendências e limitações

- <o que ficou de fora e por quê; cite a chave do card novo, se foi aberto>
- <achado fora do escopo, visto de passagem>

## 6. Decisões e premissas

| # | Decisão ou premissa | Origem | Como mudar se estiver errada |
|---|---|---|---|
| 1 | <o que foi decidido> | <`answers/<arquivo>` linha N / premissa do coordenador> | <o que precisaria ser alterado> |

> Premissa assumida sem resposta do usuário fica **sempre em destaque**: é aqui que ele descobre o que foi decidido sem ele.

## 7. Como validar

1. <abrir tal tela / rodar tal comando>
2. <fazer tal ação>
3. <o que deve acontecer>

## 8. Próximo passo

Aprovar o merge do PR, ou testar no app antes (`rodar-projeto` sobe o ambiente).

Depois do merge e da produção aprovada: a branch `<branch>` pode ser apagada do PC e do Docker (worktrees, containers e imagens dela). No GitHub ela fica.

## 9. Rastreabilidade

- **Tracker:** <comentário postado / transição feita / texto pronto para copiar>
- **Dúvidas e respostas:** <arquivos de `questions/` e `answers/` desta tarefa>
- **Arquivo de regras do projeto:** <atualizado com X / nada novo>
