<!-- source: https://docs.uazapi.com/reference/schemas/QuickReplyItemInput.md -->

# QuickReplyItemInput

```json
{
  "type": "object",
  "additionalProperties": false,
  "description": "Na criação, `shortCut` e `message` são obrigatórios. Na edição, só os campos enviados mudam; `message` substitui a mensagem inteira.",
  "properties": {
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
      "description": "Só na criação e só com `kind: text`: cria também no WhatsApp Business."
    },
    "message": {
      "$ref": "#/components/schemas/QuickReplyMessage"
    }
  }
}
```
