<!-- source: https://docs.uazapi.com/reference/editLeadTag.md -->

# Cria, edita ou apaga uma tag de lead

POST /lead/tags/edit

Cria uma tag quando `id` não é informado ou edita uma tag da instância
autenticada quando `id` está presente.

Use `kanban=true` para transformar a tag em uma coluna do quadro e
`kanban=false` para retirá-la do Kanban sem apagar a tag. A alteração vale
somente para a instância autenticada.

Use `delete=true` junto de `id` para apagar definitivamente a tag. Ao
apagar, a tag também é removida dos chats que a utilizam.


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
            "description": "Omitir para criar; informar para editar"
          },
          "name": {
            "type": "string",
            "maxLength": 100,
            "description": "Obrigatório na criação e opcional na edição"
          },
          "kanban": {
            "type": "boolean",
            "description": "Ativa ou desativa a tag como coluna do Kanban"
          },
          "kanbanOrder": {
            "type": "integer",
            "format": "int64",
            "minimum": 0,
            "description": "Ordem crescente da coluna"
          },
          "delete": {
            "type": "boolean",
            "description": "Apaga definitivamente a tag indicada por `id`"
          }
        }
      },
      "examples": {
        "criar_coluna": {
          "value": {
            "name": "Em atendimento",
            "kanban": true,
            "kanbanOrder": 2000
          }
        },
        "renomear_coluna": {
          "value": {
            "id": "r0123456789abcd",
            "name": "Em conversa"
          }
        },
        "apagar_tag": {
          "value": {
            "id": "r0123456789abcd",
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
    "description": "Tag atualizada ou apagada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/LeadTag"
        }
      }
    }
  },
  "201": {
    "description": "Tag criada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/LeadTag"
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido"
  },
  "404": {
    "description": "Tag não encontrada para a instância autenticada"
  },
  "409": {
    "description": "Já existe uma tag com o mesmo nome na instância"
  },
  "500": {
    "description": "Erro ao salvar a tag"
  },
  "503": {
    "description": "Recuperação de uma alteração anterior ainda em andamento"
  }
}
```

## #/components/schemas/LeadTag

```json
{
  "type": "object",
  "description": "Tag de lead. Quando `kanban=true`, o registro também define uma coluna do\nKanban da instância.\n",
  "properties": {
    "id": {
      "type": "string",
      "description": "ID opaco e estável gerado pelo sistema"
    },
    "name": {
      "type": "string",
      "description": "Nome da tag/marcação"
    },
    "kanban": {
      "type": "boolean",
      "description": "Indica se a tag aparece como coluna ativa no Kanban",
      "default": false
    },
    "kanbanOrder": {
      "type": "integer",
      "format": "int64",
      "description": "Ordem crescente da coluna no Kanban",
      "default": 0
    },
    "owner": {
      "type": "string",
      "description": "Dono da tag"
    },
    "created": {
      "type": "string",
      "description": "Data de criação. Valor textual do registro; pode usar YYYY-MM-DD HH:mm:ss.SSSZ."
    },
    "updated": {
      "type": "string",
      "description": "Data da última atualização. Valor textual do registro; pode usar YYYY-MM-DD HH:mm:ss.SSSZ."
    }
  },
  "required": [
    "id",
    "name",
    "kanban",
    "kanbanOrder",
    "owner",
    "created",
    "updated"
  ]
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
