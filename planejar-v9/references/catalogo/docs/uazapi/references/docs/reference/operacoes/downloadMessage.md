<!-- source: https://docs.uazapi.com/reference/downloadMessage.md -->

# Baixar arquivo de uma mensagem

POST /message/download

Baixa o arquivo associado a uma mensagem de mídia (imagem, vídeo, áudio, documento ou sticker).

## Parâmetros

- **id** (string, obrigatório): ID da mensagem
- **return_base64** (boolean, default: false): Inclui o arquivo em base64. Evite esta opção porque aumenta o uso de memória, processamento e o tamanho da resposta. Versões futuras poderão limitar base64 para arquivos maiores que 5 MB.
- **generate_mp3** (boolean, default: true): Para áudios, define formato de retorno
  - `true`: Retorna MP3
  - `false`: Retorna OGG
- **return_link** (boolean, mantido para compatibilidade): A resposta inclui a URL pública do arquivo
- **transcribe** (boolean, default: false): Transcreve áudios para texto
- **openai_apikey** (string, opcional): Chave OpenAI para transcrição
  - Se não informada, usa a chave salva na instância
  - Se informada, atualiza e salva na instância para próximas chamadas
- **download_quoted** (boolean, default: false): Baixa mídia da mensagem citada
  - Útil para baixar conteúdo original de status do WhatsApp
  - Quando uma mensagem é resposta a um status, permite baixar a mídia do status original
  - **Contextualização**: Ao baixar a mídia citada, você identifica o contexto da conversa
    - Exemplo: Se alguém responde a uma promoção, baixando a mídia você saberá que a pergunta é sobre aquela promoção específica

## Exemplos

### Baixar áudio como MP3:
```json
{
  "id": "7EB0F01D7244B421048F0706368376E0",
  "generate_mp3": true
}
```

### Transcrever áudio:
```json
{
  "id": "7EB0F01D7244B421048F0706368376E0",
  "transcribe": true
}
```

### Incluir o conteúdo em base64:
```json
{
  "id": "7EB0F01D7244B421048F0706368376E0",
  "return_base64": true
}
```

### Baixar mídia de status (mensagem citada):
```json
{
  "id": "7EB0F01D7244B421048F0706368376E0",
  "download_quoted": true
}
```
*Útil quando o cliente responde a uma promoção/status - você baixa a mídia original para entender sobre qual produto/oferta ele está perguntando.*

## Resposta

```json
{
  "fileURL": "https://api.exemplo.com/files/arquivo.mp3",
  "mimetype": "audio/mpeg",
  "base64Data": "UklGRkj...",
  "transcription": "Texto transcrito"
}
```

**Nota**: 
- Por padrão, áudios são retornados como MP3 e todos os downloads incluem uma URL pública em `fileURL`.
- Evite `return_base64: true`: a conversão aumenta o uso de memória e processamento no servidor e produz uma resposta maior. Prefira baixar o arquivo por `fileURL`.
- Compatibilidade futura: o retorno em base64 poderá ser limitado para arquivos maiores que 5 MB. Não dependa de base64 para arquivos grandes.
- Transcrição requer chave OpenAI válida. A chave pode ser configurada uma vez na instância e será reutilizada automaticamente.
- Retenção de mídia: o arquivo fica disponível no nosso CDN por 2 dias. Depois disso, `fileURL` deixa de funcionar. Chame este endpoint novamente para gerar uma nova URL, enquanto a mensagem e a mídia original ainda estiverem disponíveis.
- Para conservar a mídia por mais de 2 dias, baixe o arquivo pela `fileURL` e salve-o em um armazenamento próprio. Guardar somente a URL não aumenta o prazo de retenção.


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
          "id": {
            "type": "string",
            "description": "ID da mensagem contendo o arquivo",
            "example": "7EB0F01D7244B421048F0706368376E0"
          },
          "return_base64": {
            "type": "boolean",
            "description": "Inclui o conteúdo em base64. Evite em arquivos grandes; versões futuras poderão limitar arquivos maiores que 5 MB",
            "default": false
          },
          "generate_mp3": {
            "type": "boolean",
            "description": "Para áudios, define formato de retorno (true=MP3, false=OGG)",
            "default": true
          },
          "return_link": {
            "type": "boolean",
            "description": "Mantido para compatibilidade. A URL pública é sempre retornada em fileURL",
            "default": true
          },
          "transcribe": {
            "type": "boolean",
            "description": "Se verdadeiro, transcreve áudios para texto",
            "default": false
          },
          "openai_apikey": {
            "type": "string",
            "description": "Chave da API OpenAI para transcrição (opcional)",
            "example": "sk-..."
          },
          "download_quoted": {
            "type": "boolean",
            "description": "Se verdadeiro, baixa mídia da mensagem citada ao invés da mensagem principal",
            "default": false
          }
        },
        "required": [
          "id"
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
    "description": "Successful file download",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "fileURL": {
              "type": "string",
              "description": "URL pública do arquivo, disponível por 2 dias",
              "example": "https://api.exemplo.com/files/arquivo.mp3"
            },
            "mimetype": {
              "type": "string",
              "description": "Tipo MIME do arquivo",
              "example": "audio/mpeg"
            },
            "base64Data": {
              "type": "string",
              "description": "Conteúdo do arquivo em base64 (se return_base64=true)",
              "example": "UklGRkj..."
            },
            "transcription": {
              "type": "string",
              "description": "Texto transcrito do áudio (se transcribe=true)",
              "example": "Texto transcrito"
            }
          },
          "required": [
            "mimetype"
          ]
        }
      }
    }
  },
  "400": {
    "description": "Bad Request",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Unsupported media type or no media found in message"
            }
          }
        }
      }
    }
  },
  "401": {
    "description": "Unauthorized",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Invalid token"
            }
          }
        }
      }
    }
  },
  "404": {
    "description": "Not Found",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "examples": [
                "Message not found",
                "No quoted message found in this message"
              ]
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Internal Server Error",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Failed to download media"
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
