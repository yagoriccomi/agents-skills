<!-- source: https://docs.uazapi.com/reference/postAdminRestart.md -->

# Reiniciar a aplicação

POST /admin/restart

Reinicia toda a aplicação para forçar a reconexão de todas as instâncias de uma vez.

Use apenas em situações realmente necessárias, como instabilidades gerais.
Após o restart, os números entram em reconexão automática e não ficam desconectados permanentemente.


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

## Respostas

```json
{
  "202": {
    "description": "Reinicio agendado com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "message": {
              "type": "string",
              "description": "Mensagem de sucesso."
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ao agendar o reinicio",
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
