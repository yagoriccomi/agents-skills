<!-- source: https://docs.uazapi.com/reference/updateProxyConfig.md -->

# Configurar ou alterar o proxy

POST /instance/proxy

Define explicitamente um dos três estados aceitos:
  - `mode=custom`: usa um proxy próprio informado em `proxy_url`;
  - `mode=internal`: usa a infraestrutura interna; ou
  - `mode=none`: conexão direta, permitida apenas com `confirm_no_proxy=true`.

Importante: `POST /instance/proxy` confirma que a configuração foi salva, não que o proxy já foi comprovado em uso.
A validação operacional principal acontece no próximo ciclo real de conexão da instância.

Em termos práticos:
  - `200 OK` aqui = configuração persistida com sucesso;
  - falhas reais de conectividade podem aparecer depois; e
  - para observar o estado real, consulte `GET /instance/proxy` e leia:
    - `effective_mode`
    - `effective_detail`
    - `fallback.active`
    - `last_test_error`
    - `validation_error`

Quando `mode=custom`, você também pode definir a contingência via `proxy_fallback`:
  - `internal`: tenta a infraestrutura interna e, se ainda assim falhar, pode usar direto como último recurso;
  - `never`: não usa contingência; ou
  - uma URL de proxy de contingência controlada pelo próprio cliente.

Quando `mode=internal`, `rotate_now: true` troca imediatamente o proxy interno persistido.
Se houver mais de uma origem interna disponível, a plataforma escolhe outra origem sem expor o fornecedor.
Se houver apenas uma origem, troca apenas o proxy/IP dentro dessa origem.

Protocolos aceitos em URLs de proxy customizado:
  - `http://usuario:senha@host:porta`
  - `https://usuario:senha@host:porta`
  - `socks5://usuario:senha@host:porta`
  - `socks5h://usuario:senha@host:porta`

