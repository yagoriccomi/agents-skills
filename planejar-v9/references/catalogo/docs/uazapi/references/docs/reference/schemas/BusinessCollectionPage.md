<!-- source: https://docs.uazapi.com/reference/schemas/BusinessCollectionPage.md -->

# BusinessCollectionPage

```json
{
  "type": "object",
  "required": [
    "collections"
  ],
  "properties": {
    "next": {
      "type": "string",
      "description": "Cursor da próxima página, quando houver."
    },
    "collections": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/BusinessCollection"
      }
    }
  }
}
```
