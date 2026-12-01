<!-- source: https://docs.uazapi.com/reference/tags/Mensagem%20Async.md -->

# Mensagem Async

Controles operacionais da fila interna de envio assíncrono usada quando um endpoint de envio recebe `async=true`.

Esta seção serve para:
- consultar o estado atual da fila async
- configurar o delay entre mensagens enviadas com `async=true`
- limpar backlog pendente e cancelar mensagens ainda não concluídas

Escopo:
- cobre apenas a fila interna de mensagens diretas async
- não cobre campanhas do sender (`/sender/*`)
- não altera mensagens já enviadas com sucesso

