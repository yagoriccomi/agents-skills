# Mensagens, mídia e templates

Fontes primárias: [Send Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages), [Templates Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview), [Template Components](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components) e [Media API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/media/media-api).

## Rota central

O envio usa `POST /{Version}/{Phone-Number-ID}/messages` (exemplo: `https://graph.facebook.com/v26.0/{Phone-Number-ID}/messages`; v26.0 é o padrão desde 29/07/2026; contratos OpenAPI v26 ainda não publicados, os v25 são os mais recentes). O corpo deve declarar `messaging_product: "whatsapp"`, destinatário, `type` e o objeto correspondente. A documentação viva define os campos permitidos e as restrições de cada tipo.

Tipos documentados no acervo local incluem texto, imagem, áudio, vídeo, documento, sticker, contatos, localização, reação, botões de resposta, listas interativas, templates e mensagens de catálogo. Não reaproveite o schema de um tipo em outro.

## Destinatário e Business-scoped user ID (BSUID)

O identificador estável do usuário pode chegar como BSUID, inclusive quando o telefone não vier no webhook. Integrações diretas e parceiros devem persistir e aceitar esse identificador, respeitando seu escopo por Business Portfolio. Consulte [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) antes de alterar seu modelo de contatos. Algumas authentication templates (one-tap, zero-tap e copy-code) ainda exigem telefone.

## Direct Send (utility em GA desde 31/07/2026; authentication em beta)

Fontes (lidas em 21/10/2026): [Direct Send](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send), [Supported message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types), [Supported features and limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits), [API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/api-reference), [Integrity and content guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/integrity-and-content-guidelines).

Usa o mesmo `POST /v26.0/{Phone-Number-ID}/messages`, com o campo `category` (`utility` ou `authentication`) no corpo, sem pré-criar template. Se a mensagem casa com template existente, ele é usado; se não, sai por template de fallback e a Meta cria um template novo de forma assíncrona (conteúdo sem PII, idioma detectado). Para atribuir a um template específico, informe o nome (ver página Business-named templates).

- **Utility: GA desde 31/07/2026.** Autenticação com Direct Send continua em beta (confirmado na página de 21/10/2026).
- **Elegibilidade (desde 08/10/2026):** portfolios com limite de mensagens de 100.000 ou ilimitado são, em geral, elegíveis a utility. Conta inelegível recebe HTTP 400, código `100` ("Direct Send isn't enabled for this account").
- **OTP interativo (desde 14/10/2026):** `type: "interactive"`, `category: "authentication"`, `interactive.type: "button"`, exatamente um botão `type: "otp"` com `otp.code` (4 a 10 caracteres ASCII alfanuméricos, o mesmo valor isolado no corpo), `otp.otp_type: "copy_code"`, `text` opcional (padrão `Copy Code`, max 25) e `code_expiration_minutes` (1 a 90, padrão 10). Enderece por telefone: BSUID não é aceito (erro `131062`).
- **Botão "Call on WhatsApp" (desde 30/07/2026):** `category: "utility"`, `interactive.type: "voice_call"`, `action.name: "voice_call"`, `parameters.display_text` (max 20, padrão "Call on WhatsApp") e `ttl_minutes` (1 a 43200, padrão 7 dias). Cabeçalho só texto, sem rodapé, um botão por mensagem e sem combinar com CTA URL/reply. Exige calling habilitado (`POST /{Phone-Number-ID}/settings` com `{"calling":{"status":"ENABLED"}}`) e assinatura do campo `calls`; sem isso, erro `138000` (e `138018` ao habilitar sem webhook).
- **Formatos de utility suportados:** texto (sem `preview_url`), CTA URL, reply buttons, mistos CTA+reply (até 10 botões, max 2 CTA, CTA primeiro), TTL customizado, cabeçalhos de imagem/vídeo/documento. Marketing não é suportado.
- **Limites:** corpo 1024, cabeçalho 60, rodapé 60, texto de botão 20.
- **Toque em reply button chega no formato de template:** `type: "button"` com `button.text` e `button.payload` (= `id` que você definiu), não `interactive.button_reply`.
- **Status webhook:** acrescenta `template_id` em `statuses`.
- **Pacing (desde 15/10/2026):** mensagens Direct Send seguem o pacing do portfolio; podem ser retidas ou descartadas, só reportado via webhook de status (`failed`, erro `135000`).
- **Mensagem sinalizada como marketing:** webhook `template_correct_category_detection` (`correct_category` = `MARKETING`); listar com `GET /{WABA_ID}/message_templates?source=AUTO_GENERATED&correct_category=MARKETING`. **Pedido de revisão (desde 20/07/2026)** no Business Support Home > Direct Send template updates ou no WhatsApp Manager; prazo de 60 dias após o aviso, uma revisão por template, sem pausa de envio durante a análise; estados: Available for review, In review, Reversed, Unchanged. Revisão não levanta restrição de conta.
- **Escalonamento por uso indevido:** aviso, rate limit (erro `131064`), restrição de 7 dias, 30 dias, revogação permanente. Outros erros: `139200` (acesso bloqueado), `132015` (template pausado), `132021` (nome de template já existe), `2388330`/`2388318` (não deleta/edita template Direct Send). TTL fora de 30 a 43200 em Direct Send gera `100`.

