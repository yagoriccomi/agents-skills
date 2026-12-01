# Webhooks

Fontes primárias: [Webhooks Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview), [Create Webhook Endpoint](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint) e [Incoming Webhook Payload](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/webhooks/whatsapp-incoming-webhook-payload).

## Verificação do endpoint

Meta envia um GET com `hub.mode`, `hub.challenge` e `hub.verify_token`. Compare o token recebido com o segredo armazenado; se válido, responda HTTP 200 com o valor literal de `hub.challenge`. Caso contrário, responda status 400 ou outro status não-200.

## Autenticidade do POST

O POST traz `X-Hub-Signature-256: sha256=<HASH>`. Calcule HMAC-SHA256 sobre o corpo bruto recebido, usando o App Secret, e compare de forma constante com o hash do header antes de fazer parse do JSON. O corpo precisa ser preservado exatamente; não reserialize JSON antes da validação.

## Entrega e idempotência

- Responda HTTP 200 somente depois de validar a assinatura e aceitar o evento para processamento.
- Meta pode reenviar notificações quando a entrega falhar, inclusive por até 7 dias; duplicatas são esperadas.
- Use uma chave de deduplicação baseada no identificador do evento/mensagem/status e no contexto da WABA; não use apenas horário.
- Separe ingestão, validação, persistência e processamento assíncrono.
- Armazene somente o mínimo necessário de PII e aplique retenção, criptografia e controle de acesso.

## Campos a assinar

Os campos disponíveis estão listados abaixo em "Novidades"; assine só o necessário. Assine apenas o que a aplicação precisa, mas mantenha o catálogo de eventos atualizado; consulte `references/snapshots/` para schemas de mensagens e status.

## Novidades desde 13/07/2026 (changelog Meta, páginas de referência de webhooks)

- **IDs de conta:** `messaging_account_id` é o nome vigente; `paid_messaging_account_id` é alias obsoleto (migrar até 31/12/2026). Ver `references/mensagens-e-templates.md`. Webhooks de `account_*` agora são entregues na conta de mensageria (`entry.id` = ID dela) ([Webhooks overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview), lida 21/10/2026).
- **Status (`messages`):** `pricing.subtype = "paid_exempt"` para serviço gratuito de governo/ONG elegível (desde 12/10/2026); Direct Send acrescenta `template_id`; descarte por pacing vem como `failed` com erro `135000` ([Status](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status), lida 21/10/2026).
- **BSUID:** system message `user_changed_user_id` com `system.previous_user_id` e `system.previous_parent_user_id` (desde 11/08/2026); `user_changed_number` também traz os previous. `user_id_update` não é campo assinável. `user_preferences` ganhou `user_id`/`parent_user_id` (17/08/2026). `business_username_updates` ganhou `context: "revoked"` (15/09/2026).
- **Novos campos/páginas:** `template_correct_category_detection` (Direct Send), `account_update.phone_number` (02/10/2026), `landing_page_view` em mensagens de marketing (23/09/2026), webhooks Standby com Meta Business Agent ativo (04/08/2026), mensagens `product` recebidas em interactive (03/08/2026), webhooks de calling roteados pelo Call primary no Conversation Routing (05/10/2026).
- **Lista de campos assináveis hoje** (Overview): `account_alerts`, `account_review_update`, `account_update`, `automatic_events`, `business_capability_update`, `calls`, `history`, `message_template_components_update`, `message_template_quality_update`, `message_template_status_update`, `messages`, `partner_solutions`, `payment_configuration_update`, `phone_number_name_update`, `phone_number_quality_update`, `security`, `smb_app_state_sync`, `smb_message_echoes`, `template_category_update`, `user_preferences`.
- Reply button de Direct Send chega como `type: "button"` (formato template).
- Payload até 3 MB; retries por até 7 dias para todos os apps assinantes; mTLS suportado.

## Processamento de mensagens

Desempacote `object`, `entry[]`, `changes[]`, `field` e `value`. Em `value`, trate separadamente `messages`, `statuses`, `contacts`, `metadata` e `errors`. O status de saída pode ser `sent`, `delivered`, `read` ou `failed`; uma mensagem recebida e uma confirmação de entrega são eventos diferentes.

Para usernames/BSUID, aceite e persista `user_id` nos contatos e os identificadores BSUID equivalentes em mensagens/status. Não presuma que o número do usuário estará presente: quando o usuário usa username, o telefone pode não ser entregue. Em status `failed`, o bloco `contacts` pode faltar; modele campos como opcionais e correlacione com o destinatário original.
