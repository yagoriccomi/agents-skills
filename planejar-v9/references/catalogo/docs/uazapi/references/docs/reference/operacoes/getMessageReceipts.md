<!-- source: https://docs.uazapi.com/reference/getMessageReceipts.md -->

# Status da mensagem em grupo

POST /message/status

Mostra quem recebeu e quem leu uma mensagem que você enviou num grupo: primeiro um resumo com os totais, depois a lista de cada participante. `source` diz de onde veio a resposta.

- `source: "memory"`: depois que esta rota é usada para um grupo, a API passa a acompanhar em memória as confirmações dos grupos da instância, até 24 horas depois da última consulta. Respondem daí, na hora e sem depender do celular, as mensagens enviadas a partir de então e as que o celular já respondeu, com as confirmações que chegaram depois somadas. Cada mensagem fica até 24 horas na memória; em instâncias com muito envio para grupos, as mais antigas saem antes.
- `source: "phone"`: a primeira consulta de uma mensagem enviada antes disso, ou de qualquer mensagem depois de um reinício do servidor, pergunta ao celular da conta. O celular precisa estar ligado e com internet. Com o WhatsApp aberto, a resposta vem em cerca de 1 segundo; com o celular parado (um iPhone em segundo plano, por exemplo), ela pode não vir. Sem resposta em 40 segundos, a rota retorna `504`. A lista é a que o celular guarda: logo depois de ficar sem internet, ele pode responder antes de receber as confirmações que chegaram nesse meio-tempo.
- `summary`: quantos participantes receberam (`delivered`) e leram (`read`). Quem leu também conta como recebido, e quem ouviu um áudio ou vídeo conta como lido.
- `receipts`: um item por participante e estado, em ordem de horário e em páginas, como nas outras listas da API: para a próxima, envie o `pagination.nextOffset` em `offset` enquanto `pagination.hasMore` for `true`. O resumo vem em todas.
- Quem leu pode vir sem o item `Delivered`, quando o celular não guardou a hora da entrega.
- `state` filtra a lista por estado: `Delivered`, `Read` ou `Played`. O resumo continua com os totais da mensagem.
- `id` aceita o ID completo ou o curto da mensagem, que precisa estar no histórico da instância.
- A API não grava as confirmações em banco. Para acompanhá-las ao vivo, use o webhook `messages_update` com `type: "GroupReceipts"`.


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
            "description": "ID da mensagem (completo ou curto).",
            "example": "3EB0538DA65A59F6D8A251"
          },
          "state": {
            "type": "string",
            "enum": [
              "Delivered",
              "Read",
              "Played"
            ],
            "description": "Só as confirmações deste estado. Sem ele, todas."
          },
          "limit": {
            "type": "integer",
            "minimum": 1,
            "maximum": 500,
            "default": 100,
            "description": "Itens por página. Acima de 500 usa 500."
          },
          "offset": {
            "type": "integer",
            "minimum": 0,
            "default": 0,
            "description": "Deslocamento base zero; use o `pagination.nextOffset` da página anterior."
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
    "description": "Resumo e página de confirmações, em ordem de horário.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "source",
            "summary",
            "receipts",
            "pagination"
          ],
          "properties": {
            "source": {
              "type": "string",
              "enum": [
                "memory",
                "phone"
              ],
              "description": "De onde veio a resposta: `memory` (confirmações que a API acompanhou, somadas à resposta anterior do celular quando houve) ou `phone` (o celular da conta, nesta consulta)."
            },
            "summary": {
              "type": "object",
              "description": "Totais de participantes; o mesmo em todas as páginas.",
              "required": [
                "delivered",
                "read"
              ],
              "properties": {
                "delivered": {
                  "type": "integer",
                  "format": "int64",
                  "description": "Participantes que receberam, incluindo quem leu ou ouviu."
                },
                "read": {
                  "type": "integer",
                  "format": "int64",
                  "description": "Participantes que leram, incluindo quem ouviu um áudio ou vídeo."
                }
              }
            },
            "receipts": {
              "type": "array",
              "items": {
                "type": "object",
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
                    "description": "Quem confirmou: o número quando conhecido; senão, o LID."
                  },
                  "participant_pn": {
                    "type": [
                      "string",
                      "null"
                    ]
                  },
                  "participant_lid": {
                    "type": [
                      "string",
                      "null"
                    ]
                  },
                  "state": {
                    "type": "string",
                    "enum": [
                      "Delivered",
                      "Read",
                      "Played"
                    ]
                  },
                  "timestamp": {
                    "type": "integer",
                    "format": "int64",
                    "description": "Segundos Unix dessa confirmação, como o celular guardou."
                  }
                }
              }
            },
            "pagination": {
              "type": "object",
              "required": [
                "totalRecords",
                "limit",
                "offset",
                "hasMore",
                "nextOffset"
              ],
              "properties": {
                "totalRecords": {
                  "type": "integer",
                  "format": "int64",
                  "description": "Total de confirmações da mensagem."
                },
                "limit": {
                  "type": "integer",
                  "description": "Limite aplicado na página atual."
                },
                "offset": {
                  "type": "integer",
                  "description": "Offset retornado, limitado ao intervalo de zero até totalRecords."
                },
                "hasMore": {
                  "type": "boolean",
                  "description": "Há mais confirmações depois desta página."
                },
                "nextOffset": {
                  "type": "integer",
                  "description": "Offset da próxima página."
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido ou `id` ausente"
  },
  "401": {
    "description": "Token inválido ou ausente"
  },
  "404": {
    "description": "Mensagem fora do histórico da instância ou de outro número"
  },
  "500": {
    "description": "Erro ao buscar a mensagem"
  },
  "503": {
    "description": "Instância sem conexão, sem como perguntar ao celular"
  },
  "504": {
    "description": "O celular não respondeu em 40 segundos; ele precisa estar ligado e com internet"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
