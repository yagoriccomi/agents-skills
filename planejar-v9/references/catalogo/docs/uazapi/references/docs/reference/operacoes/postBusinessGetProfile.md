<!-- source: https://docs.uazapi.com/reference/postBusinessGetProfile.md -->

# Obter o perfil comercial

POST /business/get/profile

Retorna os dados públicos do perfil comercial da conta conectada. Use para
revisar descrição, endereço, categoria e meios de contato antes de atualizar.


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
          "jid": {
            "type": "string",
            "description": "JID do perfil comercial a consultar",
            "example": "5511999999999@s.whatsapp.net"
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
    "description": "Perfil comercial recuperado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "object",
              "description": "Dados do perfil comercial",
              "properties": {
                "tag": {
                  "type": "string",
                  "description": "A tag do perfil comercial."
                },
                "description": {
                  "type": "string",
                  "description": "A descrição do perfil comercial."
                },
                "address": {
                  "type": "string",
                  "description": "O endereço do perfil comercial."
                },
                "email": {
                  "type": "string",
                  "description": "O email do perfil comercial."
                },
                "websites": {
                  "type": "array",
                  "items": {
                    "type": "string"
                  },
                  "description": "Os websites do perfil comercial."
                },
                "categories": {
                  "type": "array",
                  "items": {
                    "type": "object",
                    "properties": {
                      "id": {
                        "type": "string"
                      },
                      "localized_display_name": {
                        "type": "string"
                      }
                    }
                  },
                  "description": "As categorias do perfil comercial."
                }
              }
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
              "description": "Mensagem de erro de validação do payload ou do JID",
              "example": "invalid payload"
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
              "description": "Mensagem de erro de autenticação",
              "example": "client not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ao recuperar o perfil comercial",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem detalhando o erro encontrado"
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
