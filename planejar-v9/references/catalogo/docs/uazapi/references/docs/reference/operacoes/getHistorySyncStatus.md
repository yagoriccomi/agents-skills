<!-- source: https://docs.uazapi.com/reference/getHistorySyncStatus.md -->

# Consultar o processamento do histórico inicial

GET /instance/history-sync/status

Retorna o diagnóstico em memória da sincronização de histórico iniciada no
pareamento mais recente desta instância. Não inicia uma nova sincronização.

O `request_id` é o mesmo devolvido por `POST /instance/connect` para essa
tentativa e pelos lotes `history` do pareamento. O diagnóstico só existe após
o pareamento: antes disso, pode retornar `diagnosis: [no_trace]`. Esse endpoint
não acompanha os pedidos manuais de `POST /message/history-sync`; use o
`request_id` desses pedidos nos eventos webhook/SSE.

`deliveryStatus` pode ser `pending`, `delivered`, `partial`, `failed`,
`no_webhook` ou `no_batches`. O progresso informado pelo WhatsApp chegar a
100 não significa, sozinho, que todos os lotes já foram entregues.

O rastreamento é isolado por instância, limitado aos eventos recentes e
reiniciado junto com o processo. URLs de webhook podem aparecer no
diagnóstico; trate a resposta como informação operacional sensível.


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
    "description": "Estado observado da sincronização mais recente, ou diagnóstico sem rastreamento.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "diagnosis"
          ],
          "properties": {
            "request_id": {
              "type": "string",
              "description": "Identificador do pareamento, também devolvido em POST /instance/connect e repetido nos lotes history do histórico inicial. Ausente quando não há rastreamento."
            },
            "progress": {
              "type": "integer",
              "minimum": 0,
              "maximum": 100
            },
            "processingStopped": {
              "type": "boolean"
            },
            "processingComplete": {
              "type": "boolean"
            },
            "pendingEmissions": {
              "type": "integer"
            },
            "totalBatches": {
              "type": "integer"
            },
            "deliveryStatus": {
              "type": "string",
              "enum": [
                "pending",
                "delivered",
                "partial",
                "failed",
                "no_webhook",
                "no_batches"
              ]
            },
            "pairedAt": {
              "type": "string",
              "format": "date-time",
              "nullable": true
            },
            "diagnosis": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "noWebhookConfigured": {
              "type": "boolean"
            },
            "serializationFailures": {
              "type": "integer"
            },
            "received": {
              "type": "object",
              "additionalProperties": true
            },
            "emitted": {
              "type": "object",
              "additionalProperties": {
                "type": "object",
                "properties": {
                  "batches": {
                    "type": "integer"
                  },
                  "items": {
                    "type": "integer"
                  }
                }
              }
            },
            "webhooks": {
              "type": "array",
              "items": {
                "type": "object",
                "additionalProperties": true
              }
            },
            "events": {
              "type": "array",
              "maxItems": 100,
              "items": {
                "type": "object",
                "properties": {
                  "at": {
                    "type": "string",
                    "format": "date-time"
                  },
                  "stage": {
                    "type": "string"
                  },
                  "status": {
                    "type": "string"
                  },
                  "detail": {
                    "type": "string"
                  }
                }
              }
            }
          }
        },
        "examples": {
          "sem_rastreamento": {
            "value": {
              "pairedAt": null,
              "diagnosis": [
                "no_trace"
              ]
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token da instância ausente ou inválido."
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
