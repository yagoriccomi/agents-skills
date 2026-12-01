<!-- source: https://docs.uazapi.com/reference/getGlobalWebhook.md -->

# Ver Webhook Global

GET /globalwebhook

Retorna a configuração atual do webhook global, incluindo:
- URL configurada
- Eventos ativos
- Filtros aplicados
- Configurações adicionais
- Saúde da entrega (`health`)

Exemplo de resposta:
```json
{
  "enabled": true,
  "url": "https://example.com/webhook",
  "events": ["messages", "messages_update"],
  "excludeMessages": ["wasSentByApi", "isGroupNo"],
  "addUrlEvents": true,
  "addUrlTypesMessages": true,
  "health": {
    "status": "ok",
    "avgMs": 180,
    "p95Ms": 420,
    "avgQueueWaitMs": 12,
    "timeouts": 0,
    "sample": 100,
    "since": "2026-10-24T09:00:00Z",
    "lastSuccessAt": "2026-10-24T14:31:07Z",
    "failCount": 0
  }
}
```

`health` tem o mesmo significado do [GET /webhook](/endpoint/get/webhook), mas valem para o webhook global, com as entregas de todas as instâncias juntas. Veja as mensagens perdidas em [GET /globalwebhook/errors](/endpoint/get/globalwebhook~errors).


## Autenticação

```json
[
  {
    "admintoken": []
  }
]
```

```json
{
  "admintoken": {
    "name": "admintoken",
    "type": "apiKey",
    "in": "header",
    "description": "Token de administrador para endpoints administrativos"
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Configuração atual do webhook global",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/Webhook"
        }
      }
    }
  },
  "401": {
    "description": "Token de administrador não fornecido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Unauthorized"
            }
          }
        }
      }
    }
  },
  "403": {
    "description": "Token de administrador inválido ou servidor demo",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "This is a public demo server. This endpoint has been disabled."
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Webhook global não encontrado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Global webhook not found"
            }
          }
        }
      }
    }
  }
}
```

## #/components/schemas/Webhook

```json
{
  "type": "object",
  "description": "Configuração completa de webhook com filtros e opções avançadas",
  "properties": {
    "id": {
      "type": "string",
      "description": "Identificador opaco gerado pelo servidor. Não presuma formato UUID."
    },
    "enabled": {
      "type": "boolean",
      "description": "Webhook ativo/inativo",
      "default": false
    },
    "url": {
      "type": "string",
      "format": "uri",
      "description": "URL de destino dos eventos"
    },
    "events": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": [
          "connection",
          "history",
          "messages",
          "messages_update",
          "newsletter_messages",
          "status_posts",
          "call",
          "contacts",
          "presence",
          "groups",
          "labels",
          "chats",
          "chat_labels",
          "sender"
        ]
      },
      "description": "Tipos de eventos monitorados"
    },
    "addUrlTypesMessages": {
      "type": "boolean",
      "description": "Incluir na URLs o tipo de mensagem",
      "default": false
    },
    "addUrlEvents": {
      "type": "boolean",
      "description": "Incluir na URL o nome do evento",
      "default": false
    },
    "excludeMessages": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": [
          "wasSentByApi",
          "wasNotSentByApi",
          "fromMeYes",
          "fromMeNo",
          "isGroupYes",
          "isGroupNo"
        ]
      },
      "description": "Filtros para excluir tipos de mensagens"
    },
    "health": {
      "$ref": "#/components/schemas/WebhookHealth",
      "description": "Saúde da entrega deste webhook. Só vem nas respostas; não é aceito no `POST`."
    }
  },
  "required": [
    "url",
    "events"
  ],
  "example": {
    "id": "wh_9a8b7c6d5e",
    "enabled": true,
    "url": "https://webhook.cool/example",
    "events": [
      "messages",
      "newsletter_messages",
      "connection"
    ],
    "addUrlTypesMessages": false,
    "addUrlEvents": false,
    "excludeMessages": [],
    "health": {
      "status": "ok",
      "avgMs": 180,
      "p95Ms": 420,
      "avgQueueWaitMs": 12,
      "timeouts": 0,
      "sample": 100,
      "since": "2026-10-24T09:00:00Z",
      "lastSuccessAt": "2026-10-24T14:31:07Z",
      "failCount": 0
    }
  }
}
```

