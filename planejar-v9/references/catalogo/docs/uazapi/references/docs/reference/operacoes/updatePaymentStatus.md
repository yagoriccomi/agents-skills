<!-- source: https://docs.uazapi.com/reference/updatePaymentStatus.md -->

# Atualizar pagamento e pedido

POST /message/payment/status

Envia ao cliente uma atualização de um pedido originado por
`POST /send/request-payment`. No campo `id`, envie o `id` ou o
`messageid` retornado pela solicitação. `paid` é opcional: quando
omitido, somente o estado do pedido é enviado. `note` aparece na
atualização do pedido.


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
          "id",
          "status"
        ],
        "properties": {
          "id": {
            "type": "string",
            "description": "Aceita o `id` ou o `messageid` da solicitação de pagamento enviada."
          },
          "status": {
            "type": "string",
            "description": "Novo estado do pedido.",
            "enum": [
              "payment_requested",
              "preparing_to_ship",
              "shipped",
              "delivered",
              "completed",
              "canceled"
            ]
          },
          "paid": {
            "type": "boolean",
            "description": "`true` confirma o pagamento; `false` marca como pendente. Omitir para não alterar."
          },
          "note": {
            "type": "string",
            "maxLength": 500
          }
        }
      },
      "examples": {
        "por_messageid": {
          "summary": "Usar o messageid",
          "value": {
            "id": "3EB012345678",
            "status": "shipped",
            "paid": true,
            "note": "Seu pedido saiu para entrega."
          }
        },
        "por_id": {
          "summary": "Usar o id",
          "value": {
            "id": "5511999999999:3EB012345678",
            "status": "shipped"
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
    "description": "Atualização enviada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "referenceId",
            "orderStatus",
            "paymentChanged",
            "manual"
          ],
          "properties": {
            "status": {
              "type": "string",
              "description": "Estado da mensagem de atualização enviada (por exemplo, `Pending`)."
            },
            "referenceId": {
              "type": "string"
            },
            "orderStatus": {
              "type": "string",
              "description": "Estado do pedido aplicado; não confundir com o estado da mensagem em `status`."
            },
            "paymentChanged": {
              "type": "boolean"
            },
            "paymentStatusMessageID": {
              "type": "string",
              "description": "Presente quando `paid` foi informado."
            },
            "paid": {
              "type": "boolean",
              "description": "Presente quando `paid` foi informado."
            },
            "manual": {
              "type": "boolean"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Campos inválidos ou mensagem original incompatível"
  },
  "401": {
    "description": "Token inválido"
  },
  "404": {
    "description": "Solicitação original não encontrada"
  },
  "500": {
    "description": "Erro ao consultar a solicitação ou preparar a atualização"
  },
  "502": {
    "description": "Falha no envio. Confira o chat antes de tentar novamente; parte da atualização pode ter sido enviada.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string"
            },
            "partial": {
              "type": "boolean",
              "description": "`true` quando o pagamento foi atualizado, mas a mensagem do pedido não foi enviada."
            },
            "paymentStatusMessageID": {
              "type": "string",
              "description": "ID da atualização de pagamento já enviada, quando `partial=true`."
            }
          }
        }
      }
    }
  },
  "503": {
    "description": "WhatsApp desconectado"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
