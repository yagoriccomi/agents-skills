<!-- source: https://docs.uazapi.com/reference/editCommunityGroups.md -->

# Gerenciar grupos em uma comunidade

POST /community/editgroups

Adiciona ou remove grupos de uma comunidade do WhatsApp. Apenas administradores da comunidade podem executar estas operações.

## Funcionalidades
- Adicionar múltiplos grupos simultaneamente a uma comunidade
- Remover grupos de uma comunidade existente
- Suporta operações em lote

## Limitações
- Os grupos devem existir previamente
- A comunidade deve existir e o usuário deve ser administrador
- Grupos já vinculados não podem ser adicionados novamente
- Grupos não vinculados não podem ser removidos

## Ações Disponíveis
- `add`: Adiciona os grupos especificados à comunidade
- `remove`: Remove os grupos especificados da comunidade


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
          "community",
          "action",
          "groupjids"
        ],
        "properties": {
          "community": {
            "type": "string",
            "description": "JID (identificador único) da comunidade",
            "example": "120363153742561022@g.us"
          },
          "action": {
            "type": "string",
            "enum": [
              "add",
              "remove"
            ],
            "description": "Tipo de operação a ser realizada:\n* add - Adiciona grupos à comunidade\n* remove - Remove grupos da comunidade\n"
          },
          "groupjids": {
            "type": "array",
            "items": {
              "type": "string",
              "pattern": "^[0-9]+@g.us$"
            },
            "minItems": 1,
            "description": "Lista de JIDs dos grupos para adicionar ou remover",
            "example": [
              "120363324255083289@g.us",
              "120363308883996631@g.us"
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
    "description": "Operação realizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "message": {
              "type": "string",
              "example": "community updated"
            },
            "success": {
              "type": "array",
              "items": {
                "type": "string"
              },
              "description": "Lista de JIDs dos grupos processados com sucesso"
            },
            "failed": {
              "type": "array",
              "items": {
                "type": "string"
              },
              "description": "Lista de JIDs dos grupos que falharam no processamento"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Requisição inválida"
  },
  "401": {
    "description": "Não autorizado"
  },
  "403": {
    "description": "Usuário não é administrador da comunidade"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
