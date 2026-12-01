<!-- source: https://docs.uazapi.com/reference/listRegionCountries.md -->

# Proxy Interno - Listar países disponíveis

GET /proxy-managed/countries

Retorna a lista de países aceitos pelo campo `proxy_managed_country` de
`POST /instance/create` e `POST /instance/connect`.

Respostas de sucesso enviam `Cache-Control: public, max-age=300`. Quando o
catálogo estiver temporariamente indisponível, o endpoint responde `503`.

- Autenticação: endpoint público, sem `token` ou `admintoken`.
- Proteção: limite de 120 requisições por minuto por IP; excesso retorna `429` com `Retry-After`.
- Sem parâmetros de query.

Os valores retornados em `countries[].value` são exatamente os aceitos em
`proxy_managed_country` no `/instance/create` e no `/instance/connect`. Os valores em
`countries[].label` são apenas rótulos para exibição; envie sempre o campo
`value` nas operações de criação ou conexão.

Exemplo de requisição:
```
GET /proxy-managed/countries
```


## Autenticação

```json
[]
```

```json
{}
```

## Respostas

```json
{
  "200": {
    "description": "Lista de países disponíveis",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "countries": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "value": {
                    "type": "string",
                    "description": "Código ISO alpha-2 (minúsculo) aceito em `proxy_managed_country`.",
                    "example": "br",
                    "pattern": "^[a-z]{2}$"
                  },
                  "label": {
                    "type": "string",
                    "description": "Rótulo humano em inglês para dropdowns.",
                    "example": "Brazil"
                  }
                }
              }
            }
          }
        }
      }
    }
  },
  "429": {
    "description": "Rate-limit excedido. Aguarde o tempo indicado no header `Retry-After`."
  },
  "500": {
    "description": "Erro interno"
  },
  "503": {
    "description": "Provider indisponível ou catálogo de países inacessível"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
