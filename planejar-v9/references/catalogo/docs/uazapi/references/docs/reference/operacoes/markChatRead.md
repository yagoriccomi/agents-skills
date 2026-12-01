<!-- source: https://docs.uazapi.com/reference/markChatRead.md -->

# Marcar chat como lido/não lido

POST /chat/read

Atualiza o status de leitura de um chat no WhatsApp.

Quando um chat é marcado como lido:
- O contador de mensagens não lidas é zerado
- O indicador visual de mensagens não lidas é removido
- O remetente recebe confirmação de leitura (se ativado)

Quando marcado como não lido:
- O chat aparece como pendente de leitura
- Não afeta as confirmações de leitura já enviadas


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
          "read"
        ],
        "properties": {
          "number": {
            "type": "string",
            "description": "Identificador do chat no formato:\n- Para usuários: [número]@s.whatsapp.net (ex: 5511999999999@s.whatsapp.net)\n- Para grupos: [id-grupo]@g.us (ex: 123456789-987654321@g.us)\n",
            "example": "5511999999999@s.whatsapp.net"
          },
          "read": {
            "type": "boolean",
            "description": "- true: marca o chat como lido\n- false: marca o chat como não lido\n"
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
    "description": "Status de leitura atualizado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "example": "Chat read status updated successfully"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token de autenticação ausente ou inválido"
  },
  "404": {
    "description": "Chat não encontrado"
  },
  "500": {
    "description": "Erro ao atualizar status de leitura"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
