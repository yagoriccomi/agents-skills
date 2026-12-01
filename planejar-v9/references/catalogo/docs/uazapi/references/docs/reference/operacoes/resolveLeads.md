<!-- source: https://docs.uazapi.com/reference/resolveLeads.md -->

# Conclui conversas (aguardando você)

POST /lead/resolve

Tira conversas de "aguardando você" sem responder (o contato mandou "obrigado", por exemplo): `lead_awaitingReply` vira `false` e o pedido de humano (`chatbot_summary`) sai, sem religar a IA. A próxima mensagem do contato volta a ligar a espera.

Mande em `lastMessageTimestamp` o horário da última mensagem que a tela mostrava: o que chegou depois continua esperando. Para concluir todas, envie as conversas da lista "aguardando você" (`/chat/find` com `lead_awaitingReply: true`). Conversa que não existe é ignorada.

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
          "chats"
        ],
        "properties": {
          "chats": {
            "type": "array",
            "minItems": 1,
            "maxItems": 500,
            "description": "As conversas a concluir.",
            "items": {
              "type": "object",
              "required": [
                "number"
              ],
              "properties": {
                "number": {
                  "type": "string",
                  "description": "A conversa (chatid, como `5511999999999@s.whatsapp.net`)."
                },
                "lastMessageTimestamp": {
                  "type": "integer",
                  "format": "int64",
                  "description": "Horário (ms) da última mensagem que a tela mostrava. Sem ele, conclui até a última mensagem que a api tem."
                }
              }
            }
          }
        }
      },
      "example": {
        "chats": [
          {
            "number": "5511999999999@s.whatsapp.net",
            "lastMessageTimestamp": 1791400000000
          }
        ]
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Conversas concluídas",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "resolved"
          ],
          "properties": {
            "resolved": {
              "type": "integer",
              "description": "Quantas conversas deixaram de aguardar. A que recebeu mensagem depois de `lastMessageTimestamp` continua aguardando e não conta."
            }
          }
        },
        "example": {
          "resolved": 1
        }
      }
    }
  },
  "400": {
    "description": "`chats` vazio ou com mais de 500"
  },
  "500": {
    "description": "Erro interno do servidor"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
