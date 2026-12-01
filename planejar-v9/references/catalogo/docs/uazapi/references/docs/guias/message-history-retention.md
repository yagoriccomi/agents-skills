<!-- source: https://docs.uazapi.com/docs/collections/message-history-retention.md -->


# Histórico de mensagens

A API mantém mensagens em um banco de dados local para consultas, respostas e
outras ações. A janela de retenção é de até **7 dias**; em instâncias com
volume muito alto de mensagens, a manutenção diária pode manter menos.

Esse histórico facilita o atendimento, mas não deve ser tratado como arquivo
permanente, backup ou fonte exclusiva para auditoria. Se sua operação precisa
reter conversas por mais tempo, salve no seu sistema os eventos e dados
necessários conforme sua política de privacidade.

## Por que a mensagem original é necessária

Várias ações precisam recuperar o contexto da mensagem original:

| Ação | Dependência do histórico local |
|---|---|
| Responder com `replyid` | Usa chat, remetente e conteúdo citado |
| Responder enquete, lista ou botão | Usa as opções e identificadores da mensagem interativa |
| Reagir | Usa chat, remetente e ID da mensagem |
| Editar ou apagar | Confirma a mensagem enviada e a conversa correta |
| Fixar ou desafixar | Usa o contexto da mensagem e as permissões da conversa |
| Baixar mídia novamente | Depende dos dados ainda disponíveis para recuperação |

Quando a mensagem já saiu da janela local, essas operações podem retornar que a
mensagem não foi encontrada ou que não foi possível reconstruir seu contexto.
Repetir a mesma chamada não recupera a mensagem automaticamente.

## Solicitar mensagens mais antigas

Use `POST /message/history-sync` para pedir mensagens anteriores de um chat:

```bash
curl -X POST "$BASE_URL/message/history-sync" \
  -H "token: $INSTANCE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "number": "5511999999999@s.whatsapp.net",
    "count": 50
  }'
```

A API envia o pedido ao **aparelho principal** da conta. O retorno não é
imediato nem garantido pelo WhatsApp. Para aumentar a chance de resposta:

- mantenha o celular com internet;
- abra o WhatsApp no aparelho ou deixe-o ativo em segundo plano;
- evite encerrar o aplicativo enquanto a recuperação estiver pendente;
- aguarde os eventos antes de repetir o pedido.

As mensagens recuperadas chegam pelo evento `history` em webhook/SSE, com o
`request_id` devolvido na resposta, e passam a ficar disponíveis em
`POST /message/find`. O recebimento pode acontecer em mais de um lote.

Cada pedido aceito termina com um único lote `event: "status"` com o mesmo
`request_id`. Ele informa se o celular declarou mais mensagens (`has_more`) e traz em
`next_request` o corpo pronto para pedir as mensagens anteriores.
`status: "completed"` encerra o pedido; só `has_more: false` confirma o início
da conversa. `has_more: null` significa informação inconclusiva, inclusive
quando o resultado é `status: "timeout"` após 2 minutos.

`has_more` é o que o celular declarou. Alguns aparelhos declaram mais mensagens
em toda resposta, inclusive na que vem vazia: com eles, a paginação nunca
termina em `has_more: false`, e sim em `status: "blocked"` com
`error: "pagination_no_progress"`.

Uma âncora apagada pode ser substituída pela próxima mensagem válida do chat
(`details.anchor_replaced`). Sem alternativa, `anchor_unavailable` pede uma
nova referência; omitir `messageid` usa a mensagem mais antiga salva.

## Fluxo recomendado na interface

1. Carregue a página atual com `POST /message/find`.
2. Quando o usuário pedir mensagens anteriores, chame
   `POST /message/history-sync` com `count` limitado e guarde o `request_id`.
3. Mostre que a solicitação foi enviada, sem prometer conclusão imediata.
4. Exiba as mensagens do evento `history` com esse `request_id`.
5. Quando chegar o `status` desse `request_id`:
   - com `next_request`, permita carregar mais reenviando esse corpo, após
     o resultado do pedido anterior. Se a página não avançou (veio vazia ou sem
     mensagem que sirva de referência), ele repete a mesma referência com o
     dobro do `count`, até 100;
   - com `has_more: false`, mostre que a conversa chegou ao início;
   - com `history_access: "unavailable"`, explique que o restante não está
     acessível;
   - com `status: "timeout"`, oriente o usuário a abrir o WhatsApp no celular e
     tentar novamente.
   - com `status: "blocked"`, o celular indica mais mensagens mas não entregou
     uma página que avance: mostre o motivo de `error` e não ofereça "carregar
     mais" com o mesmo pedido (`anchor_unavailable` aceita pedir com outra
     mensagem de referência). `pagination_no_progress` vem quando nem com
     `count` 100 a página avançou: encerre a paginação do chat sem repetir
     automaticamente. É o fim do que o celular entrega a partir daquela
     referência, mesmo que ele continue declarando `has_more: true`, mas não
     confirma o início da conversa.

Mantenha um pedido por vez em cada chat: repetir a mesma referência devolve o
pedido em andamento, e outra referência encerra o anterior. Mensagens atrasadas podem chegar com o mesmo id
por cerca de 5 minutos após o pedido, sem um segundo status final.
`next_request: null` sem `has_more: false` não comprova o início da conversa.

Não mantenha um carregamento infinito: o aparelho pode estar offline, o
WhatsApp pode não responder ou o trecho solicitado pode não estar mais
disponível.

## Recuperar uma mensagem que não abriu

Uma mensagem que chegou sem abrir aparece em `POST /message/find` com
`messageType: "error"`. Para pedir de novo ao celular só essa mensagem, use
[`POST /message/reload`](/endpoint/post/message~reload) com o `id` dela. Se o
celular tiver a mensagem, ela chega pelo webhook `messages` e substitui a linha
de erro.

## Limites importantes

- Solicitar histórico não aumenta permanentemente a janela de retenção.
- A recuperação não garante que toda a conversa existente no celular será
  entregue.
- Mensagens recuperadas mais antigas que a janela são salvas, mas ficam em
  `POST /message/find` só até a manutenção diária seguinte, que aplica a mesma
  janela. Para guardá-las, salve-as no seu sistema a partir do evento `history`.
- Para responder ou editar depois da recuperação, aguarde a mensagem aparecer em
  `POST /message/find`.
- Evite polling agressivo e solicitações repetidas para o mesmo trecho.

Consulte também [Mensagens e mídias](/docs/messages-and-media),
[Webhooks e SSE](/docs/integrations-webhooks) e
[Erros e confiabilidade](/docs/errors-and-retries).
