<!-- source: https://docs.uazapi.com/reference/rotateInstanceToken.md -->

# Rotacionar token da instância

POST /instance/token/rotate

Gera um novo `token` para a instância e invalida o antigo na hora. A sessão do WhatsApp continua conectada (não precisa ler o QR code de novo) e a aplicação não reinicia.

**Funciona em dois passos:**

1. **Veja o que vai ser afetado.** Chame sem `confirm_impacts` (ou com `false`). Nada muda: a resposta é `409` e mostra, em `impacts` e `warnings`, o que a troca afeta nesta instância.
2. **Confirme.** Chame de novo com `confirm_impacts: true`. O token troca e a resposta `200` traz o novo `token`.

**O que a troca afeta** (em `impacts`, cada item vem `true` quando vale para esta instância):

| Campo | Quando vem `true` | O que fazer |
|---|---|---|
| `chatwoot_reconfigure_requested` | A instância tem o Chatwoot ligado. | Nada: a api atualiza o webhook da caixa no Chatwoot sozinha, logo depois da troca. Confira a caixa. |
| `proxy_relay_reconnect_required` | A instância usa o proxy pelo celular (APK) com o token atual. | A api troca o token na URL do proxy e desconecta o aparelho. Configure o APK com o novo token. |
| `long_lived_clients_closed` | Há conexões abertas em `GET /sse` (SSE) ou por WebSocket. | Elas são fechadas. Conecte de novo com o novo token. |

`warnings` repete essas situações em texto (em inglês), para registro.

Depois da troca, todo sistema que ainda usa o token antigo recebe `401`: atualize o token onde ele estiver salvo. O token atual também aparece em `GET /instance/all`, com o `admintoken`.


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
        "required": [
          "id"
        ],
        "properties": {
          "id": {
            "type": "string",
            "description": "ID da instância que terá o token rotacionado.",
            "example": "r183e2ef9597845"
          },
          "confirm_impacts": {
            "type": "boolean",
            "description": "`true` troca o token. Sem ele (ou `false`), nada muda: a resposta é `409` com o que a troca afetaria.",
            "example": true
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
    "description": "Token da instância rotacionado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "success",
            "message",
            "instance_id",
            "token",
            "previous_token_invalidated",
            "restart_requested",
            "rotated_at",
            "impacts",
            "warnings"
          ],
          "properties": {
            "success": {
              "type": "boolean",
              "example": true
            },
            "message": {
              "type": "string",
              "example": "Instance token rotated successfully"
            },
            "instance_id": {
              "type": "string",
              "example": "r183e2ef9597845"
            },
            "token": {
              "type": "string",
              "description": "Novo token da instância.",
              "example": "6faefb58-1270-46b8-a3b1-620e5148ceda"
            },
            "previous_token_invalidated": {
              "type": "boolean",
              "example": true
            },
            "restart_requested": {
              "type": "boolean",
              "description": "Sempre `false`; a rotação não reinicia a aplicação.",
              "example": false
            },
            "rotated_at": {
              "type": "integer",
              "format": "int64",
              "description": "Timestamp Unix em milissegundos.",
              "example": 1776892800000
            },
            "impacts": {
              "type": "object",
              "required": [
                "chatwoot_reconfigure_requested",
                "proxy_relay_reconnect_required",
                "long_lived_clients_closed"
              ],
              "properties": {
                "chatwoot_reconfigure_requested": {
                  "type": "boolean",
                  "example": true,
                  "description": "A instância tem o Chatwoot ligado; a api atualiza o webhook da caixa sozinha."
                },
                "proxy_relay_reconnect_required": {
                  "type": "boolean",
                  "example": true,
                  "description": "O proxy pelo celular (APK) usa o token atual; configure o APK com o novo."
                },
                "long_lived_clients_closed": {
                  "type": "boolean",
                  "example": true,
                  "description": "Havia conexões abertas (SSE em `GET /sse` ou WebSocket); elas foram (ou serão) fechadas."
                }
              },
              "description": "O que a troca afeta nesta instância; veja a tabela acima."
            },
            "warnings": {
              "type": "array",
              "items": {
                "type": "string"
              },
              "example": [
                "Verify Chatwoot and proxy relay clients after rotation."
              ],
              "description": "As mesmas situações de `impacts`, em texto (em inglês)."
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "id is required"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "admintoken inválido ou ausente",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Unauthorized"
            }
          }
        }
      }
    }
  },
  "403": {
    "description": "Rotação bloqueada para container gratuito/demo",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Instance token rotation is disabled for free containers"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Instância não encontrada",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Instance not found"
            }
          }
        }
      }
    }
  },
  "409": {
    "description": "Faltou `confirm_impacts: true`: nada mudou. Mostra o que a troca afetaria (`impacts`, `warnings`).",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "error",
            "requires_confirmation",
            "instance_id",
            "impacts",
            "warnings"
          ],
          "properties": {
            "error": {
              "type": "string",
              "example": "Instance token rotation requires confirm_impacts=true"
            },
            "requires_confirmation": {
              "type": "boolean",
              "example": true
            },
            "instance_id": {
              "type": "string",
              "example": "r183e2ef9597845"
            },
            "impacts": {
              "type": "object",
              "properties": {
                "chatwoot_reconfigure_requested": {
                  "type": "boolean",
                  "example": true,
                  "description": "A instância tem o Chatwoot ligado; a api atualiza o webhook da caixa sozinha."
                },
                "proxy_relay_reconnect_required": {
                  "type": "boolean",
                  "example": true,
                  "description": "O proxy pelo celular (APK) usa o token atual; configure o APK com o novo."
                },
                "long_lived_clients_closed": {
                  "type": "boolean",
                  "example": false,
                  "description": "Havia conexões abertas (SSE em `GET /sse` ou WebSocket); elas foram (ou serão) fechadas."
                }
              },
              "description": "O que a troca afeta nesta instância; veja a tabela acima."
            },
            "warnings": {
              "type": "array",
              "items": {
                "type": "string"
              },
              "description": "As mesmas situações de `impacts`, em texto (em inglês)."
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno ao rotacionar token da instância",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to rotate instance token"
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
