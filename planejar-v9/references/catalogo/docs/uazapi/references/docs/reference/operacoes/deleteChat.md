<!-- source: https://docs.uazapi.com/reference/deleteChat.md -->

# Deleta chat

POST /chat/delete

Remove uma conversa, suas mensagens locais ou ambas, conforme as opções enviadas.
Você pode escolher:
- Deletar o chat do WhatsApp
- Limpar a conversa no WhatsApp
- Remover o chat do histórico da instância
- Remover apenas as mensagens locais do chat
- Qualquer combinação das opções acima
Observação:
- Se clearChatWhatsApp e deleteChatWhatsApp forem true, o clear tem prioridade.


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
            "description": "Número do chat no formato internacional.\nPara grupos use o ID completo do grupo.\n",
            "example": "5511999999999"
          },
          "deleteChatDB": {
            "type": "boolean",
            "description": "Se true, remove o chat do histórico da instância",
            "default": false,
            "example": true
          },
          "deleteMessagesDB": {
            "type": "boolean",
            "description": "Se true, remove todas as mensagens locais do chat",
            "default": false,
            "example": true
          },
          "deleteChatWhatsApp": {
            "type": "boolean",
            "description": "Se true, deleta o chat do WhatsApp.\nPara grupos, esta operação não é permitida e o chat será apenas limpo.\n",
            "default": false,
            "example": true
          },
          "clearChatWhatsApp": {
            "type": "boolean",
            "description": "Se true, limpa a conversa do chat no WhatsApp (sem sair do chat).\nFunciona para grupos e conversas individuais.\n",
            "default": false,
            "example": true
          }
        },
        "required": [
          "number"
        ]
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
            "response": {
              "type": "string",
              "description": "Mensagem de sucesso",
              "example": "Chat deletion process completed"
            },
            "actions": {
              "type": "array",
              "description": "Lista de ações realizadas",
              "items": {
                "type": "string"
              },
              "example": [
                "Chat deleted from WhatsApp",
                "Chat deleted from database",
                "Messages associated with chat deleted from database: 42"
              ]
            },
            "errors": {
              "type": "array",
              "description": "Lista de erros ocorridos, se houver",
              "items": {
                "type": "string"
              },
              "example": [
                "Error deleting chat from WhatsApp: connection timeout"
              ]
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Erro nos parâmetros da requisição",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Missing number in payload"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou não fornecido"
  },
  "404": {
    "description": "Chat não encontrado"
  },
  "500": {
    "description": "Erro interno do servidor"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
