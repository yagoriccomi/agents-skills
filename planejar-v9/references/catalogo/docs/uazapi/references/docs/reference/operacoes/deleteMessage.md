<!-- source: https://docs.uazapi.com/reference/deleteMessage.md -->

# Apagar Mensagem Para Todos

POST /message/delete

Apaga uma mensagem para todos os participantes da conversa.

**Status de grupo:** apagar um status publicado em grupo só o tira do aparelho de quem publicou. Os membros continuam vendo até ele expirar.

### Funcionalidades:
- Apaga mensagens em conversas individuais ou grupos
- Funciona com mensagens enviadas pelo usuário ou recebidas
- Atualiza o status no histórico da instância
- Envia webhook de atualização
- Mensagem agendada ou na fila (envio em massa) que ainda não saiu: é cancelada sem ir ao WhatsApp, só ela; o resto da campanha segue

**Notas Técnicas**:
1. O ID da mensagem pode ser fornecido em dois formatos:
   - ID completo (contém ":"): usado diretamente
   - ID curto: associado automaticamente à instância autenticada
2. Gera evento webhook do tipo "messages_update"
3. Atualiza o status da mensagem para "Deleted"
4. Para newsletters/canais, use `POST /newsletter/messages/delete`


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
            "type": "string",
            "description": "ID da mensagem a ser apagada"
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
    "description": "Mensagem apagada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "timestamp": {
              "type": "string",
              "format": "date-time"
            },
            "id": {
              "type": "string"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido ou ID de chat/sender inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "invalid payload"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token não fornecido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Unauthorized"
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
              "example": "message not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ou sessão não iniciada",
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
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
