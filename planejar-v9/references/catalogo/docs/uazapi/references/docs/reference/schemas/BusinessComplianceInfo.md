<!-- source: https://docs.uazapi.com/reference/schemas/BusinessComplianceInfo.md -->

# BusinessComplianceInfo

```json
{
  "type": "object",
  "properties": {
    "country_code_origin": {
      "type": "string"
    },
    "importer_name": {
      "type": "string"
    },
    "importer_address": {
      "$ref": "#/components/schemas/BusinessAddress"
    }
  }
}
```
