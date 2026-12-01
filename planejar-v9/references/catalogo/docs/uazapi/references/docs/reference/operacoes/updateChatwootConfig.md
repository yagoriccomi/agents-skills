<!-- source: https://docs.uazapi.com/reference/updateChatwootConfig.md -->

# Atualizar configuração do Chatwoot

PUT /chatwoot/config

Atualiza a configuração da integração com Chatwoot para a instância.

### Funcionalidades:
- Configura todos os parâmetros da integração Chatwoot
- Reinicializa automaticamente o cliente Chatwoot quando habilitado
- Retorna URL do webhook para configurar no Chatwoot
- Sincronização bidirecional de mensagens novas entre WhatsApp e Chatwoot
- Sincronização automática de contatos (nome e telefone)
- Atualização automática LID → PN (Local ID para Phone Number)
- Sistema de nomes inteligentes com til (~)

### Configuração no Chatwoot:
1. Após configurar via API, use a URL retornada no webhook settings da inbox no Chatwoot
2. Configure como webhook URL na sua inbox do Chatwoot
3. A integração ficará ativa e sincronizará mensagens e contatos automaticamente

### 🏷️ Sistema de Nomes Inteligentes:
- **Nomes com til (~)**: São atualizados automaticamente quando o contato modifica seu nome no WhatsApp
- **Nomes específicos**: Para definir um nome fixo, remova o til (~) do nome no Chatwoot
- **Exemplo**: "~João Silva" será atualizado automaticamente, "João Silva" (sem til) permanecerá fixo
- **Atualização LID→PN**: Contatos migram automaticamente de Local ID para Phone Number quando disponível
- **Sem duplicação**: Durante a migração LID→PN, não haverá duplicação de conversas
- **Respostas nativas**: Todas as respostas dos agentes aparecem nativamente no Chatwoot

### 🚧 AVISO IMPORTANTE - INTEGRAÇÃO BETA:
- **Fase Beta**: Esta integração está em fase de desenvolvimento e testes
- **Uso por conta e risco**: O usuário assume total responsabilidade pelo uso
- **Recomendação**: Teste em ambiente não-produtivo antes de usar em produção
- **Suporte limitado**: Funcionalidades podem mudar sem aviso prévio

### ⚠️ Limitações Conhecidas:
- **Sincronização de histórico**: Não implementada - apenas mensagens novas são sincronizadas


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
          "enabled": {
            "type": "boolean",
            "description": "Habilitar/desabilitar integração com Chatwoot",
            "example": true
          },
          "url": {
            "type": "string",
            "description": "URL base da instância Chatwoot (sem barra final)",
            "example": "https://app.chatwoot.com"
          },
          "access_token": {
            "type": "string",
            "description": "Token de acesso da API Chatwoot (obtido em Profile Settings > Access Token)",
            "example": "pXXGHHHyJPYHYgWHJHYHgJjj"
          },
          "account_id": {
            "type": "integer",
            "format": "int64",
            "description": "ID da conta no Chatwoot (visível na URL da conta)",
            "example": 1
          },
          "inbox_id": {
            "type": "integer",
            "format": "int64",
            "description": "ID da inbox no Chatwoot (obtido nas configurações da inbox)",
            "example": 5
          },
          "ignore_groups": {
            "type": "boolean",
            "description": "Ignorar mensagens de grupos do WhatsApp na sincronização",
            "example": false
          },
          "sign_messages": {
            "type": "boolean",
            "description": "Assinar mensagens enviadas para WhatsApp com identificação do agente",
            "example": true
          },
          "create_new_conversation": {
            "type": "boolean",
            "description": "Sempre criar nova conversa ao invés de reutilizar conversas existentes",
            "example": false
          }
        },
        "required": [
          "enabled",
          "url",
          "access_token",
          "account_id",
          "inbox_id"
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
    "description": "Configuração atualizada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "message": {
              "type": "string",
              "description": "Mensagem de confirmação",
              "example": "Chatwoot config updated successfully, put this URL in Chatwoot inbox webhook settings:"
            },
            "chatwoot_inbox_webhook_url": {
              "type": "string",
              "description": "URL do webhook para configurar na inbox do Chatwoot",
              "example": "https://sua-api.com/chatwoot/webhook/inst_abc123"
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Dados inválidos no body da requisição"
  },
  "401": {
    "description": "Token inválido/expirado"
  },
  "500": {
    "description": "Erro interno ao salvar configuração"
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
