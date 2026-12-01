<!-- source: https://docs.uazapi.com/reference/schemas/LeadTag.md -->

# LeadTag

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
