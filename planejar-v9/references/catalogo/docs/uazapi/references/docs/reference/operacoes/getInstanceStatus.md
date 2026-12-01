<!-- source: https://docs.uazapi.com/reference/getInstanceStatus.md -->

# Verificar status da instância

GET /instance/status

Retorna o status atual de uma instância, incluindo:
- Estado da conexão
- QR code atualizado (se em processo de conexão)
- Código de pareamento (se disponível)
- Informações da última desconexão
- Detalhes completos da instância

Este endpoint é particularmente útil para:
1. Monitorar o progresso da conexão
2. Obter QR codes atualizados durante o processo de conexão
3. Verificar o estado atual da instância
4. Identificar problemas de conexão

Estados possíveis:
- `disconnected`: Desconectado do WhatsApp
- `connecting`: Em processo de conexão (aguardando QR code ou código de pareamento)
- `connected`: Conectado e autenticado com sucesso
- `hibernated`: Sessão pausada, com credenciais preservadas para reconexão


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
    "description": "Sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "instance": {
              "$ref": "#/components/schemas/Instance"
            },
            "status": {
              "type": "object",
              "properties": {
                "connected": {
                  "type": "boolean",
                  "description": "Indica se está conectado ao WhatsApp"
                },
                "loggedIn": {
                  "type": "boolean",
                  "description": "Indica se está autenticado no WhatsApp"
                },
                "jid": {
                  "type": [
                    "object",
                    "null"
                  ],
                  "description": "ID do WhatsApp quando conectado"
                }
              }
            }
          }
        },
        "example": {
          "instance": {
            "id": "r183e2ef9597845",
            "name": "minha-instancia",
            "status": "connected",
            "profileName": "Meu WhatsApp",
            "currentTime": "2024-01-25T12:00:00.000Z"
          },
          "status": {
            "connected": true,
            "loggedIn": true,
            "jid": {
              "user": "5511999999999",
              "agent": 0,
              "device": 0,
              "server": "s.whatsapp.net"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido/expirado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "instance info not found"
            }
          }
        }
      }
    }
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
