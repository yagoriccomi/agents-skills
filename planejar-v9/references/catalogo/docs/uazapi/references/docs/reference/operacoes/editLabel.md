<!-- source: https://docs.uazapi.com/reference/editLabel.md -->

# Criar, editar ou deletar etiqueta

POST /label/edit

Cria, edita ou deleta uma etiqueta da instância.

Regras de uso:
- Para editar uma etiqueta existente, envie o `labelid` real da etiqueta.
- Para criar uma nova etiqueta, envie `labelid: "new"` com `delete: false`.
  A API gera o próximo `labelid` numérico disponível para a instância.
- Para deletar uma etiqueta existente, envie o `labelid` real com `delete: true`.

Observações:
- A resposta de sucesso retorna `"Label created"` para criação e `"Label edited"` para edição.
- Para descobrir o `labelid` final criado, consulte `GET /labels` após a operação
  ou consuma o webhook/evento de labels da instância.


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
          "labelid": {
            "type": "string",
            "description": "ID da etiqueta.\n\nUse o ID real para editar/deletar uma etiqueta existente.\nUse `\"new\"` para criar uma nova etiqueta quando `delete` for `false`.\n",
            "example": "25"
          },
          "name": {
            "type": "string",
            "description": "Novo nome da etiqueta",
            "example": "responder editado"
          },
          "color": {
            "type": "integer",
            "description": "Código numérico da nova cor (0-19)",
            "minimum": 0,
            "maximum": 19,
            "example": 2
          },
          "delete": {
            "type": "boolean",
            "description": "Indica se a etiqueta deve ser deletada",
            "example": false
          }
        },
        "required": [
          "labelid"
        ]
      },
      "examples": {
        "criar_label": {
          "summary": "Criar nova etiqueta",
          "description": "Cria uma nova etiqueta usando o placeholder `labelid: \"new\"`.\n",
          "value": {
            "labelid": "new",
            "name": "responder editado",
            "color": 2,
            "delete": false
          }
        },
        "editar_label": {
          "summary": "Editar etiqueta existente",
          "description": "Edita nome e cor de uma etiqueta já existente",
          "value": {
            "labelid": "25",
            "name": "responder editado",
            "color": 2,
            "delete": false
          }
        },
        "deletar_label": {
          "summary": "Deletar etiqueta existente",
          "description": "Remove uma etiqueta já existente",
          "value": {
            "labelid": "25",
            "name": "",
            "color": 0,
            "delete": true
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
    "description": "Operação concluída com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "enum": [
                "Label created",
                "Label edited"
              ],
              "example": "Label edited"
            }
          }
        },
        "examples": {
          "created": {
            "summary": "Resposta ao criar uma etiqueta",
            "value": {
              "response": "Label created"
            }
          },
          "edited": {
            "summary": "Resposta ao editar uma etiqueta",
            "value": {
              "response": "Label edited"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "invalid payload"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ou sessão inválida",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "error editing label"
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
