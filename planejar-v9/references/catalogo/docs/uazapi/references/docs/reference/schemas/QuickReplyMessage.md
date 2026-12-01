<!-- source: https://docs.uazapi.com/reference/schemas/QuickReplyMessage.md -->

# QuickReplyMessage

```json
{
  "type": "object",
  "required": [
    "kind"
  ],
  "additionalProperties": true,
  "description": "Mensagem guardada: `kind` mais o mesmo corpo do envio correspondente, sem `number` e sem campos de envio (`replyid`, `mentions`, `delay`, `readchat`, `readmessages`, `async`, `forward`, `track_source`, `track_id`).\n\n| kind | Corpo igual a | Observação |\n|---|---|---|\n| `text` | `text` | Aceita placeholders como `{{name}}`. |\n| `media` | [`/send/media`](/endpoint/post/send~media): `type`, `file`, `text`, `docName` | `type`: image, video, document, audio, ptt ou myaudio. `file` por URL fica como foi enviado; em base64, é guardado pela API (imagem 5 MB, áudio e vídeo 16 MB, documento 20 MB; 50 MB por instância). |\n| `contact` | [`/send/contact`](/endpoint/post/send~contact) | `fullName` e `phoneNumber` obrigatórios. |\n| `location` | [`/send/location`](/endpoint/post/send~location) | `latitude` e `longitude` obrigatórias. |\n| `menu` | [`/send/menu`](/endpoint/post/send~menu) | `type`: button, button_legacy, list ou poll (carrossel ainda não). A mídia do botão (`file`) só por URL. As opções precisam dar para enviar, senão `400`: enquete com pelo menos 2, lista com pelo menos um item (seção `[...]` não conta) e botões com pelo menos 1. |\n| `pix` | [`/send/pix-button`](/endpoint/post/send~pix-button) | `pixType` e `pixKey` obrigatórios. |",
  "properties": {
    "kind": {
      "type": "string",
      "enum": [
        "text",
        "media",
        "contact",
        "location",
        "menu",
        "pix"
      ]
    }
  },
  "example": {
    "kind": "location",
    "name": "Loja Centro",
    "address": "Av. Paulista, 1000",
    "latitude": -23.5614,
    "longitude": -46.6559
  }
}
```
