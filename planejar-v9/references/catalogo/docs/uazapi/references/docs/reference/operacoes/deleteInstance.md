<!-- source: https://docs.uazapi.com/reference/deleteInstance.md -->

# Deletar instância

DELETE /instance

Remove a instância do sistema. Quando a remoção não puder ser concluída imediatamente, a API retorna `202` e finaliza o processo de forma assíncrona. Repetir a requisição durante esse período é seguro.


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
    "description": "Instância deletada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "example": "Instance Deleted"
            },
            "info": {
              "type": "string",
              "example": "O dispositivo foi desconectado com sucesso e a instância foi removida do banco de dados."
            }
          }
        }
      }
    }
  },
  "202": {
    "description": "Exclusão agendada e ainda em andamento",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "required": [
            "response",
            "deleteCompleted",
            "deleteStatus",
            "runtimeCleanup"
          ],
          "properties": {
            "response": {
              "type": "string",
              "example": "Instance deletion scheduled"
            },
            "deleteCompleted": {
              "type": "boolean",
              "example": false
            },
            "deleteStatus": {
              "type": "string",
              "enum": [
                "pending"
              ]
            },
            "runtimeCleanup": {
              "type": "string",
              "enum": [
                "pending"
              ]
            },
            "info": {
              "type": "string",
              "description": "A instância deixou de aceitar operações e será removida quando a limpeza terminar."
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Falha na autenticação",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Não autorizado - Token inválido ou ausente"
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
              "example": "Instância não encontrada"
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
              "example": "Falha ao deletar instância"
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
