<!-- source: https://docs.uazapi.com/reference/listContacts.md -->

# Listar todos os contatos com paginacao

POST /contacts/list

Retorna uma lista paginada de contatos da conta do WhatsApp atualmente conectada.
Use este endpoint (POST) para controlar `limit` e `offset` via corpo da requisicao.
O campo `contactScope` permite escolher entre contatos da agenda, fora da agenda ou todos os contatos conhecidos.
A rota GET `/contacts` continua disponivel para quem prefere a lista completa sem paginacao.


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
          "limit": {
            "type": "integer",
            "description": "Quantidade maxima de resultados por pagina (padrao 100, maximo 1000)",
            "default": 100,
            "minimum": 1,
            "maximum": 1000
          },
          "offset": {
            "type": "integer",
            "description": "Deslocamento base zero para paginacao",
            "default": 0
          },
          "contactScope": {
            "type": "string",
            "description": "Define se a busca retorna apenas contatos da agenda, apenas fora da agenda ou todos os contatos conhecidos.",
            "enum": [
              "address_book",
              "outside_address_book",
              "all"
            ],
            "default": "address_book"
          }
        }
      },
      "example": {
        "limit": 100,
        "offset": 0,
        "contactScope": "address_book"
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Lista de contatos recuperada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "contacts": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "jid": {
                    "type": "string",
                    "description": "ID unico do contato no WhatsApp (formato: numero@s.whatsapp.net)",
                    "example": "5511999999999@s.whatsapp.net"
                  },
                  "contact_name": {
                    "type": "string",
                    "description": "Nome completo do contato (quando salvo)",
                    "example": "Joao Silva"
                  },
                  "contact_FirstName": {
                    "type": "string",
                    "description": "Primeiro nome do contato",
                    "example": "Joao"
                  }
                }
              }
            },
            "totalDeviceContacts": {
              "type": "integer",
              "description": "Total bruto de contatos no dispositivo"
            },
            "pagination": {
              "type": "object",
              "properties": {
                "totalRecords": {
                  "type": "integer",
                  "description": "Total de contatos apos filtragem"
                },
                "limit": {
                  "type": "integer",
                  "description": "Limite aplicado na pagina atual"
                },
                "offset": {
                  "type": "integer",
                  "description": "Offset efetivamente usado na pagina atual"
                },
                "hasMore": {
                  "type": "boolean",
                  "description": "Há mais registros depois desta página."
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
  "401": {
    "description": "Token nao fornecido ou invalido",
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
  "500": {
    "description": "Erro interno do servidor ao recuperar contatos",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem detalhando o erro encontrado"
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
