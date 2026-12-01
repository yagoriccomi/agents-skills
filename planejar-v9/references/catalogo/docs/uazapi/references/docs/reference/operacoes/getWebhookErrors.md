<!-- source: https://docs.uazapi.com/reference/getWebhookErrors.md -->

# Ver as falhas do webhook local

GET /webhook/errors

Retorna as falhas de entrega das últimas 24 horas dos webhooks locais da instância autenticada, da mais nova para a mais velha: até 100 mensagens e até 20 falhas dos outros eventos.

Cada item inclui data/hora (`created`), id e URL do webhook, tipo do webhook (`local`), evento, id da mensagem (`messageid`), número de tentativas, status HTTP final quando existir, a mensagem de erro e a etapa onde parou (`stage`).

Observações:
- As falhas de mensagens ficam guardadas por 24 horas e continuam na lista depois de um reinício do servidor.
- As falhas dos outros eventos (`connection`, `messages_update`, `history`...) ficam só em memória: saem num reinício do servidor, e entram as 20 mais recentes.
- A resposta não traz o conteúdo do evento: use o `messageid` para consultar a mensagem em `/message/find`. Nos outros eventos, `payload` traz só um resumo (tipo, ids e tamanho).
- O endpoint usa o mesmo `token` da instância.
- Retorna apenas falhas dos webhooks locais da própria instância. As de webhook apagado saem da lista.
- Falhas do webhook global ficam disponíveis separadamente em `/globalwebhook/errors` com `admintoken`.
- Eventos recusados antes do envio HTTP (URL inválida ou fila cheia) também entram, com `attempts: 0` e o `stage` onde pararam.

Exemplo de consulta:
```bash
curl -X GET "$BASE_URL/webhook/errors" \
  -H "token: SUA_INSTANCIA_TOKEN"
```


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

## Respostas

```json
{
  "200": {
    "description": "Falhas das últimas 24 horas",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "created": {
                "type": "string",
                "format": "date-time",
                "description": "Data/hora da falha (UTC).",
                "example": "2026-03-23T15:04:05Z"
              },
              "webhook_id": {
                "type": "string",
                "example": "r7c1f2a9b3d4e5f"
              },
              "url": {
                "type": "string",
                "description": "URL atual do webhook.",
                "example": "https://example.com/webhook/messages"
              },
              "type": {
                "type": "string",
                "example": "local",
                "description": "Sempre `local`."
              },
              "event": {
                "type": "string",
                "description": "Evento que falhou: `messages` ou outro evento do webhook (`connection`, `messages_update`, `history`...).",
                "example": "messages"
              },
              "messageid": {
                "type": "string",
                "description": "Id da mensagem que não chegou. Vazio nos eventos sem mensagem; nos eventos com vários ids, o primeiro.",
                "example": "3EB0A1B2C3D4E5F6A7B8"
              },
              "status_code": {
                "type": "integer",
                "description": "Status HTTP da última tentativa. Não vem quando o receptor não respondeu ou o evento foi recusado antes do envio.",
                "example": 502
              },
              "attempts": {
                "type": "integer",
                "description": "Tentativas HTTP feitas; `0` quando o evento foi recusado antes do envio.",
                "example": 1
              },
              "error": {
                "type": "string",
                "description": "Motivo da falha, com até 200 caracteres.",
                "example": "webhook returned non-success status: 502 Bad Gateway"
              },
              "stage": {
                "type": "string",
                "description": "Onde a entrega parou: `http` (o destino respondeu com erro ou não respondeu), `config` (URL inválida) ou fila cheia (`global_queue_full`, `instance_queue_full`). Outros valores indicam uma recusa interna do servidor.",
                "example": "http"
              },
              "message_type": {
                "type": "string",
                "deprecated": true,
                "description": "Não vem mais desde a 3.0.0."
              },
              "payload": {
                "type": "object",
                "description": "Só nas falhas dos outros eventos: um resumo com `EventType`, `payloadSize` (tamanho original em bytes), `payload_truncated` e, quando há, `event.MessageIDs` (até 8 ids). Nas falhas de mensagem não vem.",
                "properties": {
                  "EventType": {
                    "type": "string",
                    "example": "connection"
                  },
                  "payloadSize": {
                    "type": "integer",
                    "example": 412
                  },
                  "payload_truncated": {
                    "type": "boolean",
                    "example": true
                  },
                  "event": {
                    "type": "object",
                    "properties": {
                      "MessageIDs": {
                        "type": "array",
                        "items": {
                          "type": "string"
                        }
                      }
                    }
                  }
                }
              },
              "delivery_id": {
                "type": "string",
                "description": "Só nas falhas dos outros eventos: identificador da entrega, o mesmo dos logs do servidor."
              }
            }
          }
        },
        "example": [
          {
            "created": "2026-03-23T15:04:05Z",
            "webhook_id": "r7c1f2a9b3d4e5f",
            "url": "https://example.com/webhook/messages",
            "type": "local",
            "event": "messages",
            "messageid": "3EB0A1B2C3D4E5F6A7B8",
            "status_code": 502,
            "attempts": 3,
            "error": "webhook returned non-success status: 502 Bad Gateway",
            "stage": "http"
          }
        ]
      }
    }
  },
  "401": {
    "description": "Token inválido ou não fornecido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "missing token"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Falha ao ler as falhas guardadas",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to read webhook failures"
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
