<!-- source: https://docs.uazapi.com/reference/deleteBusinessCatalogCollection.md -->

# Apagar coleção do catálogo

DELETE /business/catalog/collection/{id}

Apaga uma coleção da instância autenticada. Os produtos não são apagados
do catálogo.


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

## Respostas

```json
{
  "200": {
    "description": "Coleção apagada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "response"
          ],
          "properties": {
            "response": {
              "type": "string",
              "example": "Deleted collection"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "ID inválido"
  },
  "401": {
    "description": "Token inválido"
  },
  "500": {
    "description": "Não foi possível apagar a coleção"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
