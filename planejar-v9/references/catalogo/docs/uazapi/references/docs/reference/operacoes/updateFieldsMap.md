<!-- source: https://docs.uazapi.com/reference/updateFieldsMap.md -->

# Nomear campos personalizados de leads

POST /instance/updateFieldsMap

Configura os rótulos dos 20 campos personalizados de leads de uma instância.
Esta operação não altera os valores armazenados nos chats e não cria aliases
para placeholders.

Os campos disponíveis são `lead_field01` a `lead_field20`. Mesmo depois de
definir um rótulo, mensagens devem usar o nome original do slot. Por exemplo,
se `lead_field01` for rotulado como `empresa`, o placeholder continua sendo
`{{lead_field01}}`; `{{empresa}}` não será substituído.

Use os rótulos para informar à sua interface o significado de cada slot. Os
valores de cada lead são gravados pelas operações de CRM no respectivo
`lead_fieldXX`.

Exemplo de requisição:
```json
{
  "lead_field01": "nome",
  "lead_field02": "email",
  "lead_field03": "telefone",
  "lead_field04": "cidade",
  "lead_field05": "estado",
  "lead_field06": "idade",
  "lead_field07": "interesses",
  "lead_field08": "origem",
  "lead_field09": "status",
  "lead_field10": "valor",
  "lead_field11": "observacoes",
  "lead_field12": "ultima_interacao",
  "lead_field13": "proximo_contato",
  "lead_field14": "vendedor",
  "lead_field15": "produto_interesse",
  "lead_field16": "fonte_captacao",
  "lead_field17": "score",
  "lead_field18": "tags",
  "lead_field19": "historico",
  "lead_field20": "custom"
}
```

Exemplo de resposta:
```json
{
  "success": true,
  "message": "Custom fields updated successfully",
  "instance": {
    "id": "r183e2ef9597845",
    "name": "minha-instancia",
    "fieldsMap": {
      "lead_field01": "nome",
      "lead_field02": "email",
      "lead_field03": "telefone",
      "lead_field04": "cidade",
      "lead_field05": "estado",
      "lead_field06": "idade",
      "lead_field07": "interesses",
      "lead_field08": "origem",
      "lead_field09": "status",
      "lead_field10": "valor",
      "lead_field11": "observacoes",
      "lead_field12": "ultima_interacao",
      "lead_field13": "proximo_contato",
      "lead_field14": "vendedor",
      "lead_field15": "produto_interesse",
      "lead_field16": "fonte_captacao",
      "lead_field17": "score",
      "lead_field18": "tags",
      "lead_field19": "historico",
      "lead_field20": "custom"
    }
  }
}
```

Erros comuns:
- 400: Campos inválidos ou payload mal formatado
- 401: Token inválido ou expirado
- 404: Instância não encontrada
- 500: Erro ao atualizar campos no banco de dados

