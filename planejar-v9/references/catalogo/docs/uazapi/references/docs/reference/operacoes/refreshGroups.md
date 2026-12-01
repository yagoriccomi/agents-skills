<!-- source: https://docs.uazapi.com/reference/refreshGroups.md -->

# Listar grupos em páginas (recomendado)

POST /group/list

Use esta operação para buscar grupos e escolher qual abrir. Prefira uma página de resumos sem a lista de membros; consulte POST /group/info quando precisar dos detalhes de um grupo.

### Uso recomendado
Envie search, limit e offset, com noParticipants=true. O padrão de página é 50 e o máximo é 1000. A busca considera nome, JID, descrição do grupo e nome da comunidade à qual ele pertence. A resposta contém groups e pagination.

### Opções avançadas e compatibilidade
- O default HTTP de noParticipants continua false para preservar integrações existentes. O exemplo recomendado usa true explicitamente.
- Para participantes e perfis completos, consulte somente o grupo selecionado em POST /group/info.
- force solicita atualização do WhatsApp. Normalmente basta deixar a API atualizar quando necessário; não use force em polling contínuo.

Uma atualização remota da lista ainda pode receber participantes do WhatsApp; noParticipants=true evita carregá-los na leitura da página e enviá-los na resposta.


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
          "limit": {
            "type": "integer",
            "description": "Quantidade maxima de resultados por pagina (padrao 50, maximo 1000)",
            "default": 50,
            "minimum": 1,
            "maximum": 1000
          },
          "offset": {
            "type": "integer",
            "description": "Deslocamento base zero",
            "default": 0
          },
          "search": {
            "type": "string",
            "description": "Busca por nome, tópico, JID ou nome da comunidade pai."
          },
          "force": {
            "type": "boolean",
            "default": false,
            "description": "Avançado: solicita atualização remota. Não é necessário no fluxo normal; não use em polling contínuo."
          },
          "noParticipants": {
            "type": "boolean",
            "default": false,
            "description": "Compatibilidade: true retorna resumos sem membros, como no exemplo recomendado. O default HTTP continua false."
          }
        }
      },
      "examples": {
        "summaries": {
          "summary": "Listagem leve para escolher um grupo",
          "value": {
            "search": "Suporte",
            "limit": 50,
            "offset": 0,
            "noParticipants": true
          }
        },
        "next_page": {
          "summary": "Próxima página de resumos",
          "value": {
            "limit": 50,
            "offset": 50,
            "noParticipants": true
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
    "description": "Lista de grupos recuperada com sucesso",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "groups": {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/Group"
              },
              "description": "Lista detalhada de grupos"
            },
            "pagination": {
              "type": "object",
              "properties": {
                "totalRecords": {
                  "type": "integer",
                  "description": "Total de grupos encontrados"
                },
                "limit": {
                  "type": "integer",
                  "description": "Limite aplicado na pagina atual"
                },
                "offset": {
                  "type": "integer",
                  "description": "Offset retornado, limitado ao intervalo de zero até totalRecords."
                },
                "hasMore": {
                  "type": "boolean",
                  "description": "Há mais registros depois desta página."
                },
                "nextOffset": {
                  "type": "integer",
                  "description": "Offset da próxima página."
                }
              }
            }
          }
        }
      }
    }
  },
  "400": {
    "description": "Payload inválido.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string"
            }
          }
        }
      }
    }
  },
  "408": {
    "description": "A busca dos grupos no WhatsApp passou do tempo ou o pedido foi cancelado; tente de novo.",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "example": "Request timeout"
            }
          }
        }
      }
    }
  },
  "500": {
    "description": "Erro interno do servidor ao recuperar grupos",
    "content": {
      "application/json": {
        "schema": {
          "type": "object",
          "properties": {
            "error": {
              "type": "string",
              "description": "Mensagem detalhando o erro encontrado"
            }
          }
        }
      }
    }
  }
}
```

## #/components/schemas/Group

```json
{
  "type": "object",
  "description": "Representa um grupo/conversa coletiva",
  "properties": {
    "JID": {
      "type": "string",
      "format": "jid",
      "description": "Identificador único do grupo",
      "example": "jid8@g.us"
    },
    "OwnerJID": {
      "type": "string",
      "format": "jid",
      "description": "JID do proprietário do grupo",
      "example": "1232@s.whatsapp.net"
    },
    "OwnerPN": {
      "type": "string",
      "format": "jid",
      "description": "Número/LID do proprietário (quando disponível)"
    },
    "Name": {
      "type": "string",
      "description": "Nome do grupo",
      "example": "Grupo de Suporte"
    },
    "NameSetAt": {
      "type": "string",
      "format": "date-time",
      "description": "Data da última alteração do nome"
    },
    "NameSetBy": {
      "type": "string",
      "format": "jid",
      "description": "JID do usuário que definiu o nome"
    },
    "NameSetByPN": {
      "type": "string",
      "format": "jid",
      "description": "LID/PN de quem definiu o nome"
    },
    "Topic": {
      "type": "string",
      "description": "Descrição do grupo"
    },
    "TopicID": {
      "type": "string",
      "description": "ID interno da descrição"
    },
    "TopicSetAt": {
      "type": "string",
      "format": "date-time",
      "description": "Data da última alteração da descrição"
    },
    "TopicSetBy": {
      "type": "string",
      "format": "jid",
      "description": "JID de quem alterou a descrição"
    },
    "TopicSetByPN": {
      "type": "string",
      "format": "jid",
      "description": "LID/PN de quem alterou a descrição"
    },
    "TopicDeleted": {
      "type": "boolean",
      "description": "Indica se a descrição foi apagada"
    },
    "IsLocked": {
      "type": "boolean",
      "description": "Indica se apenas administradores podem editar informações do grupo\n- true = apenas admins podem editar\n- false = todos podem editar\n",
      "example": true
    },
    "IsAnnounce": {
      "type": "boolean",
      "description": "Indica se apenas administradores podem enviar mensagens"
    },
    "AnnounceVersionID": {
      "type": "string",
      "description": "Versão da configuração de anúncios"
    },
    "IsEphemeral": {
      "type": "boolean",
      "description": "Indica se as mensagens são temporárias"
    },
    "DisappearingTimer": {
      "type": "integer",
      "description": "Tempo em segundos para desaparecimento de mensagens",
      "minimum": 0
    },
    "IsIncognito": {
      "type": "boolean",
      "description": "Indica se o grupo é incognito"
    },
    "IsParent": {
      "type": "boolean",
      "description": "Indica se é um grupo pai (comunidade)"
    },
    "IsJoinApprovalRequired": {
      "type": "boolean",
      "description": "Indica se requer aprovação para novos membros"
    },
    "LinkedParentJID": {
      "type": "string",
      "format": "jid",
      "description": "JID da comunidade vinculada"
    },
    "IsDefaultSubGroup": {
      "type": "boolean",
      "description": "Indica se é um subgrupo padrão da comunidade"
    },
    "DefaultMembershipApprovalMode": {
      "type": "string",
      "description": "Modo padrão de aprovação de membros (quando comunidade)"
    },
    "GroupCreated": {
      "type": "string",
      "format": "date-time",
      "description": "Data de criação do grupo"
    },
    "CreatorCountryCode": {
      "type": "string",
      "description": "Código do país do criador"
    },
    "ParticipantVersionID": {
      "type": "string",
      "description": "Versão da lista de participantes"
    },
    "Participants": {
      "description": "Lista de participantes. É null quando omitida por noParticipants e pode estar vazia quando participant_profiles estiver presente.",
      "oneOf": [
        {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/GroupParticipant"
          }
        },
        {
          "type": "null"
        }
      ]
    },
    "MemberAddMode": {
      "type": "string",
      "enum": [
        "",
        "admin_add",
        "all_member_add"
      ],
      "description": "Modo de adição de novos membros"
    },
    "AddressingMode": {
      "type": "string",
      "enum": [
        "",
        "pn",
        "lid"
      ],
      "description": "Endereçamento preferido do grupo"
    },
    "OwnerCanSendMessage": {
      "type": "boolean",
      "description": "Verifica se é possível você enviar mensagens"
    },
    "OwnerIsAdmin": {
      "type": "boolean",
      "description": "Indica privilégio de administrador confirmado. Pode estar ausente quando falso; dados parciais não concedem privilégio de administrador."
    },
    "DefaultSubGroupId": {
      "type": "string",
      "description": "Se o grupo atual for uma comunidade, nesse campo mostrará o ID do subgrupo de avisos"
    },
    "invite_link": {
      "type": "string",
      "description": "Link de convite, exposto somente para administrador com permissão confirmada. Pode estar ausente; não assuma que toda leitura consulta o WhatsApp."
    },
    "request_participants": {
      "type": "string",
      "description": "Pedidos conhecidos de entrada, separados por vírgula. Exposto somente para administrador quando solicitado."
    },
    "image_url": {
      "type": "string",
      "description": "URL da imagem completa já persistida; a API não consulta o WhatsApp durante a listagem"
    },
    "image_preview_url": {
      "type": "string",
      "description": "URL do preview já persistido"
    },
    "picture_id": {
      "type": "string",
      "description": "Identificador da imagem completa no WhatsApp"
    },
    "picture_preview_id": {
      "type": "string",
      "description": "Identificador do preview no WhatsApp"
    },
    "picture_empty_at": {
      "type": "string",
      "format": "date-time",
      "description": "Última confirmação de que o grupo não possuía imagem"
    },
    "image_checked_at": {
      "type": "string",
      "format": "date-time",
      "description": "Última consulta da imagem completa"
    },
    "image_preview_checked_at": {
      "type": "string",
      "format": "date-time",
      "description": "Última consulta do preview"
    },
    "parent_community": {
      "type": "object",
      "description": "Resumo da comunidade pai de um subgrupo",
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
    "participant_profiles": {
      "type": "array",
      "description": "Perfis adicionais dos participantes, quando disponíveis. Campos ausentes não devem ser inferidos.",
      "items": {
        "type": "object",
        "description": "Perfil adicional de um participante; campos ausentes não devem ser inferidos.",
        "properties": {
          "jid": {
            "type": "string",
            "format": "jid"
          },
          "pn": {
            "type": "string",
            "format": "jid"
          },
          "lid": {
            "type": "string",
            "format": "jid"
          },
          "username": {
            "type": "string"
          },
          "display_name": {
            "type": "string"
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
          "picture_id": {
            "type": "string"
          },
          "picture_preview_id": {
            "type": "string"
          },
          "is_admin": {
            "type": "boolean"
          },
          "is_super_admin": {
            "type": "boolean"
          }
        }
      }
    },
    "ParticipantCount": {
      "type": "integer",
      "minimum": 0,
      "description": "Quantidade conhecida de participantes. Pode diferir do tamanho da lista quando os dados estiverem parciais ou tiverem sido omitidos da resposta."
    },
    "request_participants_lid": {
      "type": "string",
      "description": "LIDs dos pedidos conhecidos de entrada, separados por vírgula; somente para administrador quando solicitado."
    }
  }
}
```

## #/components/schemas/GroupParticipant

```json
{
  "type": "object",
  "description": "Participante de um grupo",
  "properties": {
    "JID": {
      "type": "string",
      "format": "jid",
      "description": "Identificador do participante"
    },
    "LID": {
      "type": "string",
      "format": "jid",
      "description": "Identificador local do participante"
    },
    "PhoneNumber": {
      "type": "string",
      "format": "jid",
      "description": "Número do participante (quando disponível)"
    },
    "IsAdmin": {
      "type": "boolean",
      "description": "Indica se é administrador"
    },
    "IsSuperAdmin": {
      "type": "boolean",
      "description": "Indica se é super administrador"
    },
    "DisplayName": {
      "type": "string",
      "description": "Nome exibido ou resolvido localmente para o participante"
    },
    "ImagePreview": {
      "type": "string",
      "description": "Campo legado não preenchido. Use participant_profiles[].image_preview_url.",
      "deprecated": true
    },
    "Error": {
      "type": "integer",
      "description": "Código de erro ao adicionar participante",
      "minimum": 0
    },
    "AddRequest": {
      "description": "Informações da solicitação de entrada",
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "Code": {
              "type": "string",
              "description": "Código da solicitação"
            },
            "Expiration": {
              "type": "string",
              "format": "date-time",
              "description": "Data de expiração da solicitação"
            }
          }
        },
        {
          "type": "null"
        }
      ]
    },
    "Username": {
      "type": "string",
      "description": "Username observado no WhatsApp, quando disponível."
    }
  }
}
```

## Guias relacionados

[Autenticação](/docs/authentication) · [Erros e retries](/docs/errors-and-retries) · [Server URL](/docs/server-url)