## Conta de mensageria (`messaging_account_id`)

Fonte: [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging) (lida 21/10/2026). Envie `messaging_account_id` no corpo de `/messages` sempre que o token tiver acesso a mais de uma conta de mensageria no mesmo número; com uma só, omita. Sem ele, em caso ambíguo, a cobrança pode ir para a conta errada ou o pedido ser rejeitado. **`paid_messaging_account_id` é alias obsoleto**: migre até 31/12/2026; se enviar os dois, vale `messaging_account_id`. Obrigatoriedade: opcional na GA (2026), exigida na versão nova do Graph em H1 2027 e em todas as versões em H1 2028.

## Marcar como lida (grupos, desde 15/10/2026)

Mensagens de grupo agora podem ser marcadas como lidas com o mesmo pedido das individuais, usando o `message.id` do webhook. Marcar uma não marca as anteriores do grupo (changelog Meta de 15/10/2026).

## Janela de atendimento

Mensagens não-template dependem da janela de atendimento ao cliente aberta por uma interação recente do usuário. Janela de entrada gratuita (anúncio click-to-WhatsApp) pode ficar aberta até 7 dias em vez de 72 h (desde 28/09/2026), sem cobrança. Desde 01/10/2026 só reação continua gratuita para todos entre as mensagens de serviço; há 1.000 mensagens de serviço gratuitas por mês por número, e governos/ONGs elegíveis seguem isentos até 31/12/2027 ([Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)). Fora dela, use template aprovado e adequado ao caso. O fato de uma mensagem ter sido aceita pelo endpoint não garante entrega, qualidade ou cobrança zero.

## Templates

Templates são criados, classificados, revisados, versionados e monitorados na conta. Valide categoria, idioma, componentes, variáveis, mídia de cabeçalho, botões e status antes de enviar. A categoria e o país do destinatário podem afetar preço e qualidade. Templates rejeitados, pausados ou com feedback negativo não devem ser forçados por retry cego.

- **Revisão:** decisão em até 24 h; webhook `message_template_status_update`. Rejeitado: edite e reenvie ou apele (apelação exige amostra) ([Template review](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review), lida 21/10/2026).
- **Categoria (desde 15/09/2026):** template cuja categoria foi confirmada em revisão continua sujeito a atualização automática se as mensagens enviadas não cumprirem as diretrizes ([Template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#automatic-category-updates)). Webhook `template_category_update` avisa mudanças.
- **Arquivamento:** inativos há 12 meses ou mais são arquivados automaticamente (sem opt-out) e apagados 28 dias depois. `POST /{WABA_ID}/message_templates/archive` e `/unarchive` com `hsm_ids` (até 100 IDs); só aprovados ou rejeitados podem ser arquivados; unarchive restaura o status anterior e zera o relógio. Webhook `message_template_status_update` em cada mudança ([Template archival](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-archival), lida 21/10/2026).
- **Roteamento de templates de marketing (desde 24/09/2026):** mantenha o mapa template-categoria e escolha o endpoint de envio conforme a categoria ([Route template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/route-template-messages)).
- **Max price em marketing (beta aberto desde 01/10/2026):** `optimization_spec` com `bid_amount`/`bid_strategy` (ambos `null` volta ao preço de tabela); `bid_country_multiplier_overrides` até 240 países por template (desde 19/10/2026; eram 50); `source_template_id` duplica template aprovado com novo preço (desde 17/07/2026); erro `131065` em países sem suporte ([Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing), changelog Meta). Não li essas páginas diretamente: [inferido] do changelog.

## Mídia

Para mídia reutilizável, considere o ciclo de upload, obtenção de `media_id`, envio, download autenticado e remoção. Não trate URL de download como permanente. Guarde somente o ID e a retenção necessária; não registre conteúdo sensível.

## Retentativas

Faça retry limitado apenas para falhas transitórias e respeite o código Graph, headers e limites. Não repita automaticamente mensagens de negócio após timeout sem uma estratégia de idempotência/consulta de status, pois isso pode duplicar comunicação.