Envie o mapa completo. Campos omitidos são recebidos como vazios e podem
substituir rótulos configurados anteriormente.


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
          "lead_field01": {
            "type": "string",
            "description": "Rótulo do campo personalizado 01",
            "maxLength": 255
          },
          "lead_field02": {
            "type": "string",
            "description": "Rótulo do campo personalizado 02",
            "maxLength": 255
          },
          "lead_field03": {
            "type": "string",
            "description": "Rótulo do campo personalizado 03",
            "maxLength": 255
          },
          "lead_field04": {
            "type": "string",
            "description": "Rótulo do campo personalizado 04",
            "maxLength": 255
          },
          "lead_field05": {
            "type": "string",
            "description": "Rótulo do campo personalizado 05",
            "maxLength": 255
          },
          "lead_field06": {
            "type": "string",
            "description": "Rótulo do campo personalizado 06",
            "maxLength": 255
          },
          "lead_field07": {
            "type": "string",
            "description": "Rótulo do campo personalizado 07",
            "maxLength": 255
          },
          "lead_field08": {
            "type": "string",
            "description": "Rótulo do campo personalizado 08",
            "maxLength": 255
          },
          "lead_field09": {
            "type": "string",
            "description": "Rótulo do campo personalizado 09",
            "maxLength": 255
          },
          "lead_field10": {
            "type": "string",
            "description": "Rótulo do campo personalizado 10",
            "maxLength": 255
          },
          "lead_field11": {
            "type": "string",
            "description": "Rótulo do campo personalizado 11",
            "maxLength": 255
          },
          "lead_field12": {
            "type": "string",
            "description": "Rótulo do campo personalizado 12",
            "maxLength": 255
          },
          "lead_field13": {
            "type": "string",
            "description": "Rótulo do campo personalizado 13",
            "maxLength": 255
          },
          "lead_field14": {
            "type": "string",
            "description": "Rótulo do campo personalizado 14",
            "maxLength": 255
          },
          "lead_field15": {
            "type": "string",
            "description": "Rótulo do campo personalizado 15",
            "maxLength": 255
          },
          "lead_field16": {
            "type": "string",
            "description": "Rótulo do campo personalizado 16",
            "maxLength": 255
          },
          "lead_field17": {
            "type": "string",
            "description": "Rótulo do campo personalizado 17",
            "maxLength": 255
          },
          "lead_field18": {
            "type": "string",
            "description": "Rótulo do campo personalizado 18",
            "maxLength": 255
          },
          "lead_field19": {
            "type": "string",
            "description": "Rótulo do campo personalizado 19",
            "maxLength": 255
          },
          "lead_field20": {
            "type": "string",
            "description": "Rótulo do campo personalizado 20",
            "maxLength": 255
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
    "description": "Sucesso",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/Instance"
        }
      }
    }
  },
  "401": {
    "description": "Token inválido/expirado"
  },
  "404": {
    "description": "Instância não encontrada"
  },
  "500": {
    "description": "Erro interno"
  }
}
```

## #/components/schemas/Instance

```json
{
  "type": "object",
  "description": "Representa uma instância do WhatsApp",
  "properties": {
    "id": {
      "type": "string",
      "description": "Identificador opaco gerado pelo servidor. Não presuma formato UUID."
    },
    "token": {
      "type": "string",
      "description": "Token de autenticação da instância"
    },
    "status": {
      "type": "string",
      "description": "Status atual da conexão",
      "enum": [
        "disconnected",
        "connecting",
        "connected",
        "hibernated"
      ]
    },
    "paircode": {
      "type": "string",
      "description": "Código de pareamento"
    },
    "qrcode": {
      "type": "string",
      "description": "QR Code em base64 para autenticação"
    },
    "name": {
      "type": "string",
      "description": "Nome da instância"
    },
    "profileName": {
      "type": "string",
      "description": "Nome do perfil WhatsApp"
    },
    "profilePicUrl": {
      "type": "string",
      "format": "uri",
      "description": "URL da foto do perfil"
    },
    "isBusiness": {
      "type": "boolean",
      "description": "Indica se é uma conta business"
    },
    "plataform": {
      "type": "string",
      "description": "Plataforma de origem (iOS/Android/Web)"
    },
    "systemName": {
      "type": "string",
      "description": "Nome do sistema operacional"
    },
    "owner": {
      "type": "string",
      "description": "Proprietário da instância"
    },
    "current_presence": {
      "type": "string",
      "description": "Status atual de presença da instância (campo não persistido)",
      "enum": [
        "available",
        "unavailable"
      ],
      "example": "available"
    },
    "lastDisconnect": {
      "type": "string",
      "description": "Data/hora textual da última desconexão"
    },
    "lastDisconnectReason": {
      "type": "string",
      "description": "Motivo da última desconexão"
    },
    "adminField01": {
      "type": "string",
      "description": "Campo administrativo 01"
    },
    "adminField02": {
      "type": "string",
      "description": "Campo administrativo 02"
    },
    "openai_apikey": {
      "type": "string",
      "description": "Chave da API OpenAI"
    },
    "chatbot_enabled": {
      "type": "boolean",
      "description": "Habilitar chatbot automático"
    },
    "chatbot_ignoreGroups": {
      "type": "boolean",
      "description": "Ignorar mensagens de grupos"
    },
    "chatbot_stopConversation": {
      "type": "string",
      "description": "Palavra-chave para parar conversa"
    },
    "chatbot_stopMinutes": {
      "type": "integer",
      "description": "Por quanto tempo ficará pausado o chatbot ao usar stop conversation"
    },
    "chatbot_stopWhenYouSendMsg": {
      "type": "integer",
      "description": "Por quanto tempo ficará pausada a conversa quando você enviar mensagem manualmente"
    },
    "fieldsMap": {
      "type": "object",
      "description": "Mapa de campos customizados da instância (quando presente)",
      "additionalProperties": true
    },
    "currentTime": {
      "type": "string",
      "description": "Horário atual retornado pela API"
    },
    "created": {
      "type": "string",
      "description": "Data de criação retornada pela API. Trate o valor como texto; o formato pode variar."
    },
    "updated": {
      "type": "string",
      "description": "Data da última atualização retornada pela API. Trate o valor como texto; o formato pode variar."
    }
  },
  "example": {
    "id": "i91011ijkl",
    "token": "abc123xyz",
    "status": "connected",
    "paircode": "1234-5678",
    "qrcode": "data:image/png;base64,iVBORw0KGg...",
    "name": "Instância Principal",
    "profileName": "Loja ABC",
    "profilePicUrl": "https://example.com/profile.jpg",
    "isBusiness": true,
    "plataform": "Android",
    "systemName": "uazapi",
    "owner": "user@example.com",
    "lastDisconnect": "2025-01-24T14:00:00Z",
    "lastDisconnectReason": "Network error",
    "adminField01": "custom_data",
    "openai_apikey": "sk-...xyz",
    "chatbot_enabled": true,
    "chatbot_ignoreGroups": true,
    "chatbot_stopConversation": "parar",
    "chatbot_stopMinutes": 60,
    "created": "2025-01-24T14:00:00Z",
    "updated": "2025-01-24T14:30:00Z",
    "currentPresence": "available"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
