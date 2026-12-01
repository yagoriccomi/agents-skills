<!-- source: https://docs.uazapi.com/reference/schemas/AuthError.md -->

# AuthError

```json
{
  "type": "object",
  "description": "Erro de autenticação, o mesmo de todas as rotas: `code` é o status HTTP.",
  "required": [
    "code",
    "message"
  ],
  "properties": {
    "code": {
      "type": "integer",
      "example": 401
    },
    "message": {
      "type": "string",
      "example": "Invalid token."
    },
    "data": {
      "type": "object"
    }
  }
}
```
