<!-- source: https://docs.uazapi.com/reference/schemas/QuickReplyItemList.md -->

# QuickReplyItemList

```json
{
  "type": "object",
  "required": [
    "items",
    "pagination"
  ],
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/QuickReplyItem"
      }
    },
    "pagination": {
      "$ref": "#/components/schemas/OffsetPagination"
    }
  }
}
```
