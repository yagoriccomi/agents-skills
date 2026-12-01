<!-- source: https://docs.uazapi.com/reference/leaveGroup.md -->

# Sair de um grupo

POST /group/leave

Remove o usuário atual de um grupo específico do WhatsApp.

Requisitos:
- O usuário deve estar conectado a uma instância válida
- O usuário deve ser um membro do grupo

Comportamentos:
- Se o usuário for o último administrador, o grupo será dissolvido
- Se o usuário for um membro comum, será removido do grupo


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
          "groupjid": {
            "type": "string",
            "description": "Identificador único do grupo (JID)\n- Formato: número@g.us\n- Exemplo válido: 120363324255083289@g.us\n",
            "example": "120363324255083289@g.us",
            "pattern": "^\\d+@g\\.us$"
          }
        },
        "required": [
          "groupjid"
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
    "description": "Saída do grupo realizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "example": "Group leave successful"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro de payload inválido",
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
  "500": {
    "description": "Erro interno do servidor ou falha na conexão",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "error leaving group"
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
