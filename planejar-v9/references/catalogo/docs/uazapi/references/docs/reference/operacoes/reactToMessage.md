<!-- source: https://docs.uazapi.com/reference/reactToMessage.md -->

# Enviar reação a uma mensagem

POST /message/react

Envia uma reação (emoji) a uma mensagem específica.

Informe apenas `id` e `text`. O chat e o autor da mensagem alvo são obtidos
da mensagem salva na instância. O campo legado `number` é opcional e ignorado.

Este endpoint permite:

1. Adicionar ou remover reações em mensagens

2. Usar qualquer emoji Unicode válido

3. Reagir a mensagens em chats individuais ou grupos

4. Remover reações existentes

5. Verificar o status da reação enviada


Tipos de reações suportados:

- Qualquer emoji Unicode válido (👍, ❤️, 😂, etc)

- String vazia para remover reação


Exemplo de requisição básica:

```json

{
  "text": "👍",
  "id": "3EB0538DA65A59F6D8A251"
}

```


Exemplo de requisição para remover reação:

```json

{
  "text": "",
  "id": "3EB0538DA65A59F6D8A251"
}

```


Exemplo de resposta:

```json

{
  "success": true,
  "message": "Reaction sent",
  "reaction": {
    "id": "3EB0538DA65A59F6D8A251",
    "emoji": "👍",
    "timestamp": 1672531200000,
    "status": "sent"
  }
}

```


Exemplo de resposta ao remover reação:

```json

{
  "success": true,
  "message": "Reaction removed",
  "reaction": {
    "id": "3EB0538DA65A59F6D8A251",
    "emoji": null,
    "timestamp": 1672531200000,
    "status": "removed"
  }
}

```


Parâmetros disponíveis:

- text: Emoji Unicode da reação (ou string vazia para remover reação)

- id: ID da mensagem que receberá a reação


Erros comuns:

- 401: Token inválido ou expirado

- 400: ID ausente ou dados inválidos

- 404: Mensagem não encontrada

- 500: Erro ao enviar reação


Limitações:

- Só é possível reagir a mensagens enviadas por outros usuários

- Não é possível reagir a mensagens antigas (mais de 7 dias)

- O mesmo usuário só pode ter uma reação ativa por mensagem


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
      "examples": {
        "react": {
          "summary": "Adicionar uma reação",
          "value": {
            "id": "3EB0538DA65A59F6D8A251",
            "text": "👍"
          }
        },
        "remove": {
          "summary": "Remover a reação",
          "value": {
            "id": "3EB0538DA65A59F6D8A251",
            "text": ""
          }
        }
      },
      "schema": {
        "type": "object",
        "properties": {
          "number": {
            "type": "string",
            "deprecated": true,
            "description": "Campo legado opcional e ignorado. O chat é obtido da mensagem identificada por id."
          },
          "text": {
            "type": "string",
            "description": "Emoji Unicode da reação (ou string vazia para remover reação)",
            "example": "👍"
          },
          "id": {
            "type": "string",
            "description": "ID da mensagem que receberá a reação",
            "example": "3EB0538DA65A59F6D8A251"
          }
        },
        "required": [
          "text",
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
    "description": "Reação enviada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string",
              "description": "ID único da mensagem de reação",
              "example": "owner:generated_message_id"
            },
            "messageid": {
              "type": "string",
              "description": "ID gerado para a mensagem de reação",
              "example": "generated_message_id"
            },
            "content": {
              "type": "object",
              "description": "Detalhes da reação"
            },
            "messageTimestamp": {
              "type": "number",
              "description": "Timestamp da mensagem em milissegundos",
              "example": 1672531200000
            },
            "messageType": {
              "type": "string",
              "description": "Tipo da mensagem",
              "example": "reaction"
            },
            "status": {
              "type": "string",
              "description": "Status atual da mensagem",
              "example": "Pending"
            },
            "owner": {
              "type": "string",
              "description": "Proprietário da instância",
              "example": "instance_owner"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro nos dados da requisição",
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
    "description": "Não autorizado",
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
              "example": "Error sending message"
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
