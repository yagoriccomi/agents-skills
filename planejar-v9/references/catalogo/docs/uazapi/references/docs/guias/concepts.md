<!-- source: https://docs.uazapi.com/docs/collections/concepts.md -->


# Conceitos e identificadores

## Servidor e instância

Um servidor pode hospedar várias instâncias. Cada instância representa uma sessão do WhatsApp, possui seu próprio `token` e mantém chats, mensagens, contatos e configurações isolados.

Estados principais:

- `disconnected`: não há conexão ativa;
- `connecting`: QR Code ou pareamento em andamento;
- `connected`: sessão autenticada e pronta;
- `hibernated`: sessão pausada, com credenciais preservadas;
- `registering`: registro nativo em andamento;
- `registration_conflict`: registro concluído com conflito de número ativo.

Antes de enviar, verifique o estado retornado por `/instance/status`.

## Identificadores de conversa

O campo `number` de várias operações aceita mais de um formato:

| Formato | Uso |
|---|---|
| `5511999999999` | contato por número internacional |
| `5511999999999@s.whatsapp.net` | JID de contato |
| `...@lid` | identificador alternativo de usuário |
| `...@g.us` | grupo |
| `...@newsletter` | canal/newsletter |

Não remova o sufixo de JIDs de grupo, LID ou newsletter. Quando a resposta fornecer um identificador completo, preserve-o como valor opaco.

## Mensagens e histórico

Depois da conexão, mensagens enviadas e recebidas são persistidas e podem ser consultadas por `/message/find` e `/chat/find`. Durante a conexão inicial, o histórico sincronizado também pode chegar pelo evento `history`.

IDs de mensagem devem ser tratados como strings. Algumas operações aceitam tanto o ID curto quanto o identificador completo retornado pela API; reutilize preferencialmente o valor recebido.

## Paginação

Listas grandes vêm em páginas. A maioria das rotas usa `limit` (itens por página) e `offset` (quantos itens pular) e devolve o objeto `pagination`:

```json
"pagination": { "totalRecords": 230, "limit": 100, "offset": 100, "hasMore": true, "nextOffset": 200 }
```

Para ler a lista inteira, comece com `offset: 0` e repita a chamada com `offset` igual ao `nextOffset` enquanto `hasMore` for `true`.

| Rotas | Como paginar |
|---|---|
| [`POST /chat/find`](/endpoint/post/chat~find), [`POST /contacts/list`](/endpoint/post/contacts~list), [`POST /group/list`](/endpoint/post/group~list), [`POST /sender/listmessages`](/endpoint/post/sender~listmessages), [`POST /message/status`](/endpoint/post/message~status) | `limit` e `offset`, com `pagination` e o total em `totalRecords` |
| [`POST /message/find`](/endpoint/post/message~find) | `limit` e `offset`, com `pagination` sem o total |
| [`POST /newsletter/search`](/endpoint/post/newsletter~search), [`POST /business/catalog/list`](/endpoint/post/business~catalog~list), [`GET /business/catalog/collection/list`](/endpoint/get/business~catalog~collection~list) | `after` com o valor que a página anterior devolveu (`response.after` ou `response.next`), copiado sem alterar; quando ele não vem, acabou |
| [`POST /message/history-sync`](/endpoint/post/message~history-sync) | `count` pede um lote ao celular; `has_more` diz se o celular declarou mensagens mais antigas, e `next_request` traz o pedido seguinte |

Mensagens e conversas novas podem chegar enquanto você pagina e deslocar a lista: um item pode se repetir entre duas páginas. Descarte repetidos pelo ID.

## Tempo real

- **Webhook:** melhor para integração servidor a servidor e processamento durável.
- **SSE:** melhor para atualizar uma interface enquanto ela está aberta.

Uma aplicação estilo WhatsApp Web normalmente usa endpoints de consulta para o estado inicial e SSE para mudanças incrementais. Webhooks continuam recomendados para automações que não podem depender de uma aba aberta.
