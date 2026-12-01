<!-- source: https://docs.uazapi.com/reference/listRegionCities.md -->

# Proxy Interno - Listar cidades disponíveis

GET /proxy-managed/cities

Retorna a lista de cidades disponíveis para uso nos campos
`proxy_managed_country`, `proxy_managed_state` e `proxy_managed_city` dos endpoints
`POST /instance/create` e `POST /instance/connect`.

Respostas de sucesso enviam `Cache-Control: public, max-age=300`. Se o
catálogo de cidades estiver temporariamente indisponível, tente novamente
depois do intervalo indicado pela resposta.

- Autenticação: endpoint público, sem `token` ou `admintoken`.
- Proteção: limite de 120 requisições por minuto por IP; excesso retorna `429` com `Retry-After`.
- Query `country` (opcional): ISO alpha-2 minúsculo. Default `br`.
- Query `state` (opcional): UF/subdivisão minúscula, como `sp`.
- Query `search` (opcional): filtro parcial por nome/slug, insensível a acento/caixa.

Como escolher a cidade:
1. Use `br` em `proxy_managed_country`.
2. Chame `GET /proxy-managed/cities?country=br` para obter as cidades brasileiras.
3. Quando a cidade retornar `state`, envie também esse valor em `proxy_managed_state`.
4. Quando o usuário escolher uma cidade, envie em `/instance/create` ou `/instance/connect`:
   - `proxy_managed_country`: o país escolhido, ex. `br`
   - `proxy_managed_state`: o `state` retornado pela cidade, ex. `sp`, quando disponível
   - `proxy_managed_city`: sempre o `cities[].value`

Se `state` não vier na cidade selecionada, envie apenas `proxy_managed_country` e `proxy_managed_city`.
A API valida a combinação e retorna erro se faltar algum dado necessário.

Exemplo de requisição:
```
GET /proxy-managed/cities?country=br&state=sp&search=camp
```


## Autenticação

```json
[]
```

```json
{}
```

## Parâmetros

```json
[
  {
    "in": "query",
    "name": "country",
    "required": false,
    "schema": {
      "type": "string",
      "pattern": "^[a-z]{2}$",
      "default": "br"
    },
    "description": "ISO alpha-2 (minúsculo). Default `br`."
  },
  {
    "in": "query",
    "name": "state",
    "required": false,
    "schema": {
      "type": "string",
      "pattern": "^[a-z0-9-]{1,16}$"
    },
    "description": "Filtra por UF/subdivisão quando o catálogo traz `state`. Para Brasil, use valores como `sp`, `rj`, `mg`."
  },
  {
    "in": "query",
    "name": "search",
    "required": false,
    "schema": {
      "type": "string"
    },
    "description": "Filtro parcial por nome/slug (insensível a acento/caixa)."
  }
]
```

## Respostas

```json
{
  "200": {
    "description": "Lista de cidades disponíveis",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "country": {
              "type": "string",
              "example": "br"
            },
            "state": {
              "type": "string",
              "description": "Retornado apenas quando a query `state` foi informada.",
              "example": "sp"
            },
            "cities": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "value": {
                    "type": "string",
                    "description": "Slug aceito em `proxy_managed_city`.",
                    "example": "saopaulo"
                  },
                  "label": {
                    "type": "string",
                    "description": "Nome apresentável da cidade.",
                    "example": "São Paulo"
                  },
                  "state": {
                    "type": "string",
                    "description": "Código ISO 3166-2 da subdivisão/estado quando disponível.",
                    "example": "sp"
                  },
                  "state_label": {
                    "type": "string",
                    "description": "Nome apresentável do estado/subdivisão quando disponível.",
                    "example": "São Paulo"
                  },
                  "raw_city": {
                    "type": "string",
                    "description": "Campo técnico para diagnóstico. Não envie este campo no `/instance/connect`; use `value`.",
                    "example": "sao_paulo"
                  }
                }
              }
            }
          }
        },
        "examples": {
          "brasil_enriquecido": {
            "summary": "Cidade brasileira enriquecida",
            "value": {
              "country": "br",
              "state": "sp",
              "cities": [
                {
                  "value": "campinas",
                  "label": "Campinas",
                  "state": "sp",
                  "state_label": "São Paulo",
                  "raw_city": "campinas"
                },
                {
                  "value": "saopaulo",
                  "label": "São Paulo",
                  "state": "sp",
                  "state_label": "São Paulo",
                  "raw_city": "sao_paulo"
                }
              ]
            }
          },
          "pais_sem_enriquecimento": {
            "summary": "Cidade fora do Brasil",
            "value": {
              "country": "us",
              "cities": [
                {
                  "value": "losangeles",
                  "label": "Los Angeles"
                }
              ]
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "country inválido (não é ISO alpha-2)"
  },
  "429": {
    "description": "Rate-limit excedido. Aguarde o tempo indicado no header `Retry-After`."
  },
  "500": {
    "description": "Erro interno"
  },
  "503": {
    "description": "Provider indisponível ou catálogo de cidades inacessível"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
