<!-- source: https://docs.uazapi.com/reference/deleteQuickReply.md -->

# Apagar resposta rápida

DELETE /quick-replies/{id}

Apaga a resposta rápida e o arquivo guardado, se houver. Respostas no WhatsApp Business são apagadas lá também.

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

## Respostas

```json
{
  "204": {
    "description": "Resposta rápida apagada"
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
