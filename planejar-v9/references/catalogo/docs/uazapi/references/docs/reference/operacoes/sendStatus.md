<!-- source: https://docs.uazapi.com/reference/sendStatus.md -->

# Enviar status (stories)

POST /send/status

Envia um status do WhatsApp com suporte para texto, imagem, vídeo e áudio.

Este endpoint possui 4 modos de uso:

- envio normal: omita `recipients`, `max_recipients` e `group`
- envio explícito: informe `recipients` para enviar apenas para números específicos; a API aproveita os válidos e descarta os inválidos com motivo no `debug`
- envio parcial: informe `max_recipients` para limitar a audiência ou aplicar um cap de segurança sobre `recipients`
- status de grupo: informe `group` com o JID do grupo (`@g.us`)

## Observação importante sobre `recipients`
Quando `recipients` é informado, a API:

- aceita números em formato WhatsApp, JIDs `@s.whatsapp.net` e JIDs `@lid`
- quando recebe `@lid`, tenta resolver esse identificador para o PN (`@s.whatsapp.net`) usando os vínculos conhecidos pela instância
- se o `@lid` não puder ser resolvido para PN, esse item é descartado com motivo `lid_unresolved`
- valida se o destinatário existe no WhatsApp usando o mesmo fluxo de verificação do envio normal, com batch para evitar uma chamada remota por recipient
- cruza os destinatários verificados com a audiência permitida pela privacidade do status, aceitando equivalência PN/LID quando esse vínculo é conhecido
- recipients descartados aparecem em `debug.discarded_recipients`, com motivos como `invalid_format`, `lid_unresolved`, `not_on_whatsapp`, `outside_status_audience` e `duplicate`
- a requisição só retorna `400` quando nenhum recipient válido sobra para envio

## Observação importante sobre `max_recipients`
O campo `max_recipients` foi adicionado como mitigação operacional.
Já observamos casos em que o WhatsApp bloqueia imediatamente o envio de status quando a audiência é muito grande
(por exemplo, agendas com milhares de contatos, como ~3.000).
A causa exata ainda não está totalmente clara, então a recomendação é começar com limites menores e aumentar gradualmente.

## Status de grupo
Com `group`, o status é publicado no grupo e aparece para os membros na aba Status, no lugar do status da conta. A conta precisa participar do grupo. Vale para texto, imagem e vídeo: áudio (`audio`, `ptt` e `myaudio`) não funciona no status de grupo e retorna `400`.

- não combina com `recipients` nem `max_recipients` (retorna `400`)
- a resposta traz `Id`, `content`, `messageTimestamp` e `status`, sem `debug`
- apagar com `POST /message/delete` só tira o status do aparelho de quem publicou; os membros continuam vendo até ele expirar

## Tipos suportados
- `text`: texto com cor de fundo e fonte
- `image`: imagem com legenda opcional
- `video`: vídeo com legenda opcional
- `audio`: áudio normal
- `myaudio`: áudio enviado como voz
- `ptt`: áudio enviado como voz

## Cores de fundo
Informe um valor de `1` a `19`. A API converte esse índice para a cor usada pelo WhatsApp.

- `1`: amarelo esverdeado suave
- `2`: amarelo pálido
- `3`: amarelo alaranjado vibrante
- `4`: verde vibrante
- `5`: verde musgo
- `6`: verde claro
- `7`: azul piscina
- `8`: azul intenso
- `9`: azul claro acinzentado
- `10`: lilás claro
- `11`: lilás quente
- `12`: roxo azulado
- `13`: magenta profundo
- `14`: rosa suave
- `15`: salmão rosado
- `16`: marrom claro
- `17`: cinza claro azulado
- `18`: cinza médio
- `19`: cinza profundo padrão

Exemplo rápido:
- `7`: azul piscina
- `13`: magenta profundo
- `19`: cinza profundo (padrão)

## Fontes válidas para `type=text`
Valores aceitos atualmente: `0`, `1`, `2`, `6`, `7`, `8`, `9`, `10`.

## Limites
- `text`: máximo de 656 caracteres
- `max_recipients`: não pode ser negativo
- `recipients`: aceita números, JIDs `@s.whatsapp.net` e JIDs `@lid`
- `@lid` só entra no envio quando puder ser resolvido localmente para um PN válido; caso contrário, é descartado
- para tipos de mídia, `file` é obrigatório
- `group`: JID do grupo (`@g.us`)

Exemplo de envio explícito:
```json
{
  "type": "text",
  "text": "Novidades chegando!",
  "recipients": [
    "5511999999999",
    "5511888888888@s.whatsapp.net"
  ]
}
```

Exemplo de envio parcial:
```json
{
  "type": "text",
  "text": "Novidades chegando!",
  "background_color": 7,
  "font": 1,
  "max_recipients": 100
}
```

