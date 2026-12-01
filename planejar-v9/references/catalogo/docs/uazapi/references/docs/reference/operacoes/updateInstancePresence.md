<!-- source: https://docs.uazapi.com/reference/updateInstancePresence.md -->

# Atualizar status de presença da instância

POST /instance/presence

Atualiza o status de presença global da conta do WhatsApp atualmente conectada. Este endpoint permite:
1. Definir se a conta aparece como disponível ("online") ou indisponível
2. Controlar o status de presença para todos os contatos
3. Salvar o estado atual da presença para a conta conectada

Tipos de presença suportados:
- available: Marca a conta como disponível/online
- unavailable: Marca a conta como indisponível/offline

**Atenção**:
- O status de presença pode ser temporariamente alterado para "available" (online) em algumas situações internas da API, e com isso o visto por último também pode ser atualizado.
- Caso isso for um problema, considere alterar suas configurações de privacidade no WhatsApp para não mostrar o visto por último e/ou quem pode ver seu status "online".

**⚠️ Importante - Limitação do Presence "unavailable"**:
- **Quando a API é o único dispositivo ativo**: Confirmações de entrega/leitura (ticks cinzas/azuis) não são enviadas nem recebidas
- **Impacto**: Eventos `message_update` com status de entrega podem não ser recebidos
- **Solução**: Se precisar das confirmações, mantenha WhatsApp Web ou aplicativo móvel ativo ou use presence "available" 

Exemplo de requisição:
```json
{
  "presence": "available"
}
```

Exemplo de resposta:
```json
{
  "response": "Presence updated successfully"
}
```

Erros comuns:
- 401: Token inválido ou expirado
- 400: Valor de presença inválido
- 500: Erro ao atualizar presença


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
          "presence": {
            "type": "string",
            "description": "Status de presença da conta atualmente conectada",
            "enum": [
              "available",
              "unavailable"
            ],
            "example": "available"
          }
        },
        "required": [
          "presence"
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
    "description": "Presença atualizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Presence updated successfully"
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
                "Invalid payload",
                "Invalid presence value, use available or unavailable"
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
