<!-- source: https://docs.uazapi.com/reference/schemas/GroupParticipant.md -->

# GroupParticipant

```json
{
  "type": "object",
  "description": "Participante de um grupo",
  "properties": {
    "JID": {
      "type": "string",
      "format": "jid",
      "description": "Identificador do participante"
    },
    "LID": {
      "type": "string",
      "format": "jid",
      "description": "Identificador local do participante"
    },
    "PhoneNumber": {
      "type": "string",
      "format": "jid",
      "description": "Número do participante (quando disponível)"
    },
    "IsAdmin": {
      "type": "boolean",
      "description": "Indica se é administrador"
    },
    "IsSuperAdmin": {
      "type": "boolean",
      "description": "Indica se é super administrador"
    },
    "DisplayName": {
      "type": "string",
      "description": "Nome exibido ou resolvido localmente para o participante"
    },
    "ImagePreview": {
      "type": "string",
      "description": "Campo legado não preenchido. Use participant_profiles[].image_preview_url.",
      "deprecated": true
    },
    "Error": {
      "type": "integer",
      "description": "Código de erro ao adicionar participante",
      "minimum": 0
    },
    "AddRequest": {
      "description": "Informações da solicitação de entrada",
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "Code": {
              "type": "string",
              "description": "Código da solicitação"
            },
            "Expiration": {
              "type": "string",
              "format": "date-time",
              "description": "Data de expiração da solicitação"
            }
          }
        },
        {
          "type": "null"
        }
      ]
    },
    "Username": {
      "type": "string",
      "description": "Username observado no WhatsApp, quando disponível."
    }
  }
}
```
