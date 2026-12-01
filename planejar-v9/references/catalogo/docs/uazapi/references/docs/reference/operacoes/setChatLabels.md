<!-- source: https://docs.uazapi.com/reference/setChatLabels.md -->

# Gerencia labels de um chat

POST /chat/labels

Atualiza as labels associadas a um chat específico. Este endpoint oferece três modos de operação:

1. **Definir todas as labels** (labelids): Define o conjunto completo de labels para o chat, substituindo labels existentes
2. **Adicionar uma label** (add_labelid): Adiciona uma única label ao chat sem afetar as existentes
3. **Remover uma label** (remove_labelid): Remove uma única label do chat sem afetar as outras

**Importante**: Use apenas um dos três parâmetros por requisição. Labels inexistentes serão rejeitadas.

As labels devem ser fornecidas no formato id ou labelid encontradas na função get labels.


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
          "number": {
            "type": "string",
            "description": "Número do chat ou grupo",
            "example": "5511999999999"
          },
          "labelids": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "description": "Lista de IDs das labels a serem aplicadas ao chat (define todas as labels)",
            "example": [
              "10",
              "20"
            ]
          },
          "add_labelid": {
            "type": "string",
            "description": "ID da label a ser adicionada ao chat",
            "example": "10"
          },
          "remove_labelid": {
            "type": "string",
            "description": "ID da label a ser removida do chat",
            "example": "20"
          }
        },
        "required": [
          "number"
        ],
        "oneOf": [
          {
            "required": [
              "labelids"
            ]
          },
          {
            "required": [
              "add_labelid"
            ]
          },
          {
            "required": [
              "remove_labelid"
            ]
          }
        ]
      },
      "examples": {
        "definir_todas_labels": {
          "summary": "Definir todas as labels do chat",
          "description": "Define o conjunto completo de labels, substituindo as existentes",
          "value": {
            "number": "5511999999999",
            "labelids": [
              "10",
              "20",
              "30"
            ]
          }
        },
        "adicionar_label": {
          "summary": "Adicionar uma label ao chat",
          "description": "Adiciona uma única label sem afetar as existentes",
          "value": {
            "number": "5511999999999",
            "add_labelid": "10"
          }
        },
        "remover_label": {
          "summary": "Remover uma label do chat",
          "description": "Remove uma única label sem afetar as outras",
          "value": {
            "number": "5511999999999",
            "remove_labelid": "20"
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
    "description": "Labels atualizadas com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação"
            },
            "editions": {
              "type": "array",
              "items": {
                "type": "string"
              },
              "description": "Lista de operações realizadas (apenas para operação labelids)"
            }
          }
        },
        "examples": {
          "definir_todas_labels": {
            "summary": "Resposta para definir todas as labels",
            "value": {
              "response": "Labels updated successfully",
              "editions": [
                "Added label 10 to chat",
                "Added label 20 to chat",
                "Removed label 5 from chat"
              ]
            }
          },
          "adicionar_label": {
            "summary": "Resposta para adicionar uma label",
            "value": {
              "response": "Label added to chat"
            }
          },
          "remover_label": {
            "summary": "Resposta para remover uma label",
            "value": {
              "response": "Label removed from chat"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro na requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Use only one operation: labelids, add_labelid, or remove_labelid"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Chat não encontrado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Chat not found"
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
