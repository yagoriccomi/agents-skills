<!-- source: https://docs.uazapi.com/reference/listLeadTags.md -->

# Lista tags de lead

GET /lead/tags

Retorna as tags pertencentes à instância autenticada. Registros com
`kanban=true` representam as colunas ativas do Kanban.

A resposta é ordenada com as colunas ativas primeiro, seguidas por
`kanbanOrder` e nome. O endpoint usa somente dados locais e funciona mesmo
quando a sessão do WhatsApp está desconectada.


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

## Respostas

```json
{
  "200": {
    "description": "Tags retornadas com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/LeadTag"
          }
        },
        "example": [
          {
            "id": "r0123456789abcd",
            "name": "Novo",
            "kanban": true,
            "kanbanOrder": 1000,
            "owner": "5511999999999",
            "created": "2026-09-03 12:00:00.000Z",
            "updated": "2026-09-03 12:00:00.000Z"
          }
        ]
      }
    }
  },
  "500": {
    "description": "Erro ao consultar as tags"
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
