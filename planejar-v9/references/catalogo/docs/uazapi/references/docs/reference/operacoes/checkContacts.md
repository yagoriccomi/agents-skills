<!-- source: https://docs.uazapi.com/reference/checkContacts.md -->

# Retorna lista de contatos do WhatsApp

GET /contacts

Retorna a lista de contatos do WhatsApp conforme o filtro informado em `contactScope`.

O endpoint realiza:
- Busca todos os contatos armazenados
- Filtra para contatos da agenda, fora da agenda ou todos
- Usa `address_book` como padrao quando `contactScope` nao for informado
- Retorna dados formatados incluindo JID e informações de nome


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

## Parâmetros

```json
[
  {
    "in": "query",
    "name": "contactScope",
    "required": false,
    "schema": {
      "type": "string",
      "enum": [
        "address_book",
        "outside_address_book",
        "all"
      ],
      "default": "address_book"
    },
    "description": "Define se a busca retorna apenas contatos da agenda, apenas fora da agenda ou todos os contatos conhecidos."
  }
]
```

## Respostas

```json
{
  "200": {
    "description": "Lista de contatos retornada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "jid": {
                "type": "string",
                "description": "ID único do contato no WhatsApp (formato: número@s.whatsapp.net)",
                "example": "5511999999999@s.whatsapp.net"
              },
              "contact_name": {
                "type": "string",
                "description": "Nome completo do contato",
                "example": "Contato Exemplo"
              },
              "contact_FirstName": {
                "type": "string",
                "description": "Primeiro nome do contato",
                "example": "Contato"
              }
            },
            "example": {
              "jid": "5511999999999@s.whatsapp.net",
              "contact_name": "Contato Exemplo",
              "contact_FirstName": "Contato"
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
              "example": "Internal server error"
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
