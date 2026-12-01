<!-- source: https://docs.uazapi.com/reference/requestHistorySync.md -->

# Solicitar histórico sob demanda de um chat

POST /message/history-sync

Solicita ao WhatsApp um sync sob demanda de mensagens antigas de um chat,
para trás a partir de uma mensagem de referência (âncora).

Para recuperar uma mensagem salva que não abriu (`messageType: "error"` no
`/message/find`), use `POST /message/reload`.

Regras:
- envie `number`
- `count` é opcional e limitado a 100
- `messageid` é opcional; quando informado, a API usa essa mensagem como referência para buscar mensagens mais antigas do chat

Observação:
- **Importante:** a recuperação pode só acontecer depois de abrir o WhatsApp no celular ou deixá-lo ativo em segundo plano
- `messageid` define a mensagem de referência para carregar histórico anterior; esse campo não serve para buscar essa mensagem específica
- se você quiser recuperar apenas uma mensagem específica `X` via histórico, informe como `messageid` a mensagem logo depois de `X` e use `count=1`
- se `messageid` não for informado, a API usa a mensagem mais antiga conhecida localmente desse chat como referência para buscar histórico anterior
- as mensagens retornam depois via webhook/SSE em eventos do tipo `history` e também ficam disponíveis em `/message/find`

## Resultado

A resposta traz o `request_id` do pedido. As mensagens chegam no webhook/SSE `history` com `event: "messages"` e o `request_id` em cada mensagem. Ele também vem no topo dos lotes `messages` e `chats` quando todo o lote pertence ao mesmo pedido; lotes mistos podem omiti-lo no topo. O pedido termina com um único lote `event: "status"` com o mesmo `request_id`:

- `status`: `completed` quando o WhatsApp confirma a conclusão do pedido, `timeout` quando não houve resposta conclusiva em 2 minutos, `blocked` quando o celular indica mais mensagens, mas não entregou uma página que avance
- `success` e `error`: só quando não há próxima página possível; `success: false` e o motivo em `error` (`pagination_no_progress`, `anchor_unavailable`, `history_access_unavailable` ou `cursor_lookup_failed`). Sempre vêm com `blocked`
- `has_more`: o que o celular declarou. `true` há mais mensagens no celular, `false` chegou ao início da conversa, `null` não foi confirmado. Alguns aparelhos declaram `true` em toda resposta sob demanda, inclusive na vazia: com eles, a paginação termina em `blocked` com `pagination_no_progress`, nunca em `has_more: false`
- `history_access`: `unavailable` quando há mais mensagens, mas o WhatsApp não dá acesso a elas
- `next_request`: corpo pronto para pedir as mensagens anteriores; reenvie como veio. `null` quando não há uma próxima requisição utilizável

Para paginar, reenvie `next_request` do resultado final até ele vir `null`, aguardando o resultado de cada pedido. `completed` encerra o pedido, não toda a conversa. `next_request: null` sem `has_more: false` não comprova o início da conversa. Silêncio ou um lote com menos mensagens que `count` não indicam o fim do histórico: só `has_more: false` indica.

Com `blocked` e `error: "pagination_no_progress"`, encerre a paginação desse chat sem repetir o pedido automaticamente: é o fim do que o celular entrega a partir daquela âncora, e repetir dá o mesmo resultado.

Cada chat tem um pedido ativo por vez. Repetir o pedido com a mesma mensagem de referência antes do `status` devolve o mesmo `request_id` (`details.reused: true`), sem novo envio ao celular. Um pedido com outra referência encerra o anterior, que recebe o próprio `status` final (em geral `timeout`), e segue normalmente. `409` só ocorre quando o `requestId` informado já está em uso.

O resultado final chega por webhook/SSE em até 2 minutos após enviar o pedido ao WhatsApp (`details.result_timeout_ms`). Mensagens atrasadas podem continuar chegando com o mesmo `request_id` por cerca de 5 minutos após o pedido, sem um segundo status final.

## Modo síncrono (`sync: true`)

`sync: true` segura a resposta até o resultado, por até `timeoutMs` (padrão e máximo 25000). As mensagens vêm em `messages`, e o topo da resposta traz os mesmos campos do `status` final (`status`, `has_more`, `history_access`, `received_messages`, `next_request`), além de `received`, `timed_out` e `partial`:

