<!-- source: https://docs.uazapi.com/reference/getBlocklist.md -->

# Lista contatos bloqueados

GET /chat/blocklist

Retorna a lista completa de contatos que foram bloqueados pela instância.
Esta lista é atualizada em tempo real conforme contatos são bloqueados/desbloqueados.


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
    "description": "Lista de contatos bloqueados recuperada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "blockList": {
              "type": "array",
              "items": {
                "type": "string",
                "description": "JIDs dos contatos bloqueados no formato \"número@s.whatsapp.net\""
              },
              "example": [
                "5511999999999@s.whatsapp.net",
                "5511888888888@s.whatsapp.net"
              ]
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Token inválido ou não fornecido"
  },
  "500": {
    "description": "Erro interno do servidor ou instância não conectada"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
