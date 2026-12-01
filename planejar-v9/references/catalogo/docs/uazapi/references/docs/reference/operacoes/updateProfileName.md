<!-- source: https://docs.uazapi.com/reference/updateProfileName.md -->

# Altera o nome do perfil do WhatsApp

POST /profile/name

Altera o nome de exibição do perfil da conta do WhatsApp atualmente conectada.

O endpoint realiza:
- Atualiza o nome do perfil usando o WhatsApp AppState
- Sincroniza a mudança com o servidor do WhatsApp
- Retorna confirmação da alteração

**Importante**: 
- A conta do WhatsApp deve estar conectada
- O nome será visível para todos os contatos
- Pode haver um limite de alterações por período (conforme WhatsApp)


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
          "name"
        ],
        "properties": {
          "name": {
            "type": "string",
            "description": "Novo nome do perfil do WhatsApp",
            "example": "Minha Empresa - Atendimento",
            "maxLength": 25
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
    "description": "Nome do perfil alterado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "message": {
              "type": "string",
              "example": "Nome do perfil alterado com sucesso"
            },
            "profile": {
              "type": "object",
              "properties": {
                "name": {
                  "type": "string",
                  "description": "Novo nome do perfil",
                  "example": "Minha Empresa - Atendimento"
                },
                "updated_at": {
                  "type": "integer",
                  "description": "Timestamp da alteração (Unix timestamp)",
                  "example": 1704067200
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados inválidos na requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Nome muito longo ou inválido"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Sem sessão ativa",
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
  "403": {
    "description": "Ação não permitida",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Limite de alterações excedido ou conta com restrições"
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
              "example": "Erro ao alterar nome do perfil"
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
