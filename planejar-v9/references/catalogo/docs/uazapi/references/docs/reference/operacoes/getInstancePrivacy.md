<!-- source: https://docs.uazapi.com/reference/getInstancePrivacy.md -->

# Buscar configurações de privacidade

GET /instance/privacy

Busca as configurações de privacidade atuais da conta do WhatsApp atualmente conectada.

**Importante - Diferença entre Status e Broadcast:**

- **Status**: Refere-se ao recado personalizado que aparece embaixo do nome do usuário (ex: "Disponível", "Ocupado", texto personalizado)
- **Broadcast**: Refere-se ao envio de "stories/reels" (fotos/vídeos temporários)

**Limitação**: As configurações de privacidade do broadcast (stories/reels) não estão disponíveis para alteração via API.

Retorna todas as configurações de privacidade como quem pode:
- Adicionar aos grupos
- Ver visto por último
- Ver status (recado embaixo do nome)
- Ver foto de perfil
- Receber confirmação de leitura
- Ver status online
- Fazer chamadas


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
    "description": "Configurações de privacidade obtidas com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "groupadd": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode adicionar aos grupos. Valores - all, contacts, contact_blacklist, none",
              "example": "contacts"
            },
            "last": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver visto por último. Valores - all, contacts, contact_blacklist, none",
              "example": "contacts"
            },
            "status": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver status (recado embaixo do nome). Valores - all, contacts, contact_blacklist, none",
              "example": "contacts"
            },
            "profile": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver foto de perfil. Valores - all, contacts, contact_blacklist, none",
              "example": "contacts"
            },
            "readreceipts": {
              "type": "string",
              "enum": [
                "all",
                "none"
              ],
              "description": "Confirmação de leitura. Valores - all, none",
              "example": "all"
            },
            "online": {
              "type": "string",
              "enum": [
                "all",
                "match_last_seen"
              ],
              "description": "Quem pode ver status online. Valores - all, match_last_seen",
              "example": "all"
            },
            "calladd": {
              "type": "string",
              "enum": [
                "all",
                "known"
              ],
              "description": "Quem pode fazer chamadas. Valores - all, known",
              "example": "all"
            }
          }
        },
        "examples": {
          "success": {
            "summary": "Configurações de privacidade obtidas",
            "value": {
              "groupadd": "contacts",
              "last": "contacts",
              "status": "contacts",
              "profile": "contacts",
              "readreceipts": "all",
              "online": "all",
              "calladd": "all"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token de autenticação inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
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
