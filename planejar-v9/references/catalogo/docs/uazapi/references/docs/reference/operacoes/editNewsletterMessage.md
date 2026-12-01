<!-- source: https://docs.uazapi.com/reference/editNewsletterMessage.md -->

# Editar mensagem recente de um canal

POST /newsletter/messages/edit

Edita o conteúdo de um post recente de newsletter diretamente no WhatsApp.

Esta rota:
- nao depende de mensagens salvas localmente
- busca a mensagem recente diretamente no canal do WhatsApp
- localiza o post por `messageid` ou `serverid`
- edita apenas tipos suportados (`text`, `image`, `video`, `document`)

Observações:
- use `jid` para identificar o canal
- envie ao menos um entre `messageid` e `serverid`
- envie `text` ou `caption` com o novo conteúdo/legenda
- para posts de mídia, `mediahandle` pode informar o handle já conhecido
- `count` e `maxpages` controlam a janela de busca no canal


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
          "messageid": {
            "type": "string",
            "description": "ID lógico da mensagem no canal.",
            "example": "3EB0B4302B3A8A52F7A1"
          },
          "serverid": {
            "type": "integer",
            "minimum": 1,
            "description": "Identificador sequencial do post no canal.",
            "example": 12345
          },
          "text": {
            "type": "string",
            "description": "Novo texto ou nova legenda do post.",
            "example": "Post atualizado"
          },
          "caption": {
            "type": "string",
            "description": "Alias de `text` para atualizar a legenda de posts de mídia.",
            "example": "Nova legenda"
          },
          "mediahandle": {
            "type": "string",
            "description": "Handle de mídia já conhecido, usado quando a edição precisa preservar a mídia do post."
          },
          "count": {
            "type": "integer",
            "minimum": 1,
            "description": "Quantidade de mensagens buscadas por página ao localizar o post.",
            "example": 100
          },
          "maxpages": {
            "type": "integer",
            "minimum": 1,
            "description": "Quantidade máxima de páginas buscadas ao localizar o post.",
            "example": 5
          }
        }
      },
      "examples": {
        "por_message_id": {
          "summary": "Editar usando o ID lógico da mensagem",
          "value": {
            "jid": "120363123456789012@newsletter",
            "messageid": "3EB0B4302B3A8A52F7A1",
            "text": "Post atualizado"
          }
        },
        "por_server_id": {
          "summary": "Editar usando o server id do post",
          "value": {
            "jid": "120363123456789012@newsletter",
            "serverid": 12345,
            "text": "Nova legenda do post"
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
    "description": "Mensagem do canal editada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "response"
          ],
          "properties": {
            "response": {
              "type": "object",
              "properties": {
                "jid": {
                  "type": "string",
                  "example": "120363123456789012@newsletter"
                },
                "targetmessageid": {
                  "type": "string",
                  "description": "ID lógico do post editado.",
                  "example": "3EB0B4302B3A8A52F7A1"
                },
                "targetserverid": {
                  "type": "integer",
                  "description": "Identificador sequencial do post editado.",
                  "example": 12345
                },
                "messageid": {
                  "type": "string",
                  "description": "ID da operação de edição enviada ao WhatsApp.",
                  "example": "3EB01234567890ABCDEF"
                },
                "serverid": {
                  "type": "integer",
                  "description": "Server id retornado pela operação de edição.",
                  "example": 12346
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido, mensagem não editável, mensagem alvo não identificada ou canal inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "text or caption is required"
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
  "404": {
    "description": "Mensagem do canal não encontrada na janela recente consultada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "newsletter message not found in recent history"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno ao consultar ou editar a mensagem do canal",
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
