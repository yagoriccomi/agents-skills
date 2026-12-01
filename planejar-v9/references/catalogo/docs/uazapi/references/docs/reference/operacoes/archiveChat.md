<!-- source: https://docs.uazapi.com/reference/archiveChat.md -->

# Arquivar/desarquivar chat

POST /chat/archive

Altera o estado de arquivamento de um chat do WhatsApp.
- Quando arquivado, o chat é movido para a seção de arquivados no WhatsApp
- A ação é sincronizada entre todos os dispositivos conectados
- Não afeta as mensagens ou o conteúdo do chat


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
          "number",
          "archive"
        ],
        "properties": {
          "number": {
            "type": "string",
            "description": "Número do telefone (formato E.164) ou ID do grupo",
            "example": "5511999999999"
          },
          "archive": {
            "type": "boolean",
            "description": "true para arquivar, false para desarquivar",
            "example": true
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
    "description": "Chat arquivado/desarquivado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "example": "Chat updated successfully"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados da requisição inválidos",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Invalid phone number format"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token de autenticação ausente ou inválido"
  },
  "500": {
    "description": "Erro ao executar a operação",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Error archiving chat"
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
