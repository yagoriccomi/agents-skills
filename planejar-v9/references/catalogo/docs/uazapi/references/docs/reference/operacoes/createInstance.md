<!-- source: https://docs.uazapi.com/reference/createInstance.md -->

# Criar Instancia

POST /instance/create

Cria uma nova instância do WhatsApp. Para criar uma instância você precisa:

1. Ter um admintoken válido
2. Enviar pelo menos o nome da instância
3. A instância será criada desconectada
4. Será gerado um token único para autenticação

Após criar a instância, guarde o token retornado pois ele será necessário
para todas as outras operações.

Para escolher o proxy regional desde a criação, consulte
`GET /proxy-managed/countries` e `GET /proxy-managed/cities`. Envie
`proxy_managed_country` e `proxy_managed_city` juntos; inclua
`proxy_managed_state` quando a cidade retornada tiver `state`.
Se os campos forem omitidos, a API usa um proxy residencial do Brasil, em cidade aleatória.

Estados possíveis da instância:

- `disconnected`: Desconectado do WhatsApp
- `connecting`: Em processo de conexão
- `connected`: Conectado e autenticado
- `hibernated`: Sessão pausada, com credenciais preservadas para reconexão

Campos administrativos (adminField01/adminField02) são opcionais e podem ser usados para armazenar metadados personalizados. 
OS valores desses campos são vísiveis para o dono da instancia via token, porém apenas o administrador da api (via admin token) pode editá-los.


## Autenticação

```json
[
  {
    "admintoken": []
  }
]
```

```json
{
  "admintoken": {
    "name": "admintoken",
    "type": "apiKey",
    "in": "header",
    "description": "Token de administrador para endpoints administrativos"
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
          "name": {
            "type": "string",
            "description": "Nome da instância",
            "example": "minha-instancia"
          },
          "systemName": {
            "type": "string",
            "description": "Nome exibido no aparelho ao conectar a instância. Se omitido, a API usa o nome padrão.",
            "example": "Minha Empresa"
          },
          "adminField01": {
            "type": "string",
            "description": "Campo administrativo 1 para metadados personalizados (opcional)",
            "example": "custom-metadata-1"
          },
          "adminField02": {
            "type": "string",
            "description": "Campo administrativo 2 para metadados personalizados (opcional)",
            "example": "custom-metadata-2"
          },
          "proxy_managed_country": {
            "type": "string",
            "pattern": "^[a-z]{2}$",
            "description": "País do proxy regional em ISO alpha-2 minúsculo. Use o valor retornado por `GET /proxy-managed/countries`.",
            "example": "br"
          },
          "proxy_managed_state": {
            "type": "string",
            "description": "Estado/subdivisão da cidade, quando `GET /proxy-managed/cities` retornar `state`.",
            "example": "sp"
          },
          "proxy_managed_city": {
            "type": "string",
            "description": "Cidade do proxy regional. Use `cities[].value` retornado por `GET /proxy-managed/cities`.",
            "example": "campinas"
          }
        },
        "required": [
          "name"
        ]
      },
      "examples": {
        "basica": {
          "summary": "Criar sem escolher a região",
          "value": {
            "name": "minha-instancia"
          }
        },
        "com_regiao": {
          "summary": "Criar com proxy regional",
          "value": {
            "name": "minha-instancia",
            "proxy_managed_country": "br",
            "proxy_managed_state": "sp",
            "proxy_managed_city": "campinas"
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
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "example": "Instance created successfully"
            },
            "instance": {
              "$ref": "#/components/schemas/Instance"
            },
            "status": {
              "type": "object",
              "properties": {
                "connected": {
                  "type": "boolean",
                  "example": false
                },
                "loggedIn": {
                  "type": "boolean",
                  "example": false
                },
                "jid": {
                  "type": "null"
                }
              }
            },
            "name": {
              "type": "string",
              "example": "minha-instancia"
            },
            "token": {
              "type": "string",
              "example": "123e4567-e89b-12d3-a456-426614174000"
            },
            "info": {
              "type": "string",
              "example": "This instance will be automatically disconnected and deleted after 1 hour."
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload ou região de proxy inválidos"
  },
  "401": {
    "description": "Token inválido/expirado"
  },
  "429": {
    "description": "Limite de instâncias atingido"
  },
  "500": {
    "description": "Erro interno"
  },
  "503": {
    "description": "Catálogo de regiões temporariamente indisponível"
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
