<!-- source: https://docs.uazapi.com/reference/updateGlobalWebhook.md -->

# Configurar Webhook Global

POST /globalwebhook

Configura um webhook global que receberá eventos de todas as instâncias.

### 🚀 Configuração Simples (Recomendada)

**Para a maioria dos casos de uso**:
- Configure apenas URL e eventos desejados, com `"enabled": true`
- Modo simples por padrão (sem complexidade)
- **Importante**: sem `enabled`, o global é salvo **desligado**, mesmo que já estivesse ativo
- **Recomendado**: Sempre use `"excludeMessages": ["wasSentByApi"]` para evitar loops
- **Exemplo**: `{"url": "https://webhook.cool/global", "enabled": true, "events": ["messages", "connection"], "excludeMessages": ["wasSentByApi"]}`

### 🧪 Sites para Testes (ordenados por qualidade)

**Para testar webhooks durante desenvolvimento**:
1. **https://webhook.cool/** - ⭐ Melhor opção (sem rate limit, interface limpa)
2. **https://rbaskets.in/** - ⭐ Boa alternativa (confiável, baixo rate limit)
3. **https://webhook.site/** - ⚠️ Evitar se possível (rate limit agressivo)

### Funcionalidades Principais:
- Configuração de URL para recebimento de eventos
- Seleção granular de tipos de eventos
- Filtragem avançada de mensagens
- Parâmetros adicionais na URL

**Eventos Disponíveis**:
- `connection`: Alterações no estado da conexão
- `history`: Recebimento de histórico de mensagens
- `messages`: Novas mensagens recebidas
- `messages_update`: Atualizações em mensagens existentes
- `newsletter_messages`: Novos posts/mensagens de canais do WhatsApp
- `status_posts`: Publicações de Status dos contatos (`status@broadcast`) e de grupos
- `call`: Eventos de chamadas VoIP
- `contacts`: Atualizações na agenda de contatos
- `presence`: Alterações no status de presença
- `groups`: Modificações em grupos
- `labels`: Gerenciamento de etiquetas
- `chats`: Eventos de conversas
- `chat_labels`: Alterações em etiquetas de conversas
- `sender`: Atualizações de campanhas, quando inicia, e quando completa

`newsletter_messages` e `status_posts` só chegam a quem os inclui pelo nome em `events`; lista vazia ou `All` não os incluem.

**Remover mensagens com base nos filtros**:
- `wasSentByApi`: Mensagens originadas pela API ⚠️ **IMPORTANTE:** Use sempre este filtro para evitar loops em automações
- `wasNotSentByApi`: Mensagens não originadas pela API
- `fromMeYes`: Mensagens enviadas pelo usuário
- `fromMeNo`: Mensagens recebidas de terceiros
- `isGroupYes`: Mensagens em grupos
- `isGroupNo`: Mensagens em conversas individuais

Os filtros valem para `messages`, `messages_update`, `status_posts` e `newsletter_messages`.
`isGroupYes` e `isGroupNo` não valem para `status_posts` e `newsletter_messages`: quem quer só os Status
de grupo ou só os de contatos separa pelo campo `isGroup` do payload.

💡 **Prevenção de Loops Globais**: O webhook global recebe eventos de TODAS as instâncias. Se você tem automações que enviam mensagens via API, sempre inclua `"excludeMessages": ["wasSentByApi"]`. Caso prefira receber esses eventos, certifique-se de que sua automação detecta mensagens enviadas pela própria API para não criar loops infinitos em múltiplas instâncias.

**Parâmetros de URL**:
- `addUrlEvents` (boolean): Quando ativo, adiciona o tipo do evento como path parameter na URL.
  Exemplo: `https://api.example.com/webhook/{evento}`
- `addUrlTypesMessages` (boolean): Quando ativo, adiciona o tipo da mensagem como path parameter na URL.
  Exemplo: `https://api.example.com/webhook/{tipo_mensagem}`

**Combinações de Parâmetros**:
- Ambos ativos: `https://api.example.com/webhook/{evento}/{tipo_mensagem}`
  Exemplo real: `https://api.example.com/webhook/message/conversation`
- Apenas eventos: `https://api.example.com/webhook/message`
- Apenas tipos: `https://api.example.com/webhook/conversation`

**Notas Técnicas**:
1. Os parâmetros são adicionados na ordem: evento → tipo mensagem
2. A URL deve ser configurada para aceitar esses parâmetros dinâmicos
3. Funciona com qualquer combinação de eventos/mensagens

**Saúde**:
- Salvar o webhook global zera o estado de falha e a `health`. Um global que o servidor desativou (24 horas sem entrega boa e pelo menos 10 falhas) volta a entregar salvando de novo com `enabled: true`.
- Veja a saúde em [GET /globalwebhook](/endpoint/get/globalwebhook), as mensagens que falharam em [GET /globalwebhook/errors](/endpoint/get/globalwebhook~errors).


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

## Corpo da requisição

```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "properties": {
          "enabled": {
            "type": "boolean",
            "description": "Liga ou desliga o webhook global. Omitido, o webhook é salvo **desligado** (`false`): mande `true` para ligar ou para reativar um webhook desativado automaticamente.",
            "example": true
          },
          "url": {
            "type": "string",
            "format": "uri",
            "description": "URL para receber os eventos",
            "example": "https://webhook.cool/global"
          },
          "events": {
            "type": "array",
            "description": "Lista de eventos monitorados",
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
            "example": [
              "messages",
              "connection"
            ]
          },
          "excludeMessages": {
            "type": "array",
            "description": "Filtros para excluir tipos de mensagens",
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
            "example": [
              "wasSentByApi"
            ]
          },
          "addUrlEvents": {
            "type": "boolean",
            "description": "Adiciona o tipo do evento como parâmetro na URL.\n- `false` (padrão): URL normal\n- `true`: Adiciona evento na URL (ex: `/webhook/message`)\n",
            "default": false
          },
          "addUrlTypesMessages": {
            "type": "boolean",
            "description": "Adiciona o tipo da mensagem como parâmetro na URL.\n- `false` (padrão): URL normal  \n- `true`: Adiciona tipo da mensagem (ex: `/webhook/conversation`)\n",
            "default": false
          }
        },
        "required": [
          "url",
          "events"
        ]
      },
      "examples": {
        "configuracao_simples": {
          "summary": "Configuração Simples (Recomendada)",
          "description": "Configuração básica sem complexidade",
          "value": {
            "url": "https://webhook.cool/global",
            "enabled": true,
            "events": [
              "messages",
              "connection"
            ],
            "excludeMessages": [
              "wasSentByApi"
            ]
          }
        },
        "configuracao_completa": {
          "summary": "Configuração Completa",
          "description": "Exemplo com todos os recursos",
          "value": {
            "url": "https://webhook.cool/api",
            "enabled": true,
            "events": [
              "messages",
              "connection",
              "groups",
              "chats"
            ],
            "excludeMessages": [
              "wasSentByApi",
              "isGroupNo"
            ],
            "addUrlEvents": true
          }
        }
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Webhook global configurado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/Webhook"
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Invalid payload",
              "description": "`Invalid payload`."
            }
          }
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
  "500": {
    "description": "Erro interno do servidor",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to save global webhook to database"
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
