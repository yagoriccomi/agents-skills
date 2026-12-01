<!-- source: https://docs.uazapi.com/reference/schemas/OffsetPagination.md -->

# OffsetPagination

```json
{
  "type": "object",
  "description": "Paginação por `limit`/`offset`. Para a próxima página, repita a chamada com `offset = nextOffset` enquanto `hasMore` for `true`.",
  "required": [
    "totalRecords",
    "limit",
    "offset",
    "hasMore",
    "nextOffset"
  ],
  "properties": {
    "totalRecords": {
      "type": "integer",
      "description": "Total de itens."
    },
    "limit": {
      "type": "integer",
      "description": "Máximo de itens pedido."
    },
    "offset": {
      "type": "integer",
      "description": "Posição do primeiro item da página."
    },
    "hasMore": {
      "type": "boolean",
      "description": "Se há mais itens depois desta página."
    },
    "nextOffset": {
      "type": "integer",
      "description": "`offset` da próxima página."
    }
  }
}
```
