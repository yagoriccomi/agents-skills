<!-- source: https://docs.uazapi.com/reference/schemas/BusinessCollection.md -->

# BusinessCollection

```json
{
  "type": "object",
  "required": [
    "id",
    "name",
    "products",
    "status_info"
  ],
  "properties": {
    "id": {
      "type": "string"
    },
    "name": {
      "type": "string"
    },
    "next": {
      "type": "string"
    },
    "previous": {
      "type": "string"
    },
    "products": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/BusinessProduct"
      }
    },
    "status_info": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string"
        },
        "can_appeal": {
          "type": "boolean"
        },
        "commerce_url": {
          "type": "string"
        },
        "reject_reason": {
          "type": "string"
        }
      }
    }
  }
}
```
