<!-- source: https://docs.uazapi.com/reference/makeCall.md -->

# Iniciar chamada de voz

POST /call/make

Inicia uma chamada de voz para um contato específico. Este endpoint permite:
1. Iniciar chamadas de voz para contatos
2. Funciona apenas com números válidos do WhatsApp
3. O contato receberá uma chamada de voz

Sem `fileUrl`, o endpoint apenas faz o telefone do contato tocar e não
estabelece uma comunicação de voz bidirecional.

Com `fileUrl`, a API reproduz o arquivo quando a chamada é atendida e
encerra a ligação ao final do áudio. São aceitos MP3, WAV e OGG/Opus por
URL HTTP(S), data URI ou base64, com limite de 25 MB.

**Opcional**: Use `call_duration` para definir por quantos segundos a chamada deve tocar.
Após esse período a chamada é encerrada automaticamente, sem precisar chamar `/call/reject`.
Use `0` para não limitar a reprodução do áudio por tempo.

Exemplo de requisição:
```json
{
  "number": "5511999999999",
  "call_duration": 0,
  "fileUrl": "https://exemplo.com/audio.mp3"
}
```

Exemplo de resposta:
```json
{
  "response": "Call request accepted locally, awaiting WhatsApp confirmation",
  "confirmed": false,
  "audio": {
    "requested": true,
    "playback": "starts_when_call_is_ready"
  }
}
```

Erros comuns:
- 401: Token inválido ou expirado
- 400: Número inválido ou ausente
- 500: Erro ao iniciar chamada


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
            "description": "Número do contato no formato internacional (ex: 5511999999999)",
            "example": "5511999999999"
          },
          "call_duration": {
            "type": "integer",
            "minimum": 0,
            "description": "Duração máxima da chamada em segundos. Use 0 ou omita para não limitar o áudio por tempo.",
            "example": 15
          },
          "fileUrl": {
            "type": "string",
            "description": "Áudio MP3, WAV ou OGG/Opus por URL HTTP(S), data URI ou base64, com até 25 MB. A reprodução começa quando a chamada é atendida.",
            "example": "https://exemplo.com/audio.mp3"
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
    "description": "Chamada iniciada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Call request accepted locally, awaiting WhatsApp confirmation"
            },
            "confirmed": {
              "type": "boolean",
              "description": "Indica se a chamada já foi confirmada pelo WhatsApp na resposta inicial",
              "example": false
            },
            "call": {
              "type": "object",
              "description": "Metadados da chamada criada",
              "properties": {
                "id": {
                  "type": "string"
                },
                "from": {
                  "type": "string"
                },
                "callCreator": {
                  "type": "string"
                },
                "callCreatorAlt": {
                  "type": "string"
                },
                "groupJid": {
                  "type": "string"
                },
                "fromMe": {
                  "type": "boolean"
                },
                "wasSentByAPI": {
                  "type": "boolean"
                },
                "source": {
                  "type": "string"
                },
                "primaryJid": {
                  "type": "string"
                },
                "alternateJid": {
                  "type": "string"
                },
                "timestamp": {
                  "type": "integer",
                  "format": "int64"
                },
                "timestampISO": {
                  "type": "string",
                  "format": "date-time"
                },
                "updatedAt": {
                  "type": "integer",
                  "format": "int64"
                },
                "updatedAtISO": {
                  "type": "string",
                  "format": "date-time"
                },
                "participants": {
                  "type": "array",
                  "items": {
                    "type": "string"
                  }
                }
              }
            },
            "audio": {
              "type": "object",
              "description": "Presente quando `fileUrl` foi informado",
              "properties": {
                "requested": {
                  "type": "boolean",
                  "example": true
                },
                "mode": {
                  "type": "string",
                  "example": "call"
                },
                "queued": {
                  "type": "boolean",
                  "example": true
                },
                "fileUrl": {
                  "type": "string",
                  "description": "Referência segura da origem do áudio"
                },
                "input": {
                  "type": "string",
                  "description": "Tipo da entrada recebida"
                },
                "source": {
                  "type": "string",
                  "description": "Decodificador usado para o áudio"
                },
                "playback": {
                  "type": "string",
                  "example": "starts_when_call_is_ready"
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Requisição inválida",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro"
            }
          }
        },
        "examples": {
          "missing_number": {
            "summary": "Numero nao informado",
            "value": {
              "error": "missing number in payload"
            }
          },
          "invalid_number": {
            "summary": "Numero invalido",
            "value": {
              "error": "invalid number JID"
            }
          },
          "invalid_duration": {
            "summary": "Duracao invalida",
            "value": {
              "error": "invalid call_duration"
            }
          },
          "invalid_audio": {
            "summary": "Audio invalido ou não suportado",
            "value": {
              "error": "error making call with audio: unsupported call audio format: supported formats are mp3, wav and ogg/opus"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou expirado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro de autenticação",
              "example": "client not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Descrição do erro interno",
              "example": "error making call: network timeout"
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
