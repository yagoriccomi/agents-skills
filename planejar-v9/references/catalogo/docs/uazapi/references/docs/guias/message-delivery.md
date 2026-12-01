<!-- source: https://docs.uazapi.com/docs/collections/message-delivery.md -->


# Entrega e status de mensagens

Uma resposta bem-sucedida da API não significa, por si só, que a mensagem chegou ou foi lida. Cada confirmação representa uma etapa diferente.

## O que cada confirmação significa

| Confirmação | Significado |
|---|---|
| Resposta HTTP `2xx` | A API aceitou e processou a requisição conforme o contrato da operação |
| `Queued` | A mensagem entrou na [fila assíncrona](/docs/message-queues) |
| `Sent` | A sessão enviou a mensagem; ainda não confirma entrega ao aparelho do destinatário |
| `Delivered` | Houve confirmação de entrega |
| `Read` | Houve confirmação de leitura, quando esse recibo está disponível |
| `Played` | Houve confirmação de reprodução para um tipo de mídia compatível |
| `Failed` | O envio terminou com falha |
| `Expired` | O envio pendente não pôde ser concluído dentro da janela disponível |
| `Canceled` | O envio pendente foi cancelado |
| `Deleted` | A mensagem foi marcada como apagada |

A ausência de `Read` não comprova que a pessoa não leu: recibos de leitura podem estar indisponíveis conforme privacidade, tipo de conversa ou estado da sessão.

## Identificadores que devem ser preservados

- `id`: identificador consolidado usado nas consultas da API;
- `messageid`: identificador original da mensagem;
- `track_source` e `track_id`: correlação com o seu sistema.

Trate todos como strings. `track_id` aceita valores repetidos e não funciona como chave de idempotência.

## Como acompanhar

1. Preserve os identificadores retornados no envio.
2. Assine o evento [`messages_update`](/webhook/messages_update) para receber mudanças de estado.
3. Reconcilie uma mensagem pelo `id` ou pelos campos de rastreamento em [POST /message/find](/endpoint/post/message~find).
4. Se houver timeout, consulte o estado existente antes de repetir o envio.

Eventos podem chegar repetidos ou fora de ordem. Atualize o estado de forma idempotente e não faça uma mensagem regredir de `Read` para `Sent`, por exemplo.

## Mensagens em grupo

Em grupos, cada participante confirma separadamente. Em vez de um evento por participante, a API junta as confirmações de cada mensagem durante 60 segundos e envia um único `messages_update` com `type: "GroupReceipts"`. A lista `event.Receipts` traz quem recebeu, leu ou reproduziu e quando. Confirmações que chegam depois saem num próximo evento da mesma mensagem.

O status de uma mensagem de grupo segue o participante mais adiantado e muda junto com o `GroupReceipts`: `Delivered` quando pelo menos um recebeu, `Read` quando pelo menos um leu e `Played` quando pelo menos um ouviu. Ele não diz que o grupo todo leu. Para ver as confirmações de cada participante, use [POST /message/status](/endpoint/post/message~status): as mensagens que a API acompanha em memória respondem na hora; a primeira consulta das demais pergunta ao celular da conta, que precisa estar ligado e com internet (sem resposta em 40 segundos, a rota retorna `504`).

A API não grava as confirmações em banco: o `GroupReceipts` é a fonte ao vivo. Num reinício do servidor dentro dos 60 segundos de agrupamento, o webhook daquele lote pode não sair; o celular continua com elas. Se precisar do histórico das confirmações, guarde os eventos do seu lado.

## Entrega não é resultado de negócio

`Delivered` confirma transporte, não que o destinatário entendeu, respondeu ou concluiu uma ação. Para fluxos comerciais, acompanhe também respostas recebidas e o estado da sua própria aplicação.

Consulte [Erros e confiabilidade](/docs/errors-and-retries) para definir retries e [Webhooks e SSE](/docs/integrations-webhooks) para processar eventos.
