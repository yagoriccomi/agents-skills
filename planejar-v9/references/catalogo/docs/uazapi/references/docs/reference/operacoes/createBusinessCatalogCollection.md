<!-- source: https://docs.uazapi.com/reference/createBusinessCatalogCollection.md -->

# Criar coleção no catálogo

POST /business/catalog/collection/create

Cria uma coleção no catálogo da instância autenticada com produtos
existentes. Use os IDs retornados pela listagem de produtos.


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
          "name",
          "product_ids"
        ],
        "properties": {
          "name": {
            "type": "string",
            "minLength": 1
          },
          "product_ids": {
            "type": "array",
            "minItems": 1,
            "items": {
              "type": "string"
            }
          }
        }
      },
      "example": {
        "name": "Novidades",
        "product_ids": [
          "1234567890"
        ]
      }
    }
  }
}
```

## Respostas

```json
{
  "201": {
    "description": "Coleção criada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "response"
          ],
          "properties": {
            "response": {
              "$ref": "#/components/schemas/BusinessCollectionMutationResult"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Nome ou lista de produtos inválidos"
  },
  "401": {
    "description": "Token inválido"
  },
  "500": {
    "description": "Não foi possível criar a coleção"
  }
}
```

## #/components/schemas/BusinessCollectionMutationResult

```json
{
  "type": "object",
  "required": [
    "id",
    "review_status"
  ],
  "properties": {
    "id": {
      "type": "string"
    },
    "review_status": {
      "type": "string"
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
