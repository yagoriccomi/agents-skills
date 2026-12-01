<!-- source: https://docs.uazapi.com/reference/editLead.md -->

# Edita informações de lead

POST /chat/editLead

Atualiza as informações de lead associadas a um chat. Permite modificar status do ticket, 
atribuição de atendente, posição no kanban, tags e outros campos customizados.

As alterações ficam disponíveis imediatamente nas consultas e nos eventos webhook/SSE.
para manter a aplicação sincronizada.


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
        "required": [
          "id"
        ],
        "properties": {
          "id": {
            "type": "string",
            "description": "Identificador do chat. Pode ser:\n- wa_chatid (ex: \"5511999999999@s.whatsapp.net\")\n- wa_fastid (ex: \"5511888888888:5511999999999\")\n",
            "example": "5511999999999@s.whatsapp.net"
          },
          "chatbot_disableUntil": {
            "type": "integer",
            "format": "int64",
            "description": "Pausa a automação (IA, gatilhos e fluxos) nesta conversa até este horário, em milissegundos. `-1` pausa até alguém religar; `0` religa.",
            "example": -1
          },
          "chatbot_agentResetMemoryAt": {
            "type": "integer",
            "format": "int64",
            "description": "Zera a memória da IA na conversa: o agente passa a ler só as mensagens a partir deste horário (ms). `-1` é agora (a hora do servidor); `0` desfaz. Horário no futuro vale como agora.",
            "example": -1
          },
          "lead_isTicketOpen": {
            "type": "boolean",
            "description": "Status do ticket associado ao lead.\n- true: Ticket está aberto/em atendimento\n- false: Ticket está fechado/resolvido\n",
            "example": true
          },
          "lead_assignedAttendant_id": {
            "type": "string",
            "description": "ID do atendente atribuído ao lead.\nUse string vazia (\"\") para remover a atribuição.\n",
            "example": "att_123456"
          },
          "lead_kanbanOrder": {
            "type": "integer",
            "format": "int64",
            "description": "Posição do card no quadro kanban.\nValores maiores aparecem primeiro.\n",
            "example": 1000
          },
          "lead_tags": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "description": "Lista de tags associadas ao lead.\nTags inexistentes são criadas automaticamente.\nTags com `kanban=true` representam a coluna do cartão.\nEnvie array vazio ([]) para remover todas as tags.\n",
            "example": [
              "vip",
              "suporte",
              "prioridade-alta"
            ]
          },
          "lead_name": {
            "type": "string",
            "description": "Nome principal do lead",
            "example": "João Silva"
          },
          "lead_fullName": {
            "type": "string",
            "description": "Nome completo do lead",
            "example": "João Silva Pereira"
          },
          "lead_email": {
            "type": "string",
            "format": "email",
            "description": "Email do lead",
            "example": "joao@exemplo.com"
          },
          "lead_personalid": {
            "type": "string",
            "description": "Documento de identificação (CPF/CNPJ)\nApenas números ou formatado\n",
            "example": "123.456.789-00"
          },
          "lead_status": {
            "type": "string",
            "description": "Status livre do lead no funil de vendas",
            "example": "qualificado"
          },
          "lead_notes": {
            "type": "string",
            "description": "Anotações sobre o lead",
            "example": "Cliente interessado em plano premium"
          },
          "lead_field01": {
            "type": "string",
            "description": "Campo personalizado 1"
          },
          "lead_field02": {
            "type": "string",
            "description": "Campo personalizado 2"
          },
          "lead_field03": {
            "type": "string",
            "description": "Campo personalizado 3"
          },
          "lead_field04": {
            "type": "string",
            "description": "Campo personalizado 4"
          },
          "lead_field05": {
            "type": "string",
            "description": "Campo personalizado 5"
          },
          "lead_field06": {
            "type": "string",
            "description": "Campo personalizado 6"
          },
          "lead_field07": {
            "type": "string",
            "description": "Campo personalizado 7"
          },
          "lead_field08": {
            "type": "string",
            "description": "Campo personalizado 8"
          },
          "lead_field09": {
            "type": "string",
            "description": "Campo personalizado 9"
          },
          "lead_field10": {
            "type": "string",
            "description": "Campo personalizado 10"
          },
          "lead_field11": {
            "type": "string",
            "description": "Campo personalizado 11"
          },
          "lead_field12": {
            "type": "string",
            "description": "Campo personalizado 12"
          },
          "lead_field13": {
            "type": "string",
            "description": "Campo personalizado 13"
          },
          "lead_field14": {
            "type": "string",
            "description": "Campo personalizado 14"
          },
          "lead_field15": {
            "type": "string",
            "description": "Campo personalizado 15"
          },
          "lead_field16": {
            "type": "string",
            "description": "Campo personalizado 16"
          },
          "lead_field17": {
            "type": "string",
            "description": "Campo personalizado 17"
          },
          "lead_field18": {
            "type": "string",
            "description": "Campo personalizado 18"
          },
          "lead_field19": {
            "type": "string",
            "description": "Campo personalizado 19"
          },
          "lead_field20": {
            "type": "string",
            "description": "Campo personalizado 20"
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
    "description": "Lead atualizado. Traz os campos do lead e do chatbot da conversa, não o `Chat` inteiro (sem `lead_awaitingReply`, por exemplo).",
    "content": {
      "application/json": {
        "schema": {
          "$ref": "#/components/schemas/Chat"
        },
        "example": {
          "wa_fastid": "5511888888888:5511999999999",
          "wa_chatid": "5511999999999@s.whatsapp.net",
          "lead_name": "João Silva",
          "lead_status": "qualificado",
          "lead_tags": [
            "vip",
            "suporte"
          ],
          "lead_isTicketOpen": true,
          "lead_assignedAttendant_id": "att_123456"
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido"
  },
  "404": {
    "description": "Chat não encontrado"
  },
  "500": {
    "description": "Erro interno do servidor"
  }
}
```

## #/components/schemas/Chat

```json
{
  "type": "object",
  "description": "Representa uma conversa/chamado no sistema",
  "properties": {
    "id": {
      "type": "string",
      "description": "ID único da conversa (r + 7 bytes aleatórios em hex)"
    },
    "wa_fastid": {
      "type": "string",
      "description": "Identificador rápido do WhatsApp"
    },
    "wa_chatid": {
      "type": "string",
      "description": "ID completo do chat no WhatsApp"
    },
    "wa_chatlid": {
      "type": "string",
      "description": "LID do chat no WhatsApp (quando disponível)"
    },
    "wa_archived": {
      "type": "boolean",
      "description": "Indica se o chat está arquivado",
      "default": false
    },
    "wa_contactName": {
      "type": "string",
      "description": "Nome salvo na agenda do celular deste número (vazio: não está salvo). A conversa nasce com ele (por LID, pelo número ligado) e ele muda quando o contato é salvo ou apagado no celular.\n",
      "default": ""
    },
    "wa_name": {
      "type": "string",
      "description": "Nome definido pelo usuário no perfil do WhatsApp (\"push name\").\nVem do perfil do contato e pode não estar disponível dependendo do contexto ou da origem dos dados.\n",
      "default": ""
    },
    "name": {
      "type": "string",
      "description": "Nome resolvido pelo sistema como fallback.\nNormalmente consolida o melhor valor disponível entre dados internos, nome vindo do WhatsApp e nome salvo nos contatos.\nPor isso, costuma ter maior chance de vir preenchido.\n",
      "default": ""
    },
    "image": {
      "type": "string",
      "description": "URL da imagem do chat",
      "default": ""
    },
    "imagePreview": {
      "type": "string",
      "description": "URL da miniatura da imagem",
      "default": ""
    },
    "parent_community": {
      "type": "object",
      "description": "Comunidade pai do chat quando ele representa um subgrupo",
      "properties": {
        "jid": {
          "type": "string",
          "format": "jid"
        },
        "name": {
          "type": "string"
        },
        "image_url": {
          "type": "string"
        },
        "image_preview_url": {
          "type": "string"
        },
        "default_subgroup_jid": {
          "type": "string",
          "format": "jid"
        }
      }
    },
    "wa_ephemeralExpiration": {
      "type": "integer",
      "format": "int64",
      "description": "Tempo de expiração de mensagens efêmeras",
      "default": 0
    },
    "wa_isBlocked": {
      "type": "boolean",
      "description": "Indica se o contato está bloqueado",
      "default": false
    },
    "wa_isGroup": {
      "type": "boolean",
      "description": "Indica se é um grupo",
      "default": false
    },
    "wa_isGroup_admin": {
      "type": "boolean",
      "description": "Indica se o usuário é admin do grupo",
      "default": false
    },
    "wa_isGroup_announce": {
      "type": "boolean",
      "description": "Indica se é um grupo somente anúncios",
      "default": false
    },
    "wa_isGroup_community": {
      "type": "boolean",
      "description": "Indica se é uma comunidade",
      "default": false
    },
    "wa_isGroup_member": {
      "type": "boolean",
      "description": "Indica se é membro do grupo",
      "default": false
    },
    "wa_isPinned": {
      "type": "boolean",
      "description": "Indica se o chat está fixado",
      "default": false
    },
    "wa_label": {
      "type": "array",
      "description": "Labels do chat",
      "items": {
        "type": "string"
      }
    },
    "wa_notes": {
      "type": "string",
      "description": "Anotações internas do chat sincronizadas via app state",
      "default": ""
    },
    "wa_lastMessageTextVote": {
      "type": "string",
      "description": "Texto/voto da última mensagem",
      "default": ""
    },
    "wa_lastMessageType": {
      "type": "string",
      "description": "Tipo da última mensagem",
      "default": ""
    },
    "wa_lastMsgTimestamp": {
      "type": "integer",
      "format": "int64",
      "description": "Timestamp da última mensagem",
      "default": 0
    },
    "wa_lastMessageSender": {
      "type": "string",
      "description": "Remetente da última mensagem",
      "default": ""
    },
    "lead_awaitingReply": {
      "type": "boolean",
      "readOnly": true,
      "description": "`true` quando o contato espera resposta: a última mensagem é dele e ninguém concluiu a conversa (`POST /lead/resolve`). A mensagem do contato liga; a nossa (você, a IA, um fluxo ou uma integração) desliga. Nas conversas anteriores a este campo, a api decide pelo remetente (o número ou o LID da instância). Só em conversas com pessoas: ausente em grupos e canais, que não entram em nenhum dos dois filtros, e quando a conversa não tem última mensagem conhecida (só a data). Filtrável no `/chat/find`."
    },
    "wa_muteEndTime": {
      "type": "integer",
      "format": "int64",
      "description": "Timestamp do fim do silenciamento",
      "default": 0
    },
    "owner": {
      "type": "string",
      "description": "Dono da instância",
      "default": ""
    },
    "wa_unreadCount": {
      "type": "integer",
      "format": "int64",
      "description": "Contador de mensagens não lidas",
      "default": 0
    },
    "phone": {
      "type": "string",
      "description": "Número de telefone",
      "default": ""
    },
    "common_groups": {
      "type": "string",
      "description": "Grupos em comum separados por vírgula, formato: (nome_grupo)id_grupo",
      "default": "",
      "example": "Grupo Família(120363123456789012@g.us),Trabalho(987654321098765432@g.us)"
    },
    "lead_name": {
      "type": "string",
      "description": "Nome do lead",
      "default": ""
    },
    "lead_fullName": {
      "type": "string",
      "description": "Nome completo do lead",
      "default": ""
    },
    "lead_email": {
      "type": "string",
      "description": "Email do lead",
      "default": ""
    },
    "lead_personalid": {
      "type": "string",
      "description": "Documento de identificação",
      "default": ""
    },
    "lead_status": {
      "type": "string",
      "description": "Status livre do lead",
      "default": ""
    },
    "lead_tags": {
      "type": "array",
      "description": "Tags do lead. Tags configuradas com `kanban=true` também determinam as\ncolunas em que o cartão aparece no Kanban.\n",
      "items": {
        "type": "string"
      }
    },
    "lead_notes": {
      "type": "string",
      "description": "Anotações sobre o lead",
      "default": ""
    },
    "lead_isTicketOpen": {
      "type": "boolean",
      "description": "Indica se tem ticket aberto",
      "default": false
    },
    "lead_assignedAttendant_id": {
      "type": "string",
      "description": "ID do atendente responsável",
      "default": ""
    },
    "lead_kanbanOrder": {
      "type": "integer",
      "format": "int64",
      "description": "Ordem no kanban",
      "default": 0
    },
    "lead_field01": {
      "type": "string",
      "default": ""
    },
    "lead_field02": {
      "type": "string",
      "default": ""
    },
    "lead_field03": {
      "type": "string",
      "default": ""
    },
    "lead_field04": {
      "type": "string",
      "default": ""
    },
    "lead_field05": {
      "type": "string",
      "default": ""
    },
    "lead_field06": {
      "type": "string",
      "default": ""
    },
    "lead_field07": {
      "type": "string",
      "default": ""
    },
    "lead_field08": {
      "type": "string",
      "default": ""
    },
    "lead_field09": {
      "type": "string",
      "default": ""
    },
    "lead_field10": {
      "type": "string",
      "default": ""
    },
    "lead_field11": {
      "type": "string",
      "default": ""
    },
    "lead_field12": {
      "type": "string",
      "default": ""
    },
    "lead_field13": {
      "type": "string",
      "default": ""
    },
    "lead_field14": {
      "type": "string",
      "default": ""
    },
    "lead_field15": {
      "type": "string",
      "default": ""
    },
    "lead_field16": {
      "type": "string",
      "default": ""
    },
    "lead_field17": {
      "type": "string",
      "default": ""
    },
    "lead_field18": {
      "type": "string",
      "default": ""
    },
    "lead_field19": {
      "type": "string",
      "default": ""
    },
    "lead_field20": {
      "type": "string",
      "default": ""
    },
    "chatbot_agentResetMemoryAt": {
      "type": "integer",
      "format": "int64",
      "description": "Início da memória da IA (ms): o agente só lê as mensagens da conversa a partir daqui. 0: sem corte (vale a janela do agente). Grave pelo `/chat/editLead`.",
      "default": 0
    },
    "chatbot_lastTrigger_id": {
      "type": "string",
      "description": "ID do último gatilho executado",
      "default": ""
    },
    "chatbot_lastTriggerAt": {
      "type": "integer",
      "format": "int64",
      "description": "Timestamp do último gatilho",
      "default": 0
    },
    "chatbot_disableUntil": {
      "type": "integer",
      "format": "int64",
      "description": "Automação (IA, gatilhos e fluxos) pausada nesta conversa até este horário, em milissegundos. `-1`: até alguém religar; `0`: ligada.",
      "default": 0
    },
    "chatbot_summary": {
      "type": "string",
      "description": "Motivo da pausa feita pela automação: pedido de humano (IA ou fluxo; pausa até alguém religar) ou limite de respostas da IA (pausa de 1 hora). Vazio quando não há pausa ou depois que ela acaba. Religar (`chatbot_disableUntil: 0` no `/chat/editLead`) ou concluir (`POST /lead/resolve`) limpa.",
      "default": ""
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
