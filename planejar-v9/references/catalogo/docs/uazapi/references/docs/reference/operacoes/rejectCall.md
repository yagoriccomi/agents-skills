<!-- source: https://docs.uazapi.com/reference/rejectCall.md -->

# Rejeitar chamada recebida

POST /call/reject

Rejeita uma chamada recebida do WhatsApp.

O body pode ser enviado vazio `{}`. Os campos `number` e `id` são opcionais e podem ser usados para especificar uma chamada específica.

Exemplo de requisição (recomendado):
```json
{}
```

Exemplo de requisição com campos opcionais:
```json
{
  "number": "5511999999999",
  "id": "ABEiGmo8oqkAcAKrBYQAAAAA_1"
}
```

Exemplo de resposta:
```json
{
  "response": "Call rejected"
}
```

Erros comuns:
- 401: Token inválido ou expirado
- 400: Número inválido
- 500: Erro ao rejeitar chamada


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
        "example": {},
        "properties": {
          "number": {
            "type": "string",
            "description": "(Opcional) Número do contato no formato internacional (ex: 5511999999999)"
          },
          "id": {
            "type": "string",
            "description": "(Opcional) ID único da chamada a ser rejeitada"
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
    "description": "Chamada rejeitada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Call rejected"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Requisição inválida",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro",
              "examples": [
                "invalid number"
              ]
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou expirado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro de autenticação",
              "example": "client not found"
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
              "description": "Descrição do erro interno",
              "example": "error rejecting call: timeout"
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