## #/components/schemas/WebhookHealth

```json
{
  "type": "object",
  "description": "Como o destino está respondendo. Os tempos (`avgMs`, `p95Ms`, `avgQueueWaitMs`, `timeouts`, `sample`), `since` e `lastSuccessAt` contam desde o último reinício do servidor ou desde que o webhook foi salvo; `failCount`, `failingSince`, `lastError` e `autoDisabledAt` ficam guardados no banco. Salvar o webhook de novo (`POST`) zera tudo isto.",
  "properties": {
    "status": {
      "type": "string",
      "enum": [
        "unknown",
        "ok",
        "slow",
        "very_slow",
        "failing",
        "disabled"
      ],
      "description": "Resumo, na ordem em que cada regra é conferida:\n- `disabled`: o servidor desativou o webhook depois de 24 horas sem nenhuma entrega boa e pelo menos 10 falhas (`autoDisabledAt`).\n- `failing`: há falhas seguidas (`failCount` maior que 0) e nenhuma entrega boa depois delas.\n- `unknown`: nenhuma tentativa desde o último reinício ou desde que o webhook foi salvo.\n- `very_slow`: a média de resposta passa de 5 segundos ou alguma tentativa ficou sem resposta em 30 segundos.\n- `slow`: a média de resposta é de 1 segundo ou mais.\n- `ok`: o resto.",
      "example": "ok"
    },
    "avgMs": {
      "type": "integer",
      "description": "Tempo médio de resposta do destino nas últimas 100 tentativas, em ms.",
      "example": 180
    },
    "p95Ms": {
      "type": "integer",
      "description": "95% das últimas 100 tentativas responderam em até este tempo, em ms.",
      "example": 420
    },
    "avgQueueWaitMs": {
      "type": "integer",
      "description": "Tempo médio que o evento esperou na fila do servidor antes de ser enviado, nas últimas 100 tentativas, em ms. Um valor alto com `avgMs` baixo indica fila acumulada, não receptor lento.",
      "example": 12
    },
    "timeouts": {
      "type": "integer",
      "description": "Tentativas sem resposta em 30 segundos, entre as últimas 100.",
      "example": 0
    },
    "sample": {
      "type": "integer",
      "description": "Quantas tentativas entram nos tempos (até 100). `0` ainda sem tentativas.",
      "example": 100
    },
    "since": {
      "type": "string",
      "format": "date-time",
      "description": "Desde quando os tempos são contados (UTC). Não vem se o servidor ainda não registrou nada deste webhook desde o último reinício; salvar o webhook já o registra.",
      "example": "2026-10-24T09:00:00Z"
    },
    "lastSuccessAt": {
      "type": "string",
      "format": "date-time",
      "description": "Última entrega com resposta 2xx, desde `since` (UTC). Não vem quando ainda não houve.",
      "example": "2026-10-24T14:31:07Z"
    },
    "failCount": {
      "type": "integer",
      "description": "Entregas que falharam de vez, seguidas, desde a última que deu certo. Conta todos os eventos, não só `messages`, e só depois da última nova tentativa (`retries`).",
      "example": 0
    },
    "failingSince": {
      "type": "string",
      "format": "date-time",
      "description": "Desde quando está falhando (UTC). Só vem enquanto `failCount` for maior que 0.",
      "example": "2026-10-24T10:02:41Z"
    },
    "lastError": {
      "type": "string",
      "description": "Último erro, com o evento na frente e até 200 caracteres.",
      "example": "messages: webhook returned non-success status: 502 Bad Gateway"
    },
    "autoDisabledAt": {
      "type": "string",
      "format": "date-time",
      "description": "Quando o servidor desativou o webhook (UTC). Para religar, corrija o receptor e salve de novo com `enabled: true`.",
      "example": "2026-10-25T10:12:03Z"
    }
  },
  "required": [
    "status",
    "avgMs",
    "p95Ms",
    "avgQueueWaitMs",
    "timeouts",
    "sample",
    "failCount"
  ]
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
