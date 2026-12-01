<!-- source: https://docs.uazapi.com/reference/clearAllCampaigns.md -->

# Limpar toda fila de mensagens

DELETE /sender/clearall

Remove todas as mensagens da fila de envio em massa, incluindo mensagens pendentes e já enviadas.
Esta é uma operação irreversível.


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
    "description": "Fila de mensagens limpa com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "status": {
              "type": "string",
              "description": "Status da operação",
              "example": "processed"
            },
            "messages_deleted": {
              "type": "integer",
              "description": "Quantidade de mensagens deletadas",
              "example": 150
            },
            "folders_deleted": {
              "type": "integer",
              "description": "Quantidade de pastas deletadas",
              "example": 3
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Não autorizado - token inválido ou ausente",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem de erro",
              "example": "Token inválido ou ausente"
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
              "description": "Detalhes do erro interno"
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
