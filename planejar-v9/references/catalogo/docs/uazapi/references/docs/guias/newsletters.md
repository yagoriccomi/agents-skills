<!-- source: https://docs.uazapi.com/docs/collections/newsletters.md -->


# Canais e newsletters

Canais usam identificadores terminados em `@newsletter`. Preserve o JID completo: ele não equivale ao número de um contato nem ao JID de um grupo.

## Enviar e consultar

A operação [Enviar texto](/endpoint/post/send~text) documenta o destino newsletter no campo `number`. Confira permissões da sessão e os campos aceitos antes de enviar.

Para conteúdo de canais, use as operações específicas de newsletter disponíveis na [referência](/api), como [Buscar mensagens do canal](/endpoint/post/newsletter~messages). Não presuma que `/message/find` seja um histórico completo dos canais.

Fluxo recomendado:

1. Liste os canais seguidos ou resolva uma chave de convite.
2. Consulte os detalhes e confirme o `jid` completo.
3. Siga o canal quando necessário.
4. Consulte posts e atualizações usando as rotas próprias de newsletter.
5. Use as operações administrativas apenas em canais que a conta pode gerenciar.

## Edição e remoção

As operações de newsletter possuem seus próprios identificadores e regras para mídia. Reutilize o ID devolvido pela operação correspondente; não adapte automaticamente um payload de edição de mensagem de contato para canal.

A disponibilidade do conteúdo e as permissões dependem do canal e do WhatsApp. Confira o erro retornado e evite retries automáticos de alterações. Para os formatos de destino, veja [conceitos e identificadores](/docs/concepts).

## Por que usar as rotas de newsletter

Elas preservam IDs, permissões e métricas específicas de canais. Isso permite
criar painéis editoriais, acompanhar publicações e administrar canais sem tratar
um post como se fosse uma mensagem comum de chat.
