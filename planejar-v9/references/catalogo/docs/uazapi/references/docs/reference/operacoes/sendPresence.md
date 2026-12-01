<!-- source: https://docs.uazapi.com/reference/sendPresence.md -->

# Enviar atualização de presença

POST /message/presence

Envia uma atualização de presença para um contato ou grupo de forma **assíncrona**.

## 🔄 Comportamento Assíncrono:
- **Execução independente**: A presença é gerenciada em background, não bloqueia o retorno da API
- **Limite máximo**: 5 minutos de duração (300 segundos)
- **Tick de atualização**: Reenvia a presença a cada 10 segundos
- **Cancelamento automático**: Presença é cancelada automaticamente ao enviar uma mensagem para o mesmo chat

## 📱 Tipos de presença suportados:
- **composing**: Indica que você está digitando uma mensagem
- **recording**: Indica que você está gravando um áudio
- **paused**: Remove/cancela a indicação de presença atual

## ⏱️ Controle de duração:
- **Sem delay**: Usa limite padrão de 5 minutos
- **Com delay**: Usa o valor especificado (máximo 5 minutos)
- **Cancelamento**: Envio de mensagem cancela presença automaticamente

## 📋 Exemplos de uso:

### Digitar por 30 segundos:
```json
{
  "number": "5511999999999",
  "presence": "composing",
  "delay": 30000
}
```

### Gravar áudio por 1 minuto:
```json
{
  "number": "5511999999999",
  "presence": "recording",
  "delay": 60000
}
```

### Cancelar presença atual:
```json
{
  "number": "5511999999999",
  "presence": "paused"
}
```

### Usar limite máximo (5 minutos):
```json
{
  "number": "5511999999999",
  "presence": "composing"
}
```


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
          "number": {
            "type": "string",
            "description": "Número do destinatário no formato internacional (ex: 5511999999999)",
            "example": "5511999999999"
          },
          "presence": {
            "type": "string",
            "description": "Tipo de presença a ser enviada",
            "enum": [
              "composing",
              "recording",
              "paused"
            ],
            "example": "composing"
          },
          "delay": {
            "type": "integer",
            "description": "Duração em milissegundos que a presença ficará ativa (máximo 5 minutos = 300000ms).\nSe não informado ou valor maior que 5 minutos, usa o limite padrão de 5 minutos.\nA presença é reenviada a cada 10 segundos durante este período.\n",
            "maximum": 300000,
            "example": 30000
          }
        },
        "required": [
          "number",
          "presence"
        ]
      }
    }
  }
}
```

## Respostas

```json
{
  "200": {
    "description": "Presença atualizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "response": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Chat presence sent successfully"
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
              "description": "Descrição do erro",
              "example": "Número inválido ou tipo de presença inválido"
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
              "description": "Descrição do erro de autenticação",
              "example": "Token inválido ou expirado"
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
              "description": "Descrição do erro interno",
              "example": "Erro ao enviar presença"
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
