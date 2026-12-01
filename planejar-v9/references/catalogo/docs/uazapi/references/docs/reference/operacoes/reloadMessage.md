<!-- source: https://docs.uazapi.com/reference/reloadMessage.md -->

# Recuperar mensagem que não abriu

POST /message/reload

Pede ao celular conectado uma nova cópia de uma mensagem que chegou sem abrir.

Quando uma mensagem chega e não pode ser aberta, a API já pede uma cópia ao celular automaticamente. Se a cópia não vier, a mensagem fica salva com `messageType: "error"` no `/message/find`, sem o conteúdo original. Vale também para Status de contatos (`chatid: status@broadcast`). Use esta rota para tentar de novo, por exemplo depois de abrir o WhatsApp no celular.

Regras:
- envie o `id` que o `/message/find` devolve ou o `messageid`
- a mensagem precisa estar salva na instância; se não estiver, a resposta é `404`
- ligações (`messageType: call`) não podem ser pedidas

Resultado:
- a resposta só confirma que o pedido foi enviado ao celular
- se o celular tiver a mensagem, ela chega depois como uma mensagem nova: webhook/SSE `messages` (`status_posts` para Status), e a linha do `/message/find` passa a ter o conteúdo, com o mesmo `messageid`
- se a cópia não chegar, nada muda e não há aviso de falha
- **Importante:** a recuperação pode só acontecer depois de abrir o WhatsApp no celular ou deixá-lo ativo em segundo plano

Só mensagens que não abriram são recuperadas. Para uma mensagem já salva normalmente, a cópia que o celular reenvia é descartada como repetida, sem webhook nem alteração. Logo depois de conectar, enquanto o histórico inicial ainda está sendo processado, essa cópia pode chegar de novo como mensagem nova. Para buscar mensagens antigas que ainda não estão salvas, use `POST /message/history-sync`.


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
            "description": "ID da mensagem como o `/message/find` devolve (campo `id`).",
            "example": "5511988887777:3EB01234567890ABCDEF"
          },
          "messageid": {
            "type": "string",
            "description": "ID da mensagem no WhatsApp (campo `messageid`). Alternativa ao `id`.",
            "example": "3EB01234567890ABCDEF"
          }
        }
      },
      "examples": {
        "por_id": {
          "summary": "Pelo id do /message/find",
          "value": {
            "id": "5511988887777:3EB01234567890ABCDEF"
          }
        },
        "por_messageid": {
          "summary": "Pelo messageid",
          "value": {
            "messageid": "3EB01234567890ABCDEF"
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
    "description": "Pedido enviado ao celular. A mensagem, se o celular a tiver, chega depois por webhook/SSE.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "message": {
              "type": "string",
              "example": "Message reload request sent. The message will be received if available."
            },
            "details": {
              "type": "object",
              "properties": {
                "id": {
                  "type": "string",
                  "description": "ID da mensagem, como no `/message/find`.",
                  "example": "5511988887777:3EB01234567890ABCDEF"
                },
                "messageid": {
                  "type": "string",
                  "description": "ID da mensagem no WhatsApp.",
                  "example": "3EB01234567890ABCDEF"
                },
                "chat_jid": {
                  "type": "string",
                  "description": "Chat da mensagem.",
                  "example": "5511999999999@s.whatsapp.net"
                },
                "sender_jid": {
                  "type": "string",
                  "description": "Autor da mensagem.",
                  "example": "5511999999999@s.whatsapp.net"
                },
                "fromMe": {
                  "type": "boolean",
                  "description": "A mensagem foi enviada pela conta conectada.",
                  "example": false
                },
                "candidate_count": {
                  "type": "integer",
                  "description": "Quantidade de endereços para os quais o pedido foi tentado (pelo número e pelo LID, quando os dois são conhecidos). A resposta é `200` se ao menos um pedido saiu.",
                  "example": 2
                },
                "candidates": {
                  "type": "array",
                  "description": "Endereços usados em cada pedido.",
                  "items": {
                    "type": "object",
                    "properties": {
                      "chat_jid": {
                        "type": "string"
                      },
                      "sender_jid": {
                        "type": "string"
                      },
                      "strategy": {
                        "type": "string",
                        "enum": [
                          "raw",
                          "alt_lid",
                          "alt_pn"
                        ],
                        "description": "`raw`: endereço salvo na mensagem; `alt_lid` e `alt_pn`: o mesmo contato pelo LID ou pelo número."
                      }
                    }
                  }
                }
              }
            }
          }
        },
        "examples": {
          "enviado": {
            "summary": "Pedido enviado",
            "value": {
              "success": true,
              "message": "Message reload request sent. The message will be received if available.",
              "details": {
                "id": "5511988887777:3EB01234567890ABCDEF",
                "messageid": "3EB01234567890ABCDEF",
                "chat_jid": "5511999999999@s.whatsapp.net",
                "sender_jid": "5511999999999@s.whatsapp.net",
                "fromMe": false,
                "candidate_count": 2,
                "candidates": [
                  {
                    "chat_jid": "5511999999999@s.whatsapp.net",
                    "sender_jid": "5511999999999@s.whatsapp.net",
                    "strategy": "raw"
                  },
                  {
                    "chat_jid": "123456789012345@lid",
                    "sender_jid": "123456789012345@lid",
                    "strategy": "alt_lid"
                  }
                ]
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Sem `id` e sem `messageid`, ou a mensagem não pode ser pedida (ligação, ou mensagem de grupo sem autor salvo).",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "id or messageid is required"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "A mensagem não está salva na instância. Para mensagens antigas, use antes `POST /message/history-sync`.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "message not found in local history; use reload history to fetch older messages first"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Nenhum pedido pôde ser enviado ao celular.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to request message: no active session"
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
