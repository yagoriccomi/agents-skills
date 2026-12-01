<!-- source: https://docs.uazapi.com/reference/updateQuickReply.md -->

# Editar resposta rápida

PATCH /quick-replies/{id}

Altera só os campos enviados. `message` substitui a mensagem inteira; trocar ou remover um arquivo apaga o anterior. Se outra edição trocar a mensagem ao mesmo tempo, esta volta `409` com `conflict` e nada é gravado. Respostas no WhatsApp Business continuam só de texto.

## Autenticação

```json
[
  {
    "token": []
  }
]
```

```json
{
  "token": {
    "name": "token",
    "type": "apiKey",
    "in": "header"
  }
}
```

## Parâmetros

```json
[
  {
    "name": "id",
    "in": "path",
    "required": true,
    "schema": {
      "type": "string"
    },
    "description": "ID da resposta rápida."
  }
]
```

## Corpo da requisição

```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/QuickReplyItemInput"
      },
      "example": {
        "shortCut": "endereco-centro"
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Resposta rápida atualizada",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/QuickReplyItem"
        }
      }
    }
  },
  "400": {
    "$ref": "#/components/responses/BadRequest"
  },
  "401": {
    "$ref": "#/components/responses/Unauthorized"
  },
  "404": {
    "$ref": "#/components/responses/NotFound"
  },
  "409": {
    "$ref": "#/components/responses/QuickReplyConflict"
  },
  "500": {
    "$ref": "#/components/responses/InternalError"
  },
  "502": {
    "$ref": "#/components/responses/WhatsAppSyncFailed"
  }
}
```

## #/components/schemas/QuickReplyItemInput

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

## #/components/schemas/QuickReplyMessage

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

## #/components/schemas/QuickReplyItem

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

## #/components/responses/BadRequest

```json
{
  "description": "Requisição inválida. `invalid_body`: JSON malformado ou campo desconhecido. `validation_failed`: valor fora do permitido.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/ApiError"
      }
    }
  }
}
```

## #/components/schemas/ApiError

```json
{
  "type": "object",
  "description": "Erro padrão das rotas novas. `code` é estável e serve para tratar o erro no código; `error` é a mensagem para pessoas e pode mudar.",
  "required": [
    "error"
  ],
  "properties": {
    "error": {
      "type": "string",
      "description": "Mensagem legível do erro.",
      "example": "temperature must be between 0 and 2"
    },
    "code": {
      "type": "string",
      "description": "Código estável do erro, como `validation_failed` ou `not_found`.",
      "example": "validation_failed"
    }
  }
}
```

## #/components/responses/Unauthorized

```json
{
  "description": "Token ausente ou inválido.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/AuthError"
      }
    }
  }
}
```

## #/components/schemas/AuthError

```json
{
  "type": "object",
  "description": "Erro de autenticação, o mesmo de todas as rotas: `code` é o status HTTP.",
  "required": [
    "code",
    "message"
  ],
  "properties": {
    "code": {
      "type": "integer",
      "example": 401
    },
    "message": {
      "type": "string",
      "example": "Invalid token."
    },
    "data": {
      "type": "object"
    }
  }
}
```

## #/components/responses/NotFound

```json
{
  "description": "Nenhum recurso com esse `id` nesta instância.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/ApiError"
      }
    }
  }
}
```

## #/components/responses/QuickReplyConflict

```json
{
  "description": "Conflito com o estado da instância ou da resposta. `instance_not_paired`: a instância ainda não foi conectada ao WhatsApp; conecte antes. `instance_not_connected`: resposta do WhatsApp Business (`onWhatsApp`) só é criada, editada ou apagada com a instância conectada. `conflict` (só na edição): outra edição trocou a mensagem ao mesmo tempo; nada foi gravado, leia a resposta de novo e repita.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/ApiError"
      }
    }
  }
}
```

## #/components/responses/InternalError

```json
{
  "description": "Falha inesperada ao gravar ou ler os dados.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/ApiError"
      }
    }
  }
}
```

## #/components/responses/WhatsAppSyncFailed

```json
{
  "description": "A mudança não chegou ao WhatsApp Business (`whatsapp_sync_failed`). Só acontece com respostas `onWhatsApp`. Nada foi gravado nem apagado; tente de novo.",
  "content": {
    "application/json": {
      "schema": {
        "$ref": "#/components/schemas/ApiError"
      }
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
