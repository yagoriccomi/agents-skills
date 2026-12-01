<!-- source: https://docs.uazapi.com/reference/postBusinessUpdateProfile.md -->

# Atualizar o perfil comercial

POST /business/update/profile

Atualiza os dados do perfil comercial da conta do WhatsApp Business atualmente conectada.
Todos os campos são opcionais; apenas os enviados serão atualizados.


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
          "description": {
            "type": "string",
            "description": "Nova descrição do perfil comercial.",
            "example": "Loja de eletrônicos e acessórios"
          },
          "address": {
            "type": "string",
            "description": "Novo endereço do perfil comercial.",
            "example": "Rua das Flores, 123 - Centro"
          },
          "email": {
            "type": "string",
            "description": "Novo email do perfil comercial.",
            "example": "contato@empresa.com"
          }
        }
      },
      "examples": {
        "todos_campos": {
          "summary": "Atualizar todos os campos",
          "value": {
            "description": "Loja de eletrônicos e acessórios",
            "address": "Rua das Flores, 123 - Centro",
            "email": "contato@empresa.com"
          }
        },
        "apenas_descricao": {
          "summary": "Atualizar apenas a descrição",
          "value": {
            "description": "Nova descrição da empresa"
          }
        },
        "endereco_email": {
          "summary": "Atualizar endereço e email",
          "value": {
            "address": "Av. Principal, 456",
            "email": "novo@email.com"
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
    "description": "Todos os campos enviados foram atualizados",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "object",
              "description": "Resultado por campo"
            },
            "updated": {
              "type": "integer",
              "description": "Total de campos atualizados",
              "example": 3
            },
            "failed": {
              "type": "integer",
              "description": "Total de campos que falharam",
              "example": 0
            }
          }
        },
        "examples": {
          "sucesso_todos": {
            "summary": "Todos os campos atualizados",
            "value": {
              "response": {
                "description": {
                  "status": "updated"
                },
                "address": {
                  "status": "updated"
                },
                "email": {
                  "status": "updated"
                }
              },
              "updated": 3,
              "failed": 0
            }
          }
        }
      }
    }
  },
  "207": {
    "description": "Sucesso parcial — ao menos um campo falhou",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "object",
              "description": "Resultado por campo"
            },
            "updated": {
              "type": "integer",
              "example": 1
            },
            "failed": {
              "type": "integer",
              "example": 1
            }
          }
        },
        "examples": {
          "parcial": {
            "summary": "Falha em um dos campos",
            "value": {
              "response": {
                "description": {
                  "status": "updated"
                },
                "address": {
                  "status": "error",
                  "error": "upstream unavailable"
                }
              },
              "updated": 1,
              "failed": 1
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
              "description": "Mensagem de erro de validação"
            }
          }
        },
        "examples": {
          "payload_invalido": {
            "value": {
              "error": "invalid payload"
            }
          },
          "campo_obrigatorio": {
            "value": {
              "error": "at least one field (description, address, email) is required"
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
              "description": "Mensagem de autenticação",
              "example": "client not found"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Falha total — nenhum campo foi atualizado",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "object",
              "description": "Resultado por campo"
            },
            "updated": {
              "type": "integer",
              "example": 0
            },
            "failed": {
              "type": "integer",
              "example": 3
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
