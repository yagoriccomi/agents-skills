<!-- source: https://docs.uazapi.com/reference/schemas/MessageReceipt.md -->

# MessageReceipt

```json
{
  "type": "object",
  "description": "Confirmação de um participante numa mensagem de grupo.",
  "required": [
    "participant",
    "participant_pn",
    "participant_lid",
    "state",
    "timestamp"
  ],
  "properties": {
    "participant": {
      "type": "string",
      "description": "Quem confirmou: o número (`@s.whatsapp.net`) quando conhecido; senão, o LID.",
      "example": "5511911110000@s.whatsapp.net"
    },
    "participant_pn": {
      "type": [
        "string",
        "null"
      ],
      "description": "Número do participante, quando conhecido.",
      "example": "5511911110000@s.whatsapp.net"
    },
    "participant_lid": {
      "type": [
        "string",
        "null"
      ],
      "description": "LID do participante, quando conhecido.",
      "example": "300001@lid"
    },
    "state": {
      "type": "string",
      "enum": [
        "Delivered",
        "Read",
        "Played"
      ],
      "description": "Tipo da confirmação. Cada estado é um item separado: o `Read` de um participante não apaga o `Delivered` dele."
    },
    "timestamp": {
      "type": "integer",
      "format": "int64",
      "description": "Segundos Unix da primeira confirmação recebida desse participante e estado (vários aparelhos contam uma vez).",
      "example": 1788868842
    }
  },
  "additionalProperties": false
}
```
