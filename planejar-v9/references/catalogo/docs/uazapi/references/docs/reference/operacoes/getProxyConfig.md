<!-- source: https://docs.uazapi.com/reference/getProxyConfig.md -->

# Obter configuração de proxy da instância

GET /instance/proxy

Mostra a configuração desejada e a rota de conexão usada pela instância no
momento. Use para confirmar se o proxy escolhido está ativo ou se uma rota
alternativa foi aplicada para preservar a conexão.

- `mode` informa a configuração escolhida: `custom`, `internal` ou `none`.
- `effective_mode` informa a conexão em uso: `custom`, `internal` ou `direct`.
- `fallback.active` indica que a rota principal não está disponível.
- `proxy_url` retorna a URL configurada com credenciais mascaradas.
- `last_test_error` ajuda a diagnosticar a última falha conhecida.

Em condições normais, `mode` e `effective_mode` correspondem. Durante uma
contingência, eles podem divergir sem alterar a preferência salva. Não use
este endpoint em polling contínuo; acompanhe também `GET /instance/status`.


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
    "description": "Configuração de proxy recuperada com sucesso",
    "content": {
      "application/json": {
        "examples": {
          "custom_active": {
            "summary": "Proxy do cliente ativo",
            "value": {
              "mode": "custom",
              "effective_mode": "custom",
              "fallback": {
                "active": false,
                "reason": "",
                "since": 0
              },
              "proxy_url": "http://***:***@cliente-proxy.example:8080",
              "proxy_fallback": "internal",
              "managed": false,
              "last_test_at": 0,
              "last_test_error": "",
              "validation_error": false
            }
          },
          "custom_internal_fallback": {
            "summary": "Proxy do cliente falhou e a sessão subiu no proxy interno",
            "value": {
              "mode": "custom",
              "effective_mode": "internal",
              "effective_detail": "managed_pool",
              "fallback": {
                "active": true,
                "reason": "custom_failed_internal:dial tcp timeout",
                "since": 1760000000000
              },
              "proxy_url": "http://***:***@cliente-proxy.example:8080",
              "proxy_fallback": "internal",
              "managed": true,
              "last_test_at": 1760000000000,
              "last_test_error": "dial tcp timeout",
              "validation_error": true
            }
          },
          "custom_direct_fallback": {
            "summary": "Proxy do cliente falhou e a sessão caiu para direto como último recurso",
            "value": {
              "mode": "custom",
              "effective_mode": "direct",
              "fallback": {
                "active": true,
                "reason": "custom_failed_direct:dial tcp timeout",
                "since": 1760000005000
              },
              "proxy_url": "http://***:***@cliente-proxy.example:8080",
              "proxy_fallback": "internal",
              "managed": false,
              "last_test_at": 1760000005000,
              "last_test_error": "dial tcp timeout",
              "validation_error": true
            }
          },
          "internal_dedicated_route": {
            "summary": "Modo interno usando rota interna dedicada",
            "value": {
              "mode": "internal",
              "effective_mode": "internal",
              "effective_detail": "internal_route",
              "fallback": {
                "active": false,
                "reason": "",
                "since": 0
              },
              "proxy_url": "",
              "proxy_fallback": "internal",
              "managed": true,
              "last_test_at": 0,
              "last_test_error": "",
              "validation_error": false
            }
          }
        },
        "schema": {
          "type": "object",
          "example": {
            "mode": "custom",
            "effective_mode": "internal",
            "effective_detail": "managed_pool",
            "fallback": {
              "active": true,
              "reason": "custom_failed_internal:dial tcp timeout",
              "since": 1760000000000
            },
            "proxy_url": "http://***:***@cliente-proxy.example:8080",
            "proxy_fallback": "internal",
            "managed": true,
            "last_test_at": 1760000000000,
            "last_test_error": "dial tcp timeout",
            "validation_error": true
          },
          "properties": {
            "mode": {
              "type": "string",
              "enum": [
                "custom",
                "internal",
                "none"
              ],
              "description": "Intenção persistida do cliente. Representa o modo salvo na instância, não necessariamente o transporte em uso agora.",
              "example": "custom"
            },
            "effective_mode": {
              "type": "string",
              "enum": [
                "custom",
                "internal",
                "direct"
              ],
              "description": "Conexão efetivamente usada pela sessão neste momento.",
              "example": "internal"
            },
            "effective_detail": {
              "type": "string",
              "enum": [
                "managed_pool",
                "internal_route",
                "relay"
              ],
              "description": "Detalhe opcional do transporte atual.\n`managed_pool` = proxy interno gerenciado.\n`internal_route` = rota interna dedicada do ambiente.\n`relay` = túnel relay do cliente.\nQuando não há detalhe adicional, o campo é omitido.\n",
              "example": "managed_pool"
            },
            "fallback": {
              "type": "object",
              "description": "Estado da contingência. Fica ativo quando a instância precisou sair da rota principal configurada.",
              "properties": {
                "active": {
                  "type": "boolean",
                  "description": "Indica se a instância está operando em fallback neste momento.",
                  "example": true
                },
                "reason": {
                  "type": "string",
                  "description": "Motivo interno resumido do fallback atual, útil para observabilidade e suporte.",
                  "example": "custom_failed_internal:dial tcp timeout"
                },
                "since": {
                  "type": "integer",
                  "description": "Timestamp Unix em milissegundos desde quando o fallback atual está ativo.",
                  "example": 1760000000000
                }
              }
            },
            "proxy_url": {
              "type": "string",
              "description": "URL mascarada do proxy persistido. Em fallback de proxy custom, continua mostrando a URL do cliente; não troca para o proxy efetivo de contingência.",
              "example": "http://***:***@cliente-proxy.example:8080"
            },
            "proxy_fallback": {
              "type": "string",
              "description": "Política de contingência persistida para `mode=custom`.\nValores aceitos:\n  - `internal`\n  - `never`\n  - uma URL de proxy HTTP/HTTPS/SOCKS para contingência explícita\n",
              "example": "internal"
            },
            "managed": {
              "type": "boolean",
              "description": "Campo legado indicando participação da infraestrutura interna. Pode ficar `true` tanto em `mode=internal` quanto em fallback interno de `mode=custom`.",
              "example": true
            },
            "last_test_at": {
              "type": "integer",
              "description": "Timestamp Unix em milissegundos do último teste ou da última falha persistida.",
              "example": 1760000000000
            },
            "last_test_error": {
              "type": "string",
              "description": "Último erro persistido para diagnóstico. String vazia significa ausência de erro salvo.",
              "example": "dial tcp timeout"
            },
            "validation_error": {
              "type": "boolean",
              "description": "Indica se `last_test_error` está preenchido.",
              "example": true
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
              "example": "Unauthorized"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ao recuperar a configuração",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem detalhando o erro encontrado"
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
