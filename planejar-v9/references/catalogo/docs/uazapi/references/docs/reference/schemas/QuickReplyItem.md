<!-- source: https://docs.uazapi.com/reference/schemas/QuickReplyItem.md -->

# QuickReplyItem

```json
{
  "type": "object",
  "required": [
    "id",
    "shortCut",
    "aiDescription",
    "onWhatsApp",
    "message",
    "createdAt",
    "updatedAt"
  ],
  "properties": {
    "id": {
      "type": "string",
      "readOnly": true
    },
    "shortCut": {
      "type": "string",
      "description": "Atalho para encontrar a resposta (e o que a IA usa para escolher)."
    },
    "aiDescription": {
      "type": "string",
      "description": "Reservado ao atendimento automático. Vazio por padrão."
    },
    "onWhatsApp": {
      "type": "boolean",
      "description": "Se a resposta também está no WhatsApp Business (só texto)."
    },
    "message": {
      "$ref": "#/components/schemas/QuickReplyMessage"
    },
    "createdAt": {
      "type": "string",
      "readOnly": true
    },
    "updatedAt": {
      "type": "string",
      "readOnly": true
    }
  }
}
```
