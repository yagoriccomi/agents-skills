<!-- source: https://docs.uazapi.com/reference/updateProfileImage.md -->

# Altera a imagem do perfil do WhatsApp

POST /profile/image

Altera a imagem de perfil da conta do WhatsApp atualmente conectada.

O endpoint realiza:
- Atualiza a imagem do perfil usando 
- Processa a imagem (URL, base64 ou comando de remoção)
- Sincroniza a mudança com o servidor do WhatsApp
- Retorna confirmação da alteração

**Importante**: 
- A conta do WhatsApp deve estar conectada
- A imagem será visível para todos os contatos
- A imagem deve estar em formato JPEG e tamanho 640x640 pixels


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
          "image"
        ],
        "properties": {
          "image": {
            "type": "string",
            "description": "Imagem do perfil. Pode ser:\n- URL da imagem (http/https)\n- String base64 da imagem\n- \"remove\" ou \"delete\" para remover a imagem atual\n",
            "example": "https://picsum.photos/640/640.jpg",
            "oneOf": [
              {
                "description": "URL da imagem",
                "example": "https://picsum.photos/640/640.jpg"
              },
              {
                "description": "Imagem em base64",
                "example": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCdABmX/9k="
              },
              {
                "description": "Comando para remover imagem",
                "example": "remove"
              }
            ]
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
    "description": "Imagem do perfil alterada com sucesso",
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
              "example": "Imagem do perfil alterada com sucesso"
            },
            "profile": {
              "type": "object",
              "properties": {
                "image_updated": {
                  "type": "boolean",
                  "description": "Indica se a imagem foi atualizada",
                  "example": true
                },
                "image_removed": {
                  "type": "boolean",
                  "description": "Indica se a imagem foi removida",
                  "example": false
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
              "example": "Formato de imagem inválido ou URL inacessível"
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
  "413": {
    "description": "Imagem muito grande",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Imagem muito grande, tamanho máximo permitido excedido"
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
              "example": "Erro ao alterar imagem do perfil"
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
