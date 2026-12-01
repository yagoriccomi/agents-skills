<!-- source: https://docs.uazapi.com/reference/getNewsletterMessages.md -->

# Buscar mensagens de um canal

POST /newsletter/messages

Busca diretamente no WhatsApp os posts/mensagens de um canal (newsletter).

Esta rota não depende de mensagens salvas localmente e é útil para:
- carregar o histórico recente de posts de um canal
- paginar mensagens anteriores usando `beforeid`
- consumir conteúdo de newsletters sem persistência em banco

Identificação do canal:
- envie `id` com o identificador numérico do canal; a API normaliza para `@newsletter`
- ou envie `jid` completo no formato `1234567890@newsletter`

Observações:
- `count` controla quantos posts retornar
- use preferencialmente `beforeid`
- `beforeid` pagina para trás a partir de um `serverid`
- o retorno vem no campo `response`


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
          "jid"
        ],
        "properties": {
          "jid": {
            "type": "string",
            "description": "JID do canal. Aceita o formato completo `120363123456789012@newsletter` ou apenas o identificador numérico.",
            "example": "120363123456789012@newsletter"
          },
          "count": {
            "type": "integer",
            "minimum": 1,
            "description": "Quantidade de mensagens/posts a buscar.",
            "example": 20
          },
          "beforeid": {
            "type": "integer",
            "minimum": 1,
            "description": "Retorna mensagens anteriores ao `serverid` informado.\nUse para paginação retroativa.\n",
            "example": 12345
          }
        }
      },
      "examples": {
        "basico": {
          "summary": "Buscar últimos posts do canal",
          "value": {
            "jid": "120363123456789012@newsletter",
            "count": 20
          }
        },
        "paginacao": {
          "summary": "Buscar posts anteriores a um server id",
          "value": {
            "jid": "120363123456789012@newsletter",
            "count": 20,
            "beforeid": 12345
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
    "description": "Mensagens do canal recuperadas com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "response"
          ],
          "properties": {
            "response": {
              "type": "array",
              "description": "Lista de mensagens/posts do canal retornados diretamente pelo WhatsApp.",
              "items": {
                "type": "object",
                "properties": {
                  "serverid": {
                    "type": "integer",
                    "description": "Identificador sequencial do post no canal.",
                    "example": 12345
                  },
                  "messageid": {
                    "type": "string",
                    "description": "ID lógico da mensagem.",
                    "example": "3EB0B4302B3A8A52F7A1"
                  },
                  "type": {
                    "type": "string",
                    "description": "Tipo da mensagem do canal.",
                    "example": "text"
                  },
                  "timestamp": {
                    "type": "string",
                    "format": "date-time",
                    "description": "Momento em que o post foi publicado."
                  },
                  "viewsCount": {
                    "type": "integer",
                    "description": "Quantidade de visualizações conhecida no momento da consulta.",
                    "example": 1200
                  },
                  "reactionCounts": {
                    "type": "object",
                    "additionalProperties": {
                      "type": "integer"
                    },
                    "description": "Mapa de emoji para quantidade de reações.",
                    "example": {
                      "👍": 22,
                      "🔥": 7
                    }
                  },
                  "message": {
                    "type": "object",
                    "description": "Conteúdo bruto da mensagem retornado pelo WhatsApp quando disponível.",
                    "additionalProperties": true
                  }
                }
              }
            }
          }
        },
        "examples": {
          "sucesso": {
            "value": {
              "response": [
                {
                  "messageid": "3EB0B4302B3A8A52F7A1",
                  "serverid": 12345,
                  "type": "text",
                  "timestamp": "2026-03-24T18:20:00Z",
                  "viewsCount": 1200,
                  "reactionCounts": {
                    "👍": 22,
                    "🔥": 7
                  },
                  "message": {
                    "conversation": "Post do canal"
                  }
                }
              ]
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido ou JID do canal inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "invalid newsletter jid"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Instância não autenticada ou cliente não encontrado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "client not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno ao consultar mensagens do canal no WhatsApp",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "connection closed"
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
