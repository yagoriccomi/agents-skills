<!-- source: https://docs.uazapi.com/reference/setPrivacySetting.md -->

# Alterar configurações de privacidade

POST /instance/privacy

Altera uma ou múltiplas configurações de privacidade da conta do WhatsApp atualmente conectada de forma otimizada.

**Importante - Diferença entre Status e Broadcast:**

- **Status**: Refere-se ao recado personalizado que aparece embaixo do nome do usuário (ex: "Disponível", "Ocupado", texto personalizado)
- **Broadcast**: Refere-se ao envio de "stories/reels" (fotos/vídeos temporários)

**Limitação**: As configurações de privacidade do broadcast (stories/reels) não estão disponíveis para alteração via API.

**Características:**
- ✅ **Eficiência**: Altera apenas configurações que realmente mudaram
- ✅ **Flexibilidade**: Pode alterar uma ou múltiplas configurações na mesma requisição
- ✅ **Feedback completo**: Retorna todas as configurações atualizadas

**Formato de entrada:**
```json
{
  "groupadd": "contacts",
  "last": "none",
  "status": "contacts"
}
```

**Tipos de privacidade disponíveis:**
- `groupadd`: Quem pode adicionar aos grupos
- `last`: Quem pode ver visto por último
- `status`: Quem pode ver status (recado embaixo do nome)
- `profile`: Quem pode ver foto de perfil
- `readreceipts`: Confirmação de leitura
- `online`: Quem pode ver status online
- `calladd`: Quem pode fazer chamadas

**Valores possíveis:**
- `all`: Todos
- `contacts`: Apenas contatos
- `contact_blacklist`: Contatos exceto bloqueados
- `none`: Ninguém
- `match_last_seen`: Corresponder ao visto por último (apenas para online)
- `known`: Números conhecidos (apenas para calladd)

Valor vazio ou que o campo não aceita (ex.: `none` em `online`) responde `400`, e nada é aplicado.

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
          "groupadd": {
            "type": "string",
            "enum": [
              "all",
              "contacts",
              "contact_blacklist",
              "none"
            ],
            "description": "Quem pode adicionar aos grupos. Valores - all, contacts, contact_blacklist, none"
          },
          "last": {
            "type": "string",
            "enum": [
              "all",
              "contacts",
              "contact_blacklist",
              "none"
            ],
            "description": "Quem pode ver visto por último. Valores - all, contacts, contact_blacklist, none"
          },
          "status": {
            "type": "string",
            "enum": [
              "all",
              "contacts",
              "contact_blacklist",
              "none"
            ],
            "description": "Quem pode ver status (recado embaixo do nome). Valores - all, contacts, contact_blacklist, none"
          },
          "profile": {
            "type": "string",
            "enum": [
              "all",
              "contacts",
              "contact_blacklist",
              "none"
            ],
            "description": "Quem pode ver foto de perfil. Valores - all, contacts, contact_blacklist, none"
          },
          "readreceipts": {
            "type": "string",
            "enum": [
              "all",
              "none"
            ],
            "description": "Confirmação de leitura. Valores - all, none"
          },
          "online": {
            "type": "string",
            "enum": [
              "all",
              "match_last_seen"
            ],
            "description": "Quem pode ver status online. Valores - all, match_last_seen"
          },
          "calladd": {
            "type": "string",
            "enum": [
              "all",
              "known"
            ],
            "description": "Quem pode fazer chamadas. Valores - all, known"
          }
        },
        "minProperties": 1,
        "additionalProperties": false
      },
      "examples": {
        "single_setting": {
          "summary": "Alterar uma configuração",
          "value": {
            "groupadd": "contacts"
          }
        },
        "multiple_settings": {
          "summary": "Alterar múltiplas configurações",
          "value": {
            "groupadd": "contacts",
            "last": "none",
            "status": "contacts",
            "profile": "contacts"
          }
        },
        "privacy_strict": {
          "summary": "Configuração mais restritiva",
          "value": {
            "groupadd": "none",
            "last": "none",
            "status": "contacts",
            "profile": "contacts",
            "readreceipts": "none"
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
    "description": "Configuração de privacidade alterada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "groupadd": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode adicionar aos grupos. Valores - all, contacts, contact_blacklist, none"
            },
            "last": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver visto por último. Valores - all, contacts, contact_blacklist, none"
            },
            "status": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver status (recado embaixo do nome). Valores - all, contacts, contact_blacklist, none"
            },
            "profile": {
              "type": "string",
              "enum": [
                "all",
                "contacts",
                "contact_blacklist",
                "none"
              ],
              "description": "Quem pode ver foto de perfil. Valores - all, contacts, contact_blacklist, none"
            },
            "readreceipts": {
              "type": "string",
              "enum": [
                "all",
                "none"
              ],
              "description": "Confirmação de leitura. Valores - all, none"
            },
            "online": {
              "type": "string",
              "enum": [
                "all",
                "match_last_seen"
              ],
              "description": "Quem pode ver status online. Valores - all, match_last_seen"
            },
            "calladd": {
              "type": "string",
              "enum": [
                "all",
                "known"
              ],
              "description": "Quem pode fazer chamadas. Valores - all, known"
            }
          }
        },
        "examples": {
          "success": {
            "summary": "Configurações atualizadas após alteração",
            "value": {
              "groupadd": "contacts",
              "last": "contacts",
              "status": "contacts",
              "profile": "contacts",
              "readreceipts": "all",
              "online": "all",
              "calladd": "all"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Corpo inválido, nenhuma configuração conhecida, ou valor vazio, que não é texto ou fora da lista. Nada é aplicado.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string"
            }
          }
        },
        "examples": {
          "no_valid_settings": {
            "summary": "Nenhuma configuração válida encontrada",
            "value": {
              "error": "No valid privacy settings found. Use format: {\"groupadd\": \"contacts\", \"last\": \"none\"}"
            }
          },
          "invalid_value_type": {
            "summary": "Valor deve ser string",
            "value": {
              "error": "Value for groupadd must be a non-empty string"
            }
          },
          "invalid_privacy_type": {
            "summary": "Tipo de privacidade inválido",
            "value": {
              "error": "invalid privacy type: invalidtype. Valid types: groupadd, last, status, profile, readreceipts, online, calladd"
            }
          },
          "invalid_privacy_value": {
            "summary": "Valor fora da lista",
            "value": {
              "error": "invalid privacy value: todos. Valid values: all, contacts, contact_blacklist, none, match_last_seen, known"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token de autenticação inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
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
              "type": "string"
            }
          }
        },
        "examples": {
          "no_session": {
            "summary": "Sem sessão ativa",
            "value": {
              "error": "No session"
            }
          },
          "whatsapp_error": {
            "summary": "Erro do WhatsApp",
            "value": {
              "error": "Failed to set privacy setting: context deadline exceeded"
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
