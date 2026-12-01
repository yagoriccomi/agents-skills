<!-- source: https://docs.uazapi.com/reference/schemas/WebhookEvent.md -->

# WebhookEvent

```json
{
  "type": "object",
  "description": "Envelope comum de callHook. Campos específicos ficam na raiz e variam por evento. O token é sensível; não registre o payload completo.",
  "required": [
    "EventType",
    "owner",
    "token",
    "BaseUrl"
  ],
  "properties": {
    "EventType": {
      "type": "string",
      "description": "Tipo de evento, por exemplo connection ou messages."
    },
    "owner": {
      "type": "string"
    },
    "token": {
      "type": "string",
      "description": "Token da instância; dado sensível."
    },
    "BaseUrl": {
      "type": "string"
    },
    "instanceName": {
      "type": "string"
    }
  },
  "additionalProperties": true
}
```
