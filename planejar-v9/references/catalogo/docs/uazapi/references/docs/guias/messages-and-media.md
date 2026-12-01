<!-- source: https://docs.uazapi.com/docs/collections/messages-and-media.md -->


# Mensagens e mídias

Antes de enviar, confirme [Server URL](/docs/server-url), [token](/docs/authentication) e [estado da instância](/docs/instances).

## Escolha a operação

| Objetivo | Referência |
|---|---|
| Texto | [Enviar texto](/endpoint/post/send~text) |
| Arquivo, imagem, vídeo ou áudio | [Enviar mídia](/endpoint/post/send~media) |
| Baixar mídia recebida | [Download de mídias](/docs/media-downloads) |
| Transcrever mensagem de áudio | [Transcrever áudio](/docs/media-downloads#transcrever-audio) |
| Enfileirar um envio direto | [Filas de mensagem](/docs/message-queues) |
| Enviar para vários destinatários | [Mensagem em massa](/docs/bulk-messaging) |
| Botões, listas, enquete ou carrossel | [Enviar menu interativo](/endpoint/post/send~menu) |
| Convite de evento | [Enviar evento](/endpoint/post/send~event) |
| Cobrança de um pedido | [Solicitar pagamento](/endpoint/post/send~request-payment) |
| Atualizar pagamento ou pedido | [Atualizar pedido](/endpoint/post/message~payment~status) |
| Responder enquete, lista ou botão | [Responder interação](/endpoint/post/send~text#responder-enquete-lista-ou-botao) |
| Consultar mensagens locais | [Buscar mensagens](/endpoint/post/message~find) |
| Recuperar mensagens anteriores | [Histórico de mensagens](/docs/message-history-retention) |
| Marcar como lida | [Marcar mensagem como lida](/endpoint/post/message~markread) |
| Apagar mensagem | [Apagar mensagem](/endpoint/post/message~delete) |

Em mídia, confira os tipos aceitos e o campo `file` no schema. Não presuma que qualquer URL seja acessível ao servidor: ele precisa conseguir obter o conteúdo e processar o formato. Limites externos e permissões do destinatário também podem impedir o envio.

Para atendimento interativo, envie o menu primeiro e preserve o ID retornado.
Ao responder uma opção programaticamente, use esse ID em `replyid` e a seleção
documentada em `POST /send/text`.

## Identificador e resultado

Preserve os IDs retornados como strings. O formato do destino distingue contato, grupo e newsletter; veja [identificadores](/docs/concepts). Uma resposta de enfileiramento não significa entrega ao destinatário. Consulte [Entrega e status](/docs/message-delivery) para interpretar cada confirmação.

## Evite duplicações

Um timeout deixa o resultado incerto: o envio pode ter sido processado. Não faça retry automático de envio. Campos de rastreamento ajudam na correlação, mas `track_id` aceita duplicados e não é uma chave de idempotência. Veja [erros e recuperação](/docs/errors-and-retries).

Para automações, processe [webhooks](/docs/integrations-webhooks) sem responder aos próprios envios indefinidamente.
