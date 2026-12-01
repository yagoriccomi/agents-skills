<!-- source: https://docs.uazapi.com/reference/editMessage.md -->

# Edita uma mensagem enviada

POST /message/edit

Edita o conteúdo de uma mensagem já enviada usando a funcionalidade nativa do WhatsApp.

Use esta operação para corrigir o texto de uma mensagem enviada pela própria
instância. A resposta retorna a mensagem atualizada e a alteração também
aparece nos eventos configurados.

**Importante**:
- Só é possível editar mensagens enviadas pela própria instância
- A mensagem precisa estar disponível no histórico da instância
- O ID pode ser fornecido no formato completo retornado pela API ou apenas como `messageid`
- A mensagem deve estar dentro do prazo permitido pelo WhatsApp para edição
- Para newsletters/canais, use `POST /newsletter/messages/edit`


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
          "id",
          "text"
        ],
        "properties": {
          "id": {
            "type": "string",
            "description": "ID completo retornado pela API ou apenas o messageid",
            "example": "3A12345678901234567890123456789012"
          },
          "text": {
            "type": "string",
            "description": "Novo conteúdo de texto da mensagem",
            "example": "Texto editado da mensagem"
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
    "description": "Mensagem editada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string",
              "description": "ID completo da mensagem retornado pela API",
              "example": "5511999999999:3A12345678901234567890123456789012"
            },
            "messageid": {
              "type": "string",
              "description": "ID da mensagem no WhatsApp",
              "example": "3A12345678901234567890123456789012"
            },
            "content": {
              "type": "string",
              "description": "Conteúdo da mensagem editada",
              "example": "Texto editado da mensagem"
            },
            "messageTimestamp": {
              "type": "integer",
              "description": "Timestamp da mensagem (Unix timestamp em milissegundos)",
              "example": 1704067200000
            },
            "messageType": {
              "type": "string",
              "description": "Tipo da mensagem",
              "example": "text"
            },
            "status": {
              "type": "string",
              "description": "Status da mensagem",
              "example": "Pending"
            },
            "owner": {
              "type": "string",
              "description": "Proprietário da instância",
              "example": "5511999999999"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados inválidos na requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Invalid payload"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Sem sessão ativa",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "No session"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Mensagem não encontrada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Message not found"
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
              "example": "Error fetching message from database"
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