O esquema `socks://` genérico não é aceito. Para proxies SOCKS, use `socks5://` ou `socks5h://`.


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
      "examples": {
        "custom_with_internal_fallback": {
          "summary": "Proxy customizado com fallback interno",
          "value": {
            "mode": "custom",
            "proxy_url": "http://usuario:senha@proxy-do-cliente.example:8080",
            "proxy_fallback": "internal"
          }
        },
        "custom_with_explicit_backup_proxy": {
          "summary": "Proxy customizado com proxy de contingência próprio",
          "value": {
            "mode": "custom",
            "proxy_url": "http://usuario:senha@proxy-principal.example:8080",
            "proxy_fallback": "socks5://backup:senha@proxy-backup.example:1080"
          }
        },
        "internal_now": {
          "summary": "Modo interno",
          "value": {
            "mode": "internal"
          }
        },
        "internal_rotate_now": {
          "summary": "Rotacionar proxy interno agora",
          "value": {
            "mode": "internal",
            "rotate_now": true
          }
        },
        "no_proxy": {
          "summary": "Direto explícito",
          "value": {
            "mode": "none",
            "confirm_no_proxy": true
          }
        }
      },
      "schema": {
        "type": "object",
        "properties": {
          "mode": {
            "type": "string",
            "enum": [
              "custom",
              "internal",
              "none"
            ],
            "description": "Campo canônico para definir a estratégia de proxy."
          },
          "proxy_url": {
            "type": "string",
            "description": "Obrigatório quando `mode=custom`.\nProtocolos aceitos: `http://`, `https://`, `socks5://` e `socks5h://`.\nO esquema `socks://` genérico não é suportado; use `socks5://` ou `socks5h://`.\n",
            "example": "http://usuario:senha@ip:porta"
          },
          "proxy_fallback": {
            "type": "string",
            "description": "Política de contingência para `mode=custom`.\nAceita `internal`, `never` ou uma URL de proxy de contingência usando `http://`, `https://`, `socks5://` ou `socks5h://`.\n"
          },
          "confirm_no_proxy": {
            "type": "boolean",
            "description": "Obrigatório quando `mode=none`."
          },
          "rotate_now": {
            "type": "boolean",
            "description": "Quando `true` com `mode=internal`, troca imediatamente o proxy interno persistido sem expor o fornecedor usado.",
            "default": false
          },
          "proxy_managed_country": {
            "type": "string",
            "description": "País ISO alpha-2 usado para validar a saída do proxy gerenciado. Use somente com `mode=internal`.",
            "example": "br"
          },
          "proxy_managed_state": {
            "type": "string",
            "description": "Estado/UF do alvo geográfico retornado pelo catálogo de cidades.",
            "example": "sp"
          },
          "proxy_managed_city": {
            "type": "string",
            "description": "Slug da cidade retornado por `GET /proxy-managed/cities`.",
            "example": "campinas"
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
    "description": "Proxy configurado com sucesso",
    "content": {
      "application/json": {
        "examples": {
          "custom_internal_fallback_saved": {
            "summary": "Configuração salva; o uso real será confirmado no próximo ciclo de conexão",
            "value": {
              "details": "Proxy configurado",
              "proxy": {
                "mode": "custom",
                "effective_mode": "custom",
                "fallback": {
                  "active": false,
                  "reason": "",
                  "since": 0
                },
                "proxy_url": "http://***:***@proxy-do-cliente.example:8080",
                "proxy_fallback": "internal",
                "managed": false,
                "last_test_at": 0,
                "last_test_error": "",
                "validation_error": false
              },
              "restart_requested": true
            }
          },
          "after_connect_failure_example": {
            "summary": "Exemplo do que o GET pode mostrar depois se o proxy salvo falhar",
            "value": {
              "details": "Proxy configurado",
              "proxy": {
                "mode": "custom",
                "effective_mode": "custom",
                "fallback": {
                  "active": false,
                  "reason": "",
                  "since": 0
                },
                "proxy_url": "http://***:***@proxy-do-cliente.example:8080",
                "proxy_fallback": "internal",
                "managed": false,
                "last_test_at": 0,
                "last_test_error": "",
                "validation_error": false
              },
              "restart_requested": true
            }
          },
          "direct_explicit": {
            "summary": "Direto explícito",
            "value": {
              "details": "Proxy configurado",
              "proxy": {
                "mode": "none",
                "effective_mode": "direct",
                "fallback": {
                  "active": false,
                  "reason": "",
                  "since": 0
                },
                "proxy_url": "",
                "proxy_fallback": "internal",
                "managed": false,
                "last_test_at": 0,
                "last_test_error": "",
                "validation_error": false
              }
            }
          },
          "internal_rotated": {
            "summary": "Proxy interno rotacionado",
            "value": {
              "details": "Proxy configurado",
              "rotated": true,
              "proxy": {
                "mode": "internal",
                "effective_mode": "internal",
                "effective_detail": "managed_pool",
                "fallback": {
                  "active": false,
                  "reason": "",
                  "since": 0
                },
                "proxy_url": "managed_pool://hidden",
                "proxy_fallback": "internal",
                "managed": true,
                "last_test_at": 0,
                "last_test_error": "",
                "validation_error": false
              }
            }
          }
        },
        "schema": {
          "type": "object",
          "example": {
            "details": "Proxy configurado",
            "proxy": {
              "mode": "custom",
              "effective_mode": "custom",
              "fallback": {
                "active": false,
                "reason": "",
                "since": 0
              },
              "proxy_url": "http://***:***@proxy-do-cliente.example:8080",
              "proxy_fallback": "internal",
              "managed": false,
              "last_test_at": 0,
              "last_test_error": "",
              "validation_error": false
            },
            "restart_requested": true
          },
          "properties": {
            "details": {
              "type": "string",
              "example": "Proxy configurado"
            },
            "proxy": {
              "type": "object",
              "properties": {
                "mode": {
                  "type": "string",
                  "enum": [
                    "custom",
                    "internal",
                    "none"
                  ],
                  "description": "Intenção persistida do cliente após a gravação."
                },
                "effective_mode": {
                  "type": "string",
                  "enum": [
                    "custom",
                    "internal",
                    "direct"
                  ],
                  "description": "Transporte efetivo no momento da resposta."
                },
                "effective_detail": {
                  "type": "string",
                  "enum": [
                    "managed_pool",
                    "internal_route",
                    "relay"
                  ],
                  "description": "Detalhe complementar do transporte efetivo. Quando não há detalhe adicional, o campo é omitido."
                },
                "fallback": {
                  "type": "object",
                  "description": "Estado atual da contingência.",
                  "properties": {
                    "active": {
                      "type": "boolean",
                      "description": "Indica se a instância está operando em fallback neste momento."
                    },
                    "reason": {
                      "type": "string",
                      "description": "Motivo interno resumido do fallback atual."
                    },
                    "since": {
                      "type": "integer",
                      "description": "Timestamp Unix em milissegundos desde quando o fallback atual está ativo."
                    }
                  }
                },
                "proxy_url": {
                  "type": "string",
                  "description": "URL mascarada do proxy persistido."
                },
                "proxy_fallback": {
                  "type": "string",
                  "description": "Política de contingência persistida para `mode=custom`."
                },
                "managed": {
                  "type": "boolean",
                  "description": "Campo legado ligado ao uso da infraestrutura interna."
                },
                "last_test_at": {
                  "type": "integer",
                  "description": "Timestamp do último teste/erro persistido."
                },
                "last_test_error": {
                  "type": "string",
                  "description": "Último erro persistido para diagnóstico."
                },
                "validation_error": {
                  "type": "boolean",
                  "description": "Indica se `last_test_error` está preenchido."
                }
              }
            },
            "restart_requested": {
              "type": "boolean",
              "description": "Indica se uma reinicialização da conexão foi solicitada para aplicar o proxy."
            },
            "rotated": {
              "type": "boolean",
              "description": "Presente como `true` quando `rotate_now` troca o proxy interno com sucesso."
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido ou falha na validação do proxy",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "confirm_no_proxy é obrigatório para desabilitar proxy"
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
  "409": {
    "description": "Não há proxy alternativo disponível para rotação interna",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "nao foi possivel rotacionar proxy interno: nenhum proxy alternativo disponível para rotação"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ao configurar o proxy",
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