- resultado final dentro do prazo: `200` com esse resultado;
- chegaram mensagens, mas não o resultado: `200` com `status: "pending"`, cerca de 2 segundos depois da última mensagem;
- nada chegou no prazo: `202` com `status: "pending"`, `timed_out: true` e `messages` vazio.

Com `status: "pending"`, o resultado final chega depois pelo webhook/SSE `history`, com o mesmo `request_id`. O webhook e o SSE são enviados também no modo síncrono, e as mensagens são salvas do mesmo jeito.

## Mensagem de referência apagada

Se a âncora foi apagada, a API tenta usar a próxima mensagem válida desse chat. `details.requested_anchor_messageid` informa a referência solicitada, `details.anchor_messageid` a usada e `details.anchor_replaced` indica a substituição. Sem alternativa, retorna HTTP `400` com `status: "anchor_unavailable"`; tente sem `messageid` para usar a mensagem mais antiga salva.


## Autenticação

```json
[
  {
    "token": []
  }
]
```

```json
{
  "token": {
    "name": "token",
    "type": "apiKey",
    "in": "header"
  }
}
```

## Corpo da requisição

```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "required": [
          "number"
        ],
        "properties": {
          "messageid": {
            "type": "string",
            "description": "ID da mensagem de referência usada para buscar mensagens mais antigas do chat.",
            "example": "3EB01234567890ABCDEF"
          },
          "number": {
            "type": "string",
            "description": "JID completo do chat.",
            "example": "5511999999999@s.whatsapp.net"
          },
          "count": {
            "type": "integer",
            "minimum": 1,
            "maximum": 100,
            "description": "Quantidade desejada de mensagens no sync.",
            "example": 20,
            "default": 50
          },
          "timestamp": {
            "type": "integer",
            "description": "Timestamp da mensagem de referência, em milissegundos ou segundos. Opcional; vem no `next_request` para a referência funcionar mesmo antes de a mensagem estar salva.",
            "example": 1706350400000
          },
          "fromMe": {
            "type": "boolean",
            "description": "Indica se a mensagem de referência foi enviada pela conta conectada. Opcional; vem no `next_request`.",
            "example": false
          },
          "requestId": {
            "type": "string",
            "description": "Identificador opcional escolhido pelo cliente; quando omitido, a API gera um UUID. Retorna como request_id. Use um id novo por pedido: um id já em uso recebe `409`.",
            "example": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
          },
          "fallbackMode": {
            "type": "string",
            "enum": [
              "try_alternates",
              "exact"
            ],
            "default": "try_alternates",
            "description": "Para onde o pedido é enviado. `try_alternates` (padrão): em conversa individual, envia pelo número e pelo LID do chat, porque o celular guarda cada conversa por um dos dois endereços e ignora o pedido enviado pelo outro; a resposta chega uma vez só. `exact`: envia só pelo endereço preferido do chat (o LID, quando conhecido). Em grupos, o pedido vai sempre só para o grupo."
          },
          "sync": {
            "type": "boolean",
            "default": false,
            "description": "Segura a resposta até o resultado do pedido, por até `timeoutMs`. Veja \"Modo síncrono\"."
          },
          "timeoutMs": {
            "type": "integer",
            "default": 25000,
            "maximum": 25000,
            "description": "Só com `sync: true`: espera máxima em milissegundos. Valores maiores viram 25000."
          }
        }
      },
      "examples": {
        "usando_ancora_explicita": {
          "summary": "Buscar histórico anterior a uma mensagem de referência",
          "value": {
            "number": "5511999999999@s.whatsapp.net",
            "messageid": "3EB01234567890ABCDEF",
            "count": 20
          }
        },
        "recuperar_mensagem_especifica": {
          "summary": "Recuperar apenas a mensagem imediatamente anterior à referência",
          "value": {
            "number": "5511999999999@s.whatsapp.net",
            "messageid": "3EB0MENSAGEM_LOGO_APOS_X",
            "count": 1
          }
        },
        "usando_ancora_local": {
          "summary": "Reutilizar âncora local já persistida",
          "value": {
            "number": "5511999999999@s.whatsapp.net",
            "count": 50
          }
        },
        "proxima_pagina": {
          "summary": "Pedir as mensagens anteriores com o next_request recebido",
          "value": {
            "number": "5511999999999@s.whatsapp.net",
            "count": 50,
            "messageid": "3EB0MAIS_ANTIGA_RECEBIDA",
            "timestamp": 1706350400000,
            "fromMe": false
          }
        },
        "modo_sincrono": {
          "summary": "Esperar o resultado na resposta (modo síncrono)",
          "value": {
            "number": "5511999999999@s.whatsapp.net",
            "count": 50,
            "sync": true,
            "timeoutMs": 20000
          }
        }
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Solicitação enviada com sucesso. As mensagens e o resultado chegam depois por webhook/SSE. Com `sync: true`, traz também as mensagens e o resultado do pedido.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "request_id": {
              "type": "string",
              "description": "Identifica o pedido. Aparece nas mensagens correlacionadas e no status final do webhook/SSE history.",
              "example": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
            },
            "message": {
              "type": "string",
              "example": "History sync request sent. Messages will be received as history sync events."
            },
            "details": {
              "type": "object",
              "additionalProperties": true,
              "description": "Metadados adicionais da operação",
              "properties": {
                "result_timeout_ms": {
                  "type": "integer",
                  "example": 120000,
                  "description": "Prazo para o resultado final por webhook/SSE."
                },
                "requested_anchor_messageid": {
                  "type": "string",
                  "description": "Referência originalmente solicitada."
                },
                "anchor_messageid": {
                  "type": "string",
                  "description": "Referência efetivamente usada."
                },
                "anchor_replaced": {
                  "type": "boolean",
                  "description": "A referência apagada foi substituída por uma mensagem válida posterior."
                },
                "reused": {
                  "type": "boolean",
                  "description": "O pedido repete a referência de um pedido em andamento: a API devolve o `request_id` dele e não envia outro pedido ao celular."
                },
                "fallback_mode": {
                  "type": "string",
                  "enum": [
                    "try_alternates",
                    "exact"
                  ],
                  "description": "Modo de envio usado (`fallbackMode`)."
                },
                "attempted_chats": {
                  "type": "array",
                  "items": {
                    "type": "string"
                  },
                  "description": "Endereços do chat para os quais o pedido foi enviado."
                }
              }
            },
            "sync": {
              "type": "boolean",
              "description": "`true` quando a resposta esperou o resultado (`sync: true`)."
            },
            "status": {
              "type": "string",
              "enum": [
                "completed",
                "timeout",
                "pending",
                "blocked"
              ],
              "description": "Só no modo síncrono: resultado do pedido; `pending` quando ainda não chegou e virá pelo webhook/SSE; `blocked` quando o celular indica mais mensagens, mas não entregou uma página que avance (o motivo vem em `error`)."
            },
            "request_chat": {
              "type": "string",
              "description": "Só no modo síncrono: chat do pedido."
            },
            "has_more": {
              "type": [
                "boolean",
                "null"
              ],
              "description": "Só no modo síncrono: o que o celular declarou. `true` há mais mensagens, `false` início da conversa, `null` não confirmado. Alguns aparelhos declaram `true` em toda resposta sob demanda, inclusive na vazia: com eles, a paginação termina em `blocked` com `pagination_no_progress`, nunca em `has_more: false`.",
              "nullable": true
            },
            "history_access": {
              "type": "string",
              "enum": [
                "available",
                "unavailable",
                "unknown"
              ],
              "description": "Só no modo síncrono: `unavailable` quando há mais mensagens sem acesso."
            },
            "received_messages": {
              "type": "integer",
              "description": "Só no modo síncrono: quantidade de mensagens em `messages`."
            },
            "next_request": {
              "type": [
                "object",
                "null"
              ],
              "additionalProperties": true,
              "description": "Só no modo síncrono: corpo pronto para pedir as mensagens anteriores, ou `null`.",
              "nullable": true
            },
            "received": {
              "type": "boolean",
              "description": "Só no modo síncrono: chegaram mensagens ou o pedido foi concluído."
            },
            "timed_out": {
              "type": "boolean",
              "description": "Só no modo síncrono: o prazo de `timeoutMs` acabou."
            },
            "partial": {
              "type": "boolean",
              "description": "Só no modo síncrono: ainda pode haver mais mensagens (`has_more` diferente de `false`)."
            },
            "messages": {
              "type": "array",
              "items": {
                "type": "object",
                "additionalProperties": true
              },
              "description": "Só no modo síncrono: mensagens do pedido, no formato do evento `history`."
            },
            "error": {
              "type": "string",
              "enum": [
                "pagination_no_progress",
                "anchor_unavailable",
                "history_access_unavailable",
                "cursor_lookup_failed"
              ],
              "description": "Com `status: \"blocked\"` (e `success: false`): por que não há `next_request`. `pagination_no_progress`: a partir da mesma âncora, o celular não entregou uma página que avance nem no maior `count` (a cada página sem avanço, o `next_request` dobra o `count`, até 100): veio vazia, sem mensagem que sirva de âncora ou repetida. É o fim do que o celular entrega a partir dessa âncora, mas o WhatsApp não confirma que é o início da conversa; repetir o pedido dá o mesmo resultado; `anchor_unavailable`: a mensagem de referência não está mais disponível, peça com outra; `history_access_unavailable`: o restante não está acessível; `cursor_lookup_failed`: falha ao montar o próximo pedido, tente de novo."
            }
          }
        },
        "examples": {
          "async_padrão": {
            "summary": "Solicitação de histórico enviada",
            "value": {
              "success": true,
              "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f",
              "message": "History sync request sent. Messages will be received as history sync events.",
              "details": {
                "result_timeout_ms": 120000,
                "requested_anchor_messageid": "3EB01234567890ABCDEF",
                "anchor_messageid": "3EB01234567890ABCDEF",
                "anchor_replaced": false
              }
            }
          },
          "sync_concluido": {
            "summary": "Modo síncrono com resultado",
            "value": {
              "success": true,
              "sync": true,
              "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f",
              "request_chat": "5511999999999@s.whatsapp.net",
              "status": "completed",
              "has_more": true,
              "history_access": "available",
              "received_messages": 1,
              "next_request": {
                "number": "5511999999999@s.whatsapp.net",
                "count": 50,
                "messageid": "3EB0MAIS_ANTIGA_RECEBIDA",
                "timestamp": 1706350400000,
                "fromMe": false
              },
              "received": true,
              "timed_out": false,
              "partial": true,
              "messages": [
                {
                  "messageid": "3EB0MAIS_ANTIGA_RECEBIDA",
                  "chatid": "5511999999999@s.whatsapp.net",
                  "fromMe": false,
                  "messageTimestamp": 1706350400000,
                  "text": "Mensagem antiga",
                  "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
                }
              ]
            }
          }
        }
      }
    }
  },
  "202": {
    "description": "Só com `sync: true`: nada chegou dentro de `timeoutMs`. O pedido segue e o resultado chega pelo webhook/SSE `history` com o mesmo `request_id`.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "request_id": {
              "type": "string",
              "description": "Identifica o pedido. Aparece nas mensagens correlacionadas e no status final do webhook/SSE history.",
              "example": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
            },
            "message": {
              "type": "string",
              "example": "History sync request sent. Messages will be received as history sync events."
            },
            "details": {
              "type": "object",
              "additionalProperties": true,
              "description": "Metadados adicionais da operação",
              "properties": {
                "result_timeout_ms": {
                  "type": "integer",
                  "example": 120000,
                  "description": "Prazo para o resultado final por webhook/SSE."
                },
                "requested_anchor_messageid": {
                  "type": "string",
                  "description": "Referência originalmente solicitada."
                },
                "anchor_messageid": {
                  "type": "string",
                  "description": "Referência efetivamente usada."
                },
                "anchor_replaced": {
                  "type": "boolean",
                  "description": "A referência apagada foi substituída por uma mensagem válida posterior."
                },
                "reused": {
                  "type": "boolean",
                  "description": "O pedido repete a referência de um pedido em andamento: a API devolve o `request_id` dele e não envia outro pedido ao celular."
                },
                "fallback_mode": {
                  "type": "string",
                  "enum": [
                    "try_alternates",
                    "exact"
                  ],
                  "description": "Modo de envio usado (`fallbackMode`)."
                },
                "attempted_chats": {
                  "type": "array",
                  "items": {
                    "type": "string"
                  },
                  "description": "Endereços do chat para os quais o pedido foi enviado."
                }
              }
            },
            "sync": {
              "type": "boolean",
              "description": "`true` quando a resposta esperou o resultado (`sync: true`)."
            },
            "status": {
              "type": "string",
              "enum": [
                "completed",
                "timeout",
                "pending"
              ],
              "description": "Só no modo síncrono: resultado do pedido; `pending` quando ainda não chegou e virá pelo webhook/SSE."
            },
            "request_chat": {
              "type": "string",
              "description": "Só no modo síncrono: chat do pedido."
            },
            "has_more": {
              "type": [
                "boolean",
                "null"
              ],
              "description": "Só no modo síncrono: o que o celular declarou. `true` há mais mensagens, `false` início da conversa, `null` não confirmado. Alguns aparelhos declaram `true` em toda resposta sob demanda, inclusive na vazia: com eles, a paginação termina em `blocked` com `pagination_no_progress`, nunca em `has_more: false`.",
              "nullable": true
            },
            "history_access": {
              "type": "string",
              "enum": [
                "available",
                "unavailable",
                "unknown"
              ],
              "description": "Só no modo síncrono: `unavailable` quando há mais mensagens sem acesso."
            },
            "received_messages": {
              "type": "integer",
              "description": "Só no modo síncrono: quantidade de mensagens em `messages`."
            },
            "next_request": {
              "type": [
                "object",
                "null"
              ],
              "additionalProperties": true,
              "description": "Só no modo síncrono: corpo pronto para pedir as mensagens anteriores, ou `null`.",
              "nullable": true
            },
            "received": {
              "type": "boolean",
              "description": "Só no modo síncrono: chegaram mensagens ou o pedido foi concluído."
            },
            "timed_out": {
              "type": "boolean",
              "description": "Só no modo síncrono: o prazo de `timeoutMs` acabou."
            },
            "partial": {
              "type": "boolean",
              "description": "Só no modo síncrono: ainda pode haver mais mensagens (`has_more` diferente de `false`)."
            },
            "messages": {
              "type": "array",
              "items": {
                "type": "object",
                "additionalProperties": true
              },
              "description": "Só no modo síncrono: mensagens do pedido, no formato do evento `history`."
            }
          }
        },
        "examples": {
          "pendente": {
            "summary": "Nada chegou no prazo",
            "value": {
              "success": true,
              "sync": true,
              "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f",
              "request_chat": "5511999999999@s.whatsapp.net",
              "status": "pending",
              "has_more": null,
              "history_access": "unknown",
              "received_messages": 0,
              "next_request": null,
              "received": false,
              "timed_out": true,
              "partial": true,
              "messages": [],
              "message": "History sync request sent. The final result arrives by webhook/SSE with this request_id."
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido, modo inválido ou âncora insuficiente. `anchor_unavailable`: a mensagem de referência foi apagada e não há outra utilizável depois dela; envie sem `messageid` para usar a mensagem mais antiga salva.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "number is required"
            },
            "success": {
              "type": "boolean"
            },
            "status": {
              "type": "string",
              "enum": [
                "anchor_unavailable"
              ]
            },
            "request_id": {
              "type": "string"
            },
            "request_chat": {
              "type": "string"
            },
            "requested_anchor_messageid": {
              "type": "string"
            },
            "has_more": {
              "type": [
                "boolean",
                "null"
              ],
              "nullable": true
            },
            "next_request": {
              "type": [
                "object",
                "null"
              ],
              "nullable": true
            }
          }
        },
        "examples": {
          "payload_invalido": {
            "summary": "Payload inválido",
            "value": {
              "error": "number is required"
            }
          },
          "anchor_unavailable": {
            "summary": "Mensagem de referência indisponível",
            "value": {
              "success": false,
              "error": "anchor_unavailable",
              "status": "anchor_unavailable",
              "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f",
              "has_more": null,
              "next_request": null,
              "request_chat": "5511999999999@s.whatsapp.net",
              "requested_anchor_messageid": "3EB0ANCORA_APAGADA"
            }
          }
        }
      }
    }
  },
  "409": {
    "description": "O `requestId` informado já está em uso por outro pedido. Use um id novo; para repetir o mesmo pedido, reenvie sem `requestId`.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "history sync request_id already in use"
            },
            "request_id": {
              "type": "string",
              "description": "Pedido que já usa esse id.",
              "example": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
            }
          }
        }
      }
    }
  },
  "429": {
    "description": "Limite de pedidos de histórico pendentes na instância.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "too many pending history sync requests"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno ao solicitar o history sync",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to request history: connection closed"
            }
          }
        }
      }
    }
  },
  "503": {
    "description": "A instância está parando; o pedido não foi registrado.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "instance is stopping"
            }
          }
        }
      }
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
