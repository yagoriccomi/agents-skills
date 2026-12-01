<!-- source: https://docs.uazapi.com/reference/tags/Newsletters%20e%20Canais.md -->

# Newsletters e Canais

Operações para leitura e acompanhamento de canais do WhatsApp (newsletters).

Casos de uso principais:
- listar posts já publicados em um canal
- editar posts recentes de um canal
- deletar posts recentes de um canal
- consultar views e reações dos posts
- integrar canais sem necessidade de persistir as mensagens localmente

Observações:
- `/newsletter/messages` retorna o conteúdo dos posts
- `/newsletter/messages/edit` edita o conteúdo de posts recentes
- `/newsletter/messages/delete` apaga posts recentes
- views (`viewsCount`) e reactions (`reactionCounts`) vêm em cada post de `/newsletter/messages`, não por evento de webhook
- `/newsletter/updates` está obsoleta: o WhatsApp não responde e a API devolve 504
- newsletters usam rotas próprias e não devem usar `/message/edit` ou `/message/delete`

