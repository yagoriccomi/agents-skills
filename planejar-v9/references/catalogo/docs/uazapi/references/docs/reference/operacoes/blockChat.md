<!-- source: https://docs.uazapi.com/reference/blockChat.md -->

# Bloqueia ou desbloqueia contato do WhatsApp

POST /chat/block

Bloqueia ou desbloqueia um contato do WhatsApp. Contatos bloqueados não podem enviar mensagens 
para a instância e a instância não pode enviar mensagens para eles.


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
            "description": "Número do WhatsApp no formato internacional (ex. 5511999999999)",
            "example": "5511999999999"
          },
          "block": {
            "type": "boolean",
            "description": "True para bloquear, False para desbloquear",
            "example": true
          }
        },
        "required": [
          "number",
          "block"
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
    "description": "Operação realizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Blocked successfully"
            },
            "blockList": {
              "type": "array",
              "description": "Lista atualizada de contatos bloqueados",
              "items": {
                "type": "string"
              },
              "example": [
                "5511999999999@s.whatsapp.net",
                "5511888888888@s.whatsapp.net"
              ]
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Não autorizado - token inválido"
  },
  "404": {
    "description": "Contato não encontrado"
  },
  "500": {
    "description": "Erro do servidor ao processar a requisição"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
