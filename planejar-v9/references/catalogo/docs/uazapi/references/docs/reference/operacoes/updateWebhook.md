<!-- source: https://docs.uazapi.com/reference/updateWebhook.md -->

# Configurar Webhook da Instância

POST /webhook

Gerencia a configuração de webhooks para receber eventos em tempo real da instância.
Permite gerenciar múltiplos webhooks por instância através do campo ID e action.

### 🚀 Modo Simples (Recomendado)

**Uso mais fácil - sem complexidade de IDs**:
- Não inclua `action` nem `id` no payload
- Gerencia automaticamente um único webhook por instância
- Cria novo ou atualiza o existente automaticamente
- **Recomendado**: Sempre use `"excludeMessages": ["wasSentByApi"]` para evitar loops
- **Exemplo**: `{"url": "https://meusite.com/webhook", "events": ["messages"], "excludeMessages": ["wasSentByApi"]}`

### 🧪 Sites para Testes (ordenados por qualidade)

**Para testar webhooks durante desenvolvimento**:
1. **https://webhook.cool/** - ⭐ Melhor opção (sem rate limit, interface limpa)
2. **https://rbaskets.in/** - ⭐ Boa alternativa (confiável, baixo rate limit)
3. **https://webhook.site/** - ⚠️ Evitar se possível (rate limit agressivo)

### ⚙️ Modo Avançado (Para múltiplos webhooks)

**Para usuários que precisam de múltiplos webhooks por instância**:

💡 **Dica**: Mesmo precisando de múltiplos webhooks, considere usar `addUrlEvents` no modo simples.
Um único webhook pode receber diferentes tipos de eventos em URLs específicas 
(ex: `/webhook/message`, `/webhook/connection`), eliminando a necessidade de múltiplos webhooks.

1. **Criar Novo Webhook**:
   - Use `action: "add"`
   - Não inclua `id` no payload
   - O sistema gera ID automaticamente

2. **Atualizar Webhook Existente**:
   - Use `action: "update"`
   - Inclua o `id` do webhook no payload
   - Todos os campos serão atualizados

3. **Remover Webhook**:
   - Use `action: "delete"`
   - Inclua apenas o `id` do webhook
   - Outros campos são ignorados



### Eventos Disponíveis
- `connection`: Alterações no estado da conexão
- `history`: Recebimento de histórico de mensagens
- `messages`: Novas mensagens recebidas
- `messages_update`: Atualizações em mensagens existentes
- `newsletter_messages`: Novos posts/mensagens de canais do WhatsApp
  Para views e reactions de canais, use a rota `/newsletter/messages`.
  Só chega a quem o inclui pelo nome em `events`; lista vazia ou `All` não o incluem.
- `status_posts`: Publicações de Status dos contatos (`status@broadcast`) e de
  Status de grupo (`chatid` do grupo, `isGroup: true`), recebidas ou enviadas.
  Só chega a quem o inclui pelo nome em `events`; lista vazia ou `All` não o incluem.
- `call`: Eventos de chamadas VoIP
- `contacts`: Atualizações na agenda de contatos
- `presence`: Alterações no status de presença
- `groups`: Modificações em grupos
- `labels`: Gerenciamento de etiquetas
- `chats`: Eventos de conversas
- `chat_labels`: Alterações em etiquetas de conversas
- `sender`: Atualizações de campanhas, quando inicia, e quando completa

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

💡 **Prevenção de Loops**: Se você tem automações que enviam mensagens via API, sempre inclua `"excludeMessages": ["wasSentByApi"]` no seu webhook. Caso prefira receber esses eventos, certifique-se de que sua automação detecta mensagens enviadas pela própria API para não criar loops infinitos.

**Ações Suportadas**:
- `add`: Registrar novo webhook
- `delete`: Remover webhook existente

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
- Salvar o webhook (qualquer `POST` que não seja `delete`) zera o estado de falha e a `health`. Um webhook que o servidor desativou (24 horas sem entrega boa e pelo menos 10 falhas) volta a entregar salvando de novo com `enabled: true`.
- Veja a saúde em [GET /webhook](/endpoint/get/webhook), as mensagens que falharam em [GET /webhook/errors](/endpoint/get/webhook~errors).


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

## Corpo da requisição

```json
{
  "required": true,
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "properties": {
          "id": {
            "type": "string",
            "description": "ID único do webhook (necessário para update/delete)",
            "example": "123e4567-e89b-12d3-a456-426614174000"
          },
          "enabled": {
            "type": "boolean",
            "description": "Habilita/desabilita o webhook",
            "example": true
          },
          "url": {
            "type": "string",
            "description": "URL para receber os eventos",
            "example": "https://example.com/webhook"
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
            }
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
            }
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
          },
          "action": {
            "type": "string",
            "description": "Ação a ser executada:\n- add: criar novo webhook\n- update: atualizar webhook existente (requer id)\n- delete: remover webhook (requer apenas id)\nSe não informado, opera no modo simples (único webhook)\n",
            "enum": [
              "add",
              "update",
              "delete"
            ]
          }
        },
        "required": [
          "url"
        ]
      },
      "examples": {
        "modo_simples": {
          "summary": "Exemplo Modo Simples (Recomendado)",
          "description": "Configuração básica sem complexidade",
          "value": {
            "enabled": true,
            "url": "https://webhook.cool/example",
            "events": [
              "messages",
              "newsletter_messages",
              "connection"
            ],
            "excludeMessages": [
              "wasSentByApi"
            ]
          }
        },
        "modo_avancado_criar": {
          "summary": "Modo Avançado - Criar Webhook",
          "description": "Criar novo webhook com ID automático",
          "value": {
            "action": "add",
            "enabled": true,
            "url": "https://api.exemplo.com/webhook",
            "events": [
              "messages",
              "groups"
            ],
            "excludeMessages": [
              "wasSentByApi"
            ]
          }
        },
        "modo_simples_com_urls": {
          "summary": "Modo Simples com URLs Dinâmicas",
          "description": "Alternativa ao modo avançado usando addUrlEvents",
          "value": {
            "enabled": true,
            "url": "https://webhook.cool/api",
            "events": [
              "messages",
              "connection",
              "groups"
            ],
            "excludeMessages": [
              "wasSentByApi"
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
    "description": "Webhook configurado ou atualizado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/Webhook"
          }
        }
      }
    }
  },
  "400": {
    "description": "Requisição inválida",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Invalid action",
              "description": "`Invalid action` (ação desconhecida), `Webhook ID is required for update`, `for delete` ou `An instance can have at most 5 webhooks`."
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou não fornecido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "missing token"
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
              "example": "Could not save webhook"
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
