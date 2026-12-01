<!-- source: https://docs.uazapi.com/reference/getChatwootConfig.md -->

# Obter configuração do Chatwoot

GET /chatwoot/config

Retorna a configuração atual da integração com Chatwoot para a instância.

### Funcionalidades:
- Retorna todas as configurações do Chatwoot incluindo credenciais
- Mostra status de habilitação da integração
- Útil para verificar configurações atuais antes de fazer alterações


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
    "description": "Configuração obtida com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "chatwoot_enabled": {
              "type": "boolean",
              "description": "Se a integração com Chatwoot está habilitada",
              "example": true
            },
            "chatwoot_url": {
              "type": "string",
              "description": "URL base da instância Chatwoot",
              "example": "https://app.chatwoot.com"
            },
            "chatwoot_account_id": {
              "type": "integer",
              "format": "int64",
              "description": "ID da conta no Chatwoot",
              "example": 1
            },
            "chatwoot_inbox_id": {
              "type": "integer",
              "format": "int64",
              "description": "ID da inbox no Chatwoot",
              "example": 5
            },
            "chatwoot_access_token": {
              "type": "string",
              "description": "Token de acesso da API Chatwoot",
              "example": "pXXGHHHyJPYHYgWHJHYHgJjj"
            },
            "chatwoot_ignore_groups": {
              "type": "boolean",
              "description": "Se deve ignorar mensagens de grupos na sincronização",
              "example": false
            },
            "chatwoot_sign_messages": {
              "type": "boolean",
              "description": "Se deve assinar mensagens enviadas para o WhatsApp",
              "example": true
            },
            "chatwoot_create_new_conversation": {
              "type": "boolean",
              "description": "Sempre criar nova conversa ao invés de reutilizar conversas existentes",
              "example": false
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido/expirado"
  },
  "500": {
    "description": "Erro interno do servidor"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
