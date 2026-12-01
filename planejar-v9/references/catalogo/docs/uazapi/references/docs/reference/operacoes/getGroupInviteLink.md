<!-- source: https://docs.uazapi.com/reference/getGroupInviteLink.md -->

# Gerar link de convite para um grupo

GET /group/invitelink/{groupJID}

Retorna o link de convite para o grupo especificado. 
Esta operação requer que a conta conectada seja administradora do grupo.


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

## Parâmetros

```json
[
  {
    "name": "groupJID",
    "in": "path",
    "required": true,
    "schema": {
      "type": "string",
      "description": "JID (ID do grupo) no formato WhatsApp.",
      "example": "120363153742561022@g.us"
    }
  }
]
```

## Respostas

```json
{
  "200": {
    "description": "Link de convite gerado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "inviteLink"
          ],
          "properties": {
            "inviteLink": {
              "type": "string",
              "description": "Link de convite completo para o grupo",
              "example": "https://chat.whatsapp.com/AbCdEfGhIjKlMnOpQrStUv"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro ao processar a solicitação",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou ausente",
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
