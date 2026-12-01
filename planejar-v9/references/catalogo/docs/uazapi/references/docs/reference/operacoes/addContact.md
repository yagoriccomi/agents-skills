<!-- source: https://docs.uazapi.com/reference/addContact.md -->

# Adiciona um contato à agenda

POST /contact/add

Adiciona um novo contato à agenda do celular.

O endpoint realiza:
- Adiciona o contato à agenda usando o WhatsApp
- Usa o campo 'name' tanto para o nome completo quanto para o primeiro nome
- Salva as informações do contato na agenda do WhatsApp
- Retorna informações do contato adicionado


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
          "number",
          "name"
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
          },
          "name": {
            "type": "string",
            "description": "Nome completo do contato (será usado como primeiro nome e nome completo)",
            "example": "João Silva"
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
    "description": "Contato adicionado com sucesso",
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
              "example": "Contato adicionado com sucesso"
            },
            "contact": {
              "type": "object",
              "properties": {
                "jid": {
                  "type": "string",
                  "description": "ID único do contato no WhatsApp (formato: número@s.whatsapp.net)",
                  "example": "5511999999999@s.whatsapp.net"
                },
                "name": {
                  "type": "string",
                  "description": "Nome completo do contato",
                  "example": "João Silva"
                },
                "phone": {
                  "type": "string",
                  "description": "Número de telefone",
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
  "500": {
    "description": "Erro interno do servidor",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Erro ao adicionar contato"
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
