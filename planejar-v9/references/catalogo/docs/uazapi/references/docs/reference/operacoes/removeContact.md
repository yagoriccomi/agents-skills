<!-- source: https://docs.uazapi.com/reference/removeContact.md -->

# Remove um contato da agenda

POST /contact/remove

Remove um contato da agenda do celular.

O endpoint realiza:
- Remove o contato da agenda usando o WhatsApp AppState
- Atualiza a lista de contatos sincronizada
- Retorna confirmação da remoção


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
          "number"
        ],
        "properties": {
          "number": {
            "type": "string",
            "description": "Número de telefone no formato internacional com código do país obrigatório. \nPara Brasil, deve começar com 55. Aceita variações com/sem símbolo +, \ncom/sem parênteses, com/sem hífen e com/sem espaços. Também aceita formato \nJID do WhatsApp (@s.whatsapp.net). Não aceita contatos comerciais (@lid) \nnem grupos (@g.us).\n",
            "examples": [
              "+55 (21) 99999-9999",
              "+55 21 99999-9999",
              "+55 21 999999999",
              "+5521999999999",
              "5521999999999",
              "5521999999999@s.whatsapp.net"
            ]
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
    "description": "Contato removido com sucesso",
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
              "example": "Contato removido com sucesso"
            },
            "removed_contact": {
              "type": "object",
              "properties": {
                "jid": {
                  "type": "string",
                  "description": "ID único do contato no WhatsApp (formato: número@s.whatsapp.net)",
                  "example": "5511999999999@s.whatsapp.net"
                },
                "phone": {
                  "type": "string",
                  "description": "Número de telefone removido",
                  "example": "5511999999999"
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados inválidos na requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Número inválido"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Sem sessão ativa",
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
    "description": "Contato não encontrado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Contato não encontrado na agenda"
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
              "example": "Erro ao remover contato"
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
