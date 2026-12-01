<!-- source: https://docs.uazapi.com/reference/schemas/ApiError.md -->

# ApiError

```json
{
  "type": "object",
  "description": "Erro padrão das rotas novas. `code` é estável e serve para tratar o erro no código; `error` é a mensagem para pessoas e pode mudar.",
  "required": [
    "error"
  ],
  "properties": {
    "error": {
      "type": "string",
      "description": "Mensagem legível do erro.",
      "example": "temperature must be between 0 and 2"
    },
    "code": {
      "type": "string",
      "description": "Código estável do erro, como `validation_failed` ou `not_found`.",
      "example": "validation_failed"
    }
  }
}
```
