<!-- source: https://docs.uazapi.com/reference/updateBusinessCatalogCollection.md -->

# Editar coleção do catálogo

PATCH /business/catalog/collection/{id}

Altera apenas os campos enviados da coleção indicada pelo `id` da URL.
Envie pelo menos uma alteração. `add_product_ids` adiciona produtos e
`remove_product_ids` remove produtos da coleção sem apagá-los do catálogo.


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
    "name": "id",
    "in": "path",
    "required": true,
    "schema": {
      "type": "string"
    },
    "description": "ID da coleção."
  }
]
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
          "name": {
            "type": "string"
          },
          "add_product_ids": {
            "type": "array",
            "items": {
              "type": "string"
            }
          },
          "remove_product_ids": {
            "type": "array",
            "items": {
              "type": "string"
            }
          }
        }
      },
      "example": {
        "name": "Em destaque",
        "add_product_ids": [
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
  "200": {
    "description": "Coleção atualizada",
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
    "description": "ID ou alteração inválidos"
  },
  "401": {
    "description": "Token inválido"
  },
  "500": {
    "description": "Não foi possível editar a coleção"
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
