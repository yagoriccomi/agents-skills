<!-- source: https://docs.uazapi.com/reference/markMessageRead.md -->

# Marcar mensagens como lidas

POST /message/markread

Marca uma ou mais mensagens como lidas. Este endpoint permite:
1. Marcar múltiplas mensagens como lidas de uma vez
2. Atualizar o status de leitura no WhatsApp
3. Sincronizar o status de leitura entre dispositivos

Exemplo de requisição básica:
```json
{
  "id": [
    "62AD1AD844E518180227BF68DA7ED710",
    "ECB9DE48EB41F77BFA8491BFA8D6EF9B"  
  ]
}
```

Exemplo de resposta:
```json
{
  "success": true,
  "message": "Messages marked as read",
  "markedMessages": [
    {
      "id": "62AD1AD844E518180227BF68DA7ED710",
      "timestamp": 1672531200000
    },
    {
      "id": "ECB9DE48EB41F77BFA8491BFA8D6EF9B",
      "timestamp": 1672531300000
    }
  ]
}
```

Parâmetros disponíveis:
- id: Lista de IDs das mensagens a serem marcadas como lidas

Erros comuns:
- 401: Token inválido ou expirado
- 400: Lista de IDs vazia ou inválida
- 404: Uma ou mais mensagens não encontradas
- 500: Erro ao marcar mensagens como lidas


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
          "id": {
            "type": "array",
            "description": "Lista de IDs das mensagens a serem marcadas como lidas",
            "items": {
              "type": "string"
            },
            "example": [
              "62AD1AD844E518180227BF68DA7ED710",
              "ECB9DE48EB41F77BFA8491BFA8D6EF9B"
            ]
          }
        },
        "required": [
          "id"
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
    "description": "Messages successfully marked as read",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "results": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "message_id": {
                    "type": "string",
                    "description": "ID of the message that was processed"
                  },
                  "status": {
                    "type": "string",
                    "enum": [
                      "success",
                      "error"
                    ],
                    "description": "Status of the mark as read operation"
                  },
                  "error": {
                    "type": "string",
                    "description": "Error message if status is error"
                  }
                }
              },
              "example": [
                {
                  "message_id": "62AD1AD844E518180227BF68DA7ED710",
                  "status": "success"
                },
                {
                  "message_id": "ECB9DE48EB41F77BFA8491BFA8D6EF9B",
                  "status": "error",
                  "error": "Message not found"
                }
              ]
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Invalid request payload or missing required fields",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Missing Id in Payload"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Unauthorized - invalid or missing token"
  },
  "500": {
    "description": "Server error while processing the request"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