Exemplo de status de grupo:
```json
{
  "type": "image",
  "file": "https://exemplo.com/status.jpg",
  "text": "Aviso para o grupo",
  "group": "120363123456789012@g.us"
}
```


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
          "type": {
            "type": "string",
            "enum": [
              "text",
              "image",
              "video",
              "audio",
              "myaudio",
              "ptt"
            ],
            "description": "Tipo do status.",
            "example": "text"
          },
          "text": {
            "type": "string",
            "description": "Texto principal ou legenda.",
            "example": "Novidades chegando!"
          },
          "background_color": {
            "type": "integer",
            "minimum": 1,
            "maximum": 19,
            "description": "Índice da cor de fundo para status em texto.",
            "example": 7
          },
          "font": {
            "type": "integer",
            "enum": [
              0,
              1,
              2,
              6,
              7,
              8,
              9,
              10
            ],
            "description": "Fonte aceita para `type=text`.",
            "example": 1
          },
          "file": {
            "type": "string",
            "description": "URL ou base64 do arquivo de mídia.",
            "example": "https://example.com/video.mp4"
          },
          "thumbnail": {
            "type": "string",
            "description": "Campo aceito no payload; a API gera a miniatura automaticamente quando necessário.",
            "example": "https://example.com/thumb.jpg"
          },
          "mimetype": {
            "type": "string",
            "description": "MIME type do arquivo, quando necessário.",
            "example": "video/mp4"
          },
          "recipients": {
            "type": "array",
            "description": "Lista explícita de destinatários. Aceita números em formato WhatsApp, JIDs `@s.whatsapp.net` e JIDs `@lid`. A API valida item a item, descarta os inválidos com motivo no `debug` e envia para o subconjunto válido restante. Entradas `@lid` dependem de resolução conhecida para PN.",
            "items": {
              "type": "string"
            },
            "example": [
              "5511999999999",
              "5511888888888@s.whatsapp.net"
            ]
          },
          "max_recipients": {
            "type": "integer",
            "minimum": 0,
            "description": "Limita o envio a um subconjunto determinístico da audiência. Quando `recipients` for informado, funciona como cap de segurança sobre a lista explícita já validada.",
            "example": 100
          },
          "group": {
            "type": "string",
            "description": "JID do grupo (`@g.us`). Publica o status no grupo, para os membros, em vez do status da conta. Não combina com `recipients` nem `max_recipients`. Só texto, imagem e vídeo: áudio retorna `400`.",
            "example": "120363123456789012@g.us"
          }
        },
        "required": [
          "type"
        ]
      },
      "examples": {
        "text": {
          "summary": "Status de texto",
          "value": {
            "type": "text",
            "text": "Novidades chegando!"
          }
        },
        "image": {
          "summary": "Status com imagem",
          "value": {
            "type": "image",
            "file": "https://exemplo.com/status.jpg",
            "text": "Confira a novidade"
          }
        },
        "audio": {
          "summary": "Status com áudio",
          "value": {
            "type": "audio",
            "file": "https://exemplo.com/audio.mp3"
          }
        },
        "group": {
          "summary": "Status de grupo",
          "value": {
            "type": "image",
            "file": "https://exemplo.com/status.jpg",
            "text": "Aviso para o grupo",
            "group": "120363123456789012@g.us"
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
    "description": "Status enviado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "Id": {
              "type": "string",
              "description": "ID da mensagem quando há envio real.",
              "example": "ABCD1234"
            },
            "content": {
              "type": "object",
              "description": "Conteúdo processado da mensagem quando há envio real."
            },
            "messageTimestamp": {
              "type": "integer",
              "description": "Timestamp em milissegundos quando há envio real.",
              "example": 1672531200000
            },
            "status": {
              "type": "string",
              "description": "Status do envio quando há envio real.",
              "example": "Pending"
            },
            "debug": {
              "type": "object",
              "description": "Métricas agregadas da audiência e da seleção aplicada.",
              "properties": {
                "status_privacy_type": {
                  "type": "string",
                  "example": "contacts"
                },
                "audience_recipient_count": {
                  "type": "integer",
                  "example": 245
                },
                "total_contacts_in_store": {
                  "type": "integer",
                  "example": 300
                },
                "contacts_with_full_name": {
                  "type": "integer",
                  "example": 245
                },
                "contacts_with_push_name_only": {
                  "type": "integer",
                  "example": 32
                },
                "contacts_with_business_name_only": {
                  "type": "integer",
                  "example": 23
                },
                "used_default_privacy_fallback": {
                  "type": "boolean",
                  "example": false
                },
                "privacy_lookup_error": {
                  "type": "string",
                  "example": "privacy unavailable"
                },
                "explicit_recipients": {
                  "type": "boolean",
                  "example": true
                },
                "requested_recipient_count": {
                  "type": "integer",
                  "example": 25
                },
                "resolved_recipient_count": {
                  "type": "integer",
                  "example": 20
                },
                "discarded_recipient_count": {
                  "type": "integer",
                  "example": 5
                },
                "discarded_recipients": {
                  "type": "array",
                  "items": {
                    "type": "object",
                    "properties": {
                      "input": {
                        "type": "string",
                        "example": "144637553594388@lid"
                      },
                      "reason": {
                        "type": "string",
                        "example": "lid_unresolved"
                      }
                    }
                  }
                },
                "max_recipients": {
                  "type": "integer",
                  "example": 100
                },
                "selected_recipient_count": {
                  "type": "integer",
                  "example": 100
                },
                "partial_send": {
                  "type": "boolean",
                  "example": true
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
              "example": "Invalid font"
            },
            "debug": {
              "type": "object",
              "description": "Presente especialmente quando `recipients` foi informado, para indicar quais itens foram descartados antes de concluir que nenhum recipient válido sobrou."
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Não autorizado"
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
              "example": "failed to determine status audience: privacy unavailable"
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
