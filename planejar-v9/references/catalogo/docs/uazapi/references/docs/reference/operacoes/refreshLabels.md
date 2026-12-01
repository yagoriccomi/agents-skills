<!-- source: https://docs.uazapi.com/reference/refreshLabels.md -->

# Iniciar recarga de etiquetas do WhatsApp

POST /labels/refresh

Inicia uma nova leitura das etiquetas no WhatsApp sem bloquear a requisição.
A resposta confirma apenas que a recarga foi iniciada ou que já existe uma recarga em andamento.
Para obter a lista atualizada, consulte `GET /labels` depois.

A recarga também atualiza as associações entre etiquetas e chats. Quando
houver mudança, o webhook `chat_labels` pode informar os dados atualizados.

A resposta traz um `request_id`, repetido nos webhooks `history` (`labels` e `chat_labels`) dessa recarga. Se já houver uma recarga em andamento, o `request_id` é o dela.

Uso recomendado:
- tente primeiro com `force=false`
- se isso não trouxer as etiquetas corretamente, tente `force=true`
- use `force=true` apenas como tentativa de correção, porque ele faz uma recarga mais pesada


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
  "required": false,
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "properties": {
          "force": {
            "type": "boolean",
            "default": false,
            "description": "Tente primeiro com `false`.\nUse `true` apenas quando a recarga padrão não funcionar bem,\npois esse modo faz uma nova leitura mais completa das etiquetas.\n",
            "example": false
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
  "202": {
    "description": "Recarga de etiquetas aceita para processamento em background",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "success",
            "request_id",
            "status",
            "message",
            "force",
            "fullSync"
          ],
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "request_id": {
              "type": "string",
              "description": "Identifica esta recarga nos webhooks `labels` e `chat_labels`. Usa o header `X-Request-ID` quando enviado.",
              "example": "3f1c9b52-8d4e-4a7b-9c61-2f0e5d7a1b84"
            },
            "status": {
              "type": "string",
              "enum": [
                "started",
                "in_progress"
              ],
              "example": "started"
            },
            "message": {
              "type": "string",
              "example": "Label refresh started. Use GET /labels to fetch the refreshed list."
            },
            "force": {
              "type": "boolean",
              "example": false
            },
            "fullSync": {
              "type": "boolean",
              "example": false
            }
          }
        }
      }
    }
  },
  "409": {
    "description": "A recarga não pôde ser executada porque a sincronização do histórico ainda está em andamento",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "history sync still in progress, try again in a moment"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "failed to reload labels from WhatsApp"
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
