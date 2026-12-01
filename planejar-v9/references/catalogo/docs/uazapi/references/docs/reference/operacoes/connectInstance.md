<!-- source: https://docs.uazapi.com/reference/connectInstance.md -->

# Conectar instância ao WhatsApp

POST /instance/connect

Inicia a conexão da instância com o WhatsApp.

- Sem `phone`, retorna um QR Code para leitura no celular.
- Com `phone`, retorna um código de pareamento para esse número.

A instância permanece em `connecting` até o pareamento ser confirmado ou o
prazo expirar. Acompanhe a evolução em `GET /instance/status`; não repita a
chamada enquanto o processo estiver em andamento.

Após a conexão, o histórico disponível começa a chegar pelo evento
`history` e pode ser consultado em `POST /message/find` e `POST /chat/find`.
A resposta pode incluir `request_id` no topo, antes mesmo da leitura do QR code
ou do código de pareamento. Guarde esse id para correlacionar a tentativa com
os lotes `history` do pareamento, inclusive o `status` de conclusão, e com
`GET /instance/history-sync/status`. Ele permanece igual durante a mesma
tentativa e muda a cada novo pareamento. Pode estar ausente quando não há
pareamento nem rastreamento disponível.

Em um pareamento novo, `history_days` escolhe quantos dias de histórico o
celular envia. Sem o campo, com valor fora de 0–365 ou de 1 a 90 dias, o
pedido é o histórico normal (90 dias, quando não há um valor válido). De 91
a 365 dias, ou com `0` (o máximo, 365 dias), o pedido é o histórico
completo, maior e mais demorado. Uma instância já pareada reconecta sem
pedir histórico.

Para escolher uma região de conexão, consulte primeiro
`GET /proxy-managed/countries` e `GET /proxy-managed/cities` e reutilize os
valores retornados nos campos `proxy_managed_*`.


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
  "required": false,
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "properties": {
          "phone": {
            "type": "string",
            "description": "Número de telefone no formato internacional (ex: 5511999999999). Se informado, gera código de pareamento. Se omitido, gera QR code.",
            "example": "5511999999999",
            "pattern": "^\\d{10,15}$"
          },
          "browser": {
            "type": "string",
            "description": "Browser usado no ciclo de autenticação/conexão. `auto` preserva um perfil válido já salvo ou escolhe Safari, Firefox ou Edge para novas conexões.",
            "enum": [
              "auto",
              "safari",
              "firefox",
              "edge",
              "chrome"
            ],
            "default": "auto",
            "example": "auto"
          },
          "systemName": {
            "type": "string",
            "description": "Sistema/nome exibido no celular em aparelhos conectados. Ajuda a identificar a instância no WhatsApp; para maior estabilidade, recomendamos deixar em branco e usar o valor padrão do navegador escolhido.",
            "example": "Minha Empresa"
          },
          "proxy_managed_country": {
            "type": "string",
            "description": "País desejado para o proxy regional, em ISO alpha-2 minúsculo. Use o valor retornado por `GET /proxy-managed/countries`.",
            "example": "br",
            "pattern": "^[a-z]{2}$"
          },
          "proxy_managed_state": {
            "type": "string",
            "description": "Estado/subdivisão da cidade escolhida. Quando o país/cidade exigir desambiguação, use o campo `state` retornado por `GET /proxy-managed/cities?country=br`.",
            "example": "sp"
          },
          "proxy_managed_city": {
            "type": "string",
            "description": "Cidade escolhida para o proxy regional. Use sempre o campo `value` retornado por `GET /proxy-managed/cities`.",
            "example": "campinas"
          },
          "history_days": {
            "type": "integer",
            "minimum": 0,
            "maximum": 365,
            "default": 90,
            "description": "Dias de histórico pedidos ao celular no pareamento.\n\n- Ausente: 90 dias, pelo histórico normal.\n- De `1` a `90`: os últimos N dias, pelo histórico normal.\n- De `91` a `365`: os últimos N dias, pelo histórico completo.\n- `0`: o máximo, 365 dias pelo histórico completo.\n- Fora de 0–365: ignorado; valem os 90 dias.\n\nSó vale em um pareamento novo. Uma instância já pareada reconecta sem\npedir histórico, e um QR code ou código já gerado segue com o que foi\npedido. O celular decide o que envia: os dias são um limite pedido, não\numa garantia.\n",
            "example": 90
          }
        }
      },
      "examples": {
        "qr_code_brasil_com_proxy_regional": {
          "summary": "QR code com proxy regional em Campinas/SP",
          "value": {
            "browser": "auto",
            "systemName": "Minha Empresa",
            "proxy_managed_country": "br",
            "proxy_managed_state": "sp",
            "proxy_managed_city": "campinas"
          }
        },
        "codigo_com_um_ano_de_historico": {
          "summary": "Código de pareamento pedindo 1 ano de histórico",
          "value": {
            "phone": "5511999999999",
            "history_days": 365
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
            "connected": {
              "type": "boolean",
              "description": "Estado atual da conexão",
              "example": false
            },
            "loggedIn": {
              "type": "boolean",
              "description": "Estado do login",
              "example": false
            },
            "jid": {
              "type": [
                "object",
                "null"
              ],
              "description": "ID do WhatsApp (quando logado)",
              "example": null
            },
            "instance": {
              "$ref": "#/components/schemas/Instance",
              "description": "Detalhes completos da instância"
            },
            "request_id": {
              "type": "string",
              "description": "Identificador da tentativa de pareamento e de seu histórico inicial. Opcional; é o mesmo informado nos eventos history e em GET /instance/history-sync/status.",
              "example": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f"
            }
          }
        },
        "examples": {
          "pareamento_em_andamento": {
            "summary": "Tentativa de pareamento com histórico correlacionado",
            "value": {
              "response": "Connecting",
              "request_id": "5f0c2a8e-6d1b-4c3a-9e7f-1a2b3c4d5e6f",
              "status": {
                "connected": false,
                "loggedIn": false,
                "jid": null
              }
            }
          }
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
  "409": {
    "description": "Já existe um fluxo de conexão em andamento para a instância"
  },
  "429": {
    "description": "Limite de conexões simultâneas atingido"
  },
  "500": {
    "description": "Erro interno"
  },
  "503": {
    "description": "Capacidade de conexão temporariamente indisponível",
    "headers": {
      "Retry-After": {
        "description": "Tempo recomendado, em segundos, para tentar novamente.",
        "schema": {
          "type": "integer",
          "example": 5
        }
      }
    }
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
