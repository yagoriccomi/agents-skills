<!-- source: https://docs.uazapi.com/reference/schemas/BusinessCatalogPage.md -->

# BusinessCatalogPage

```json
{
  "type": "object",
  "required": [
    "products"
  ],
  "properties": {
    "next": {
      "type": "string",
      "description": "Cursor da próxima página."
    },
    "previous": {
      "type": "string",
      "description": "Cursor da página anterior."
    },
    "products": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/BusinessProduct"
      }
    }
  }
}
```
