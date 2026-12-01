<!-- source: https://docs.uazapi.com/reference/getBusinessGetCategories.md -->

# Obter as categorias de negócios

GET /business/get/categories

Lista as categorias aceitas pelo perfil comercial. Use os identificadores
retornados ao atualizar a categoria da empresa.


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
    "description": "Categorias de negócios recuperadas com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "array",
              "description": "Lista de categorias de negócios",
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
              }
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
    "description": "Erro interno do servidor ao recuperar as categorias de negócios",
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
