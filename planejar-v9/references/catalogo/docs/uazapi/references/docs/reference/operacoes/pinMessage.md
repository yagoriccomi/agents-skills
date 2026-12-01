<!-- source: https://docs.uazapi.com/reference/pinMessage.md -->

# Fixa ou desafixa uma mensagem

POST /message/pin

Fixa ou desafixa uma mensagem específica usando a funcionalidade nativa do WhatsApp.

Use esta operação para destacar uma mensagem importante em uma conversa
individual ou grupo. A resposta registra a ação e ela também aparece nos
eventos configurados.

**Importante**:
- O ID pode ser fornecido no formato completo retornado pela API ou apenas como `messageid`
- Em conversas `1:1`, a ação é suportada normalmente
- Em grupos, a permissão depende da configuração do WhatsApp do grupo (`apenas admins` ou `qualquer membro`)
- Em grupos, a permissão final depende das configurações do próprio grupo
- Newsletters/canais não são suportados neste endpoint
- Se `pin` não for enviado, o valor padrão é `true`
- Ao fixar mensagem, `duration` aceita dias (`1`, `7` ou `30`)
- Se `duration` não for enviado ou vier com qualquer outro valor, a API usa `30` dias
- Ao desafixar (`pin: false`), `duration` é ignorado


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
        "required": [
          "id"
        ],
        "properties": {
          "id": {
            "type": "string",
            "description": "ID completo retornado pela API ou apenas o `messageid`",
            "example": "3A12345678901234567890123456789012"
          },
          "pin": {
            "type": "boolean",
            "default": true,
            "description": "Define se a mensagem deve ser fixada (`true`) ou desafixada (`false`)",
            "example": true
          },
          "duration": {
            "type": "integer",
            "default": 30,
            "description": "Duração do pin em dias. Valores aceitos: `1`, `7` ou `30`. Qualquer outro valor cai para `30`.",
            "example": 7
          }
        }
      },
      "examples": {
        "pinMessage": {
          "summary": "Fixar mensagem",
          "value": {
            "id": "3A12345678901234567890123456789012",
            "pin": true,
            "duration": 7
          }
        },
        "pinMessageFallback30Days": {
          "summary": "Fixar mensagem com fallback para 30 dias",
          "value": {
            "id": "3A12345678901234567890123456789012",
            "pin": true,
            "duration": 99
          }
        },
        "unpinMessage": {
          "summary": "Desafixar mensagem",
          "value": {
            "id": "3A12345678901234567890123456789012",
            "pin": false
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
    "description": "Ação de fixar/desafixar mensagem enviada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "id": {
              "type": "string",
              "description": "ID único da mensagem gerada para o evento de pin/unpin",
              "example": "5511999999999:3A12345678901234567890123456789012"
            },
            "messageid": {
              "type": "string",
              "description": "ID da mensagem do evento no WhatsApp",
              "example": "3A12345678901234567890123456789012"
            },
            "chatid": {
              "type": "string",
              "description": "Chat onde a ação ocorreu",
              "example": "120363123456789012@g.us"
            },
            "sender": {
              "type": "string",
              "description": "JID do remetente da ação",
              "example": "5511999999999@s.whatsapp.net"
            },
            "senderName": {
              "type": "string",
              "description": "Nome do perfil da instância",
              "example": "Minha Instância"
            },
            "isGroup": {
              "type": "boolean",
              "description": "Indica se o chat é um grupo",
              "example": true
            },
            "fromMe": {
              "type": "boolean",
              "description": "Indica se a ação foi enviada pela própria instância",
              "example": true
            },
            "content": {
              "type": "object",
              "description": "Payload interno de `PinInChatMessage`"
            },
            "messageType": {
              "type": "string",
              "description": "Tipo da mensagem retornada",
              "example": "PinInChatMessage"
            },
            "source": {
              "type": "string",
              "description": "Origem estimada da mensagem",
              "example": "web"
            },
            "messageTimestamp": {
              "type": "integer",
              "description": "Timestamp da mensagem em milissegundos",
              "example": 1704067200000
            },
            "status": {
              "type": "string",
              "description": "Status atual da ação",
              "example": "Pending"
            },
            "text": {
              "type": "string",
              "description": "Texto amigável derivado da ação",
              "example": "Mensagem fixada"
            },
            "quoted": {
              "type": "string",
              "description": "ID da mensagem citada, quando aplicável",
              "example": ""
            },
            "edited": {
              "type": "string",
              "description": "ID da mensagem editada, quando aplicável",
              "example": ""
            },
            "reaction": {
              "type": "string",
              "description": "Emoji de reação, quando aplicável",
              "example": ""
            },
            "convertOptions": {
              "type": "string",
              "description": "Opções convertidas para mensagens interativas, quando aplicável",
              "example": ""
            },
            "owner": {
              "type": "string",
              "description": "Proprietário da instância",
              "example": "5511999999999"
            },
            "targetMessageID": {
              "type": "string",
              "description": "ID da mensagem alvo que foi fixada ou desafixada",
              "example": "3EB0538DA65A59F6D8A251"
            },
            "pinned": {
              "type": "boolean",
              "description": "Estado final solicitado para a mensagem alvo",
              "example": true
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados inválidos na requisição ou operação não suportada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "message pinning is not supported for newsletters"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Sem sessão ativa ou token inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "No session"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Mensagem não encontrada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Message not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ou erro retornado pelo WhatsApp",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "error pinning message: ..."
            }
          }
        }
      }
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
