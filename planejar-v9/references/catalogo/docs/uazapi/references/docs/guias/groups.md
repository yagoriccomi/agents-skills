<!-- source: https://docs.uazapi.com/docs/collections/groups.md -->


# Listar e consultar grupos

Use o token da instância e preserve o JID do grupo, terminado em `@g.us`.

## Listagem paginada

```bash
curl -X POST "$BASE_URL/group/list" -H "token: $INSTANCE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"limit":50,"offset":0,"noParticipants":true}'
```

Leia `groups` e a paginação retornada. Para consultar os participantes, use `POST /group/info` com `groupjid`. Evite atualizar toda a lista continuamente; solicite as páginas necessárias.

Consulte os detalhes somente depois de o usuário escolher o grupo:

```bash
curl -X POST "$BASE_URL/group/info" -H "token: $INSTANCE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"groupjid":"120363153742561022@g.us"}'
```

## Criar grupo

Use [`POST /group/create`](/endpoint/post/group~create) com `name` e, se quiser, `participants`. Lista vazia, omitida ou só com o seu número cria o grupo só com você. A resposta traz `group` e `failed`: em `failed` ficam os números que não entraram.

Quem ficou em `failed` por causa da privacidade não recebe convite automático. Para chamar essa pessoa, envie o link do grupo (veja [Convidar pessoas](#convidar-pessoas)).

## Convidar pessoas

Pegue o link `https://chat.whatsapp.com/<código>` com [`GET /group/invitelink/{groupJID}`](/endpoint/get/group~invitelink~:groupJID) e envie como texto em [`POST /send/text`](/endpoint/post/send~text). Qualquer pessoa com o link pode entrar, e ele vale até alguém gerar um novo.

Para invalidar o link atual, use [`POST /group/resetInviteCode`](/endpoint/post/group~resetInviteCode).

Convites recebidos chegam no webhook `messages` com `messageType: "GroupInviteMessage"`.

Consulte a [referência](/api) para o contrato completo.
