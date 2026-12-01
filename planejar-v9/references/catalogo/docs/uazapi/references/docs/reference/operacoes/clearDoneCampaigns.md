<!-- source: https://docs.uazapi.com/reference/clearDoneCampaigns.md -->

# Limpar mensagens enviadas

POST /sender/cleardone

Inicia processo de limpeza de mensagens antigas em lote que já foram enviadas com sucesso. Por padrão, remove mensagens mais antigas que 7 dias.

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
  "content": {
    "application/json": {
      "schema": {
        "type": "object",
        "properties": {
          "hours": {
            "type": "integer",
            "description": "Quantidade de horas para manter mensagens. Mensagens mais antigas que esse valor serão removidas.",
            "example": 168,
            "default": 168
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
    "description": "Limpeza iniciada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "status": {
              "type": "string",
              "description": "Status da operação",
              "example": "cleanup started"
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
