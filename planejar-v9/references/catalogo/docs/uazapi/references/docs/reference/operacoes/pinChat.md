<!-- source: https://docs.uazapi.com/reference/pinChat.md -->

# Fixar/desafixar chat

POST /chat/pin

Fixa ou desafixa um chat no topo da lista de conversas. Chats fixados permanecem 
no topo mesmo quando novas mensagens são recebidas em outros chats.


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
        "properties": {
          "number": {
            "type": "string",
            "description": "Número do chat no formato internacional completo (ex: \"5511999999999\") \nou ID do grupo (ex: \"123456789-123456@g.us\")\n",
            "example": "5511999999999"
          },
          "pin": {
            "type": "boolean",
            "description": "Define se o chat deve ser fixado (true) ou desafixado (false)\n",
            "example": true
          }
        },
        "required": [
          "number",
          "pin"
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
    "description": "Chat fixado/desafixado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Chat pinned"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro na requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro",
              "example": "Could not parse phone"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Não autorizado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem de erro de autenticação",
              "example": "Invalid token"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "O WhatsApp recusou a mudança.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Motivo do erro."
            }
          }
        },
        "example": {
          "error": "Error pinning chat: ..."
        }
      }
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
