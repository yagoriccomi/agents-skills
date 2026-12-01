# Recursos avançados

| Recurso | Referência viva |
| --- | --- |
| Groups | https://developers.facebook.com/documentation/business-messaging/whatsapp/groups |
| Calling | https://developers.facebook.com/documentation/business-messaging/whatsapp/calling |
| Catalog messages | https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products |
| Payments / Checkout (Índia, gateways) | https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg |
| Payments Brasil: Pix offsite, pagamento em um clique, Payment request CTA, Orders | https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix |
| Conversation Routing | https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview |
| Novo modelo de contas (WAAC + Messaging account) | https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/ |
| Números de telefone: conversational components, AI-enabled numbers | https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/conversational-components |
| Marketing Messages API | https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview |
| Direct Send API | https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send |
| Direct Send: envio, tipos, limites e integridade | https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/send-utility-and-authentication-messages |
| In-App Signup (opt-in por deep link) | https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup |
| Business-scoped user IDs (BSUID) | https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids |
| Migração de moeda/faturamento de WABA | https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency |
| Click-to-WhatsApp Ads | https://developers.facebook.com/documentation/business-messaging/whatsapp/click-to-whatsapp-ads |

Para cada recurso, confirme disponibilidade geográfica, permissões, versão, produto de cobrança, limites, webhooks e pré-requisitos. APIs de Ads/Conversions são produtos Meta relacionados, mas não substituem a referência da WhatsApp Business Platform.

## Atualização de 21/10/2026

Consulta feita em 21/10/2026 nas páginas oficiais (`.md`) e no changelog até 20/10/2026. Entrada por entrada em `changelog-e-delta-2026-10-21.md`. Tudo abaixo é condicional: confirme a página viva.

### Groups API

Fonte: [Groups API](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups).

- Elegibilidade: aberta a todas as empresas com **Official Business Account (OBA)**. Não disponível para números do app WhatsApp Business nem para números em Multi-solution Conversations.
- Limites de visão geral: máx. 8 participantes por grupo; até 10.000 grupos por número; 1 empresa Cloud API por grupo. Tipos suportados: texto, mídia e templates de texto/mídia. Não suportados: chamadas (Calling API não funciona em grupos), mensagens temporárias, visualização única, autenticação, commerce e interativas; também não editar/apagar mensagem nem ocultar lista de participantes.
- Novo em 15/10/2026: marcar mensagem de grupo como lida, com a mesma requisição de mensagens individuais e o `message.id` do webhook. Não marca as anteriores; marque cada mensagem. [Mark as read](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/mark-message-as-read#mark-a-group-message-as-read).
- Cobrança por mensagem; o webhook de status e o de pricing ganharam valores de camada gratuita/paga em 10/09/2026 ([Groups pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/pricing)). Métricas de performance não existem para templates usados em grupos: crie templates próprios para grupos.

### Calling

Fonte: [Calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling), [SIP](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip), [Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing), [Permissões](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions).

- SIP: com SIP ativo não se usam endpoints Graph de calling e, por padrão, os webhooks de chamada não são enviados (dá para habilitá-los). Desde 09/10/2026 a lista de IPs permitidos é obrigatória para sinalização e mídia (o mTLS dos webhooks não vale para SIP); regra de firewall pelo IP de origem do pacote, não por cabeçalho `Via`. Desde 22/09/2026: Meta usa mTLS só como cliente TLS (cert. `client.sip.fbclientcerts.com`), nunca como servidor.
- Permissão do usuário: desde 03/11/2025 existe permissão permanente (além da temporária de 7 dias). Limite de 100 chamadas conectadas por 24 horas por par empresa-usuário; só em regiões com chamadas iniciadas pela empresa.
- Preço: chamadas iniciadas pelo usuário são gratuitas; cobrança por pulsos de 6 segundos, país e faixa de volume. Tarifas de 01/10/2026 (16 moedas) separam 9 mercados de “Rest of”, sem mudar valores (11/09/2026). Exige meio de pagamento válido.
- Gravação e transcrição: problema conhecido (31/08/2026) de corte se o usuário trocar de rede; correção em rollout.
- Direct Send ganhou botão Call on WhatsApp (30/07/2026). Para mensagens e chamadas no mesmo número, a Meta recomenda o novo modelo de contas (16/09/2026).

### Catálogo

Fonte: [Share products](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products), [Receive responses](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/receive-responses).

- Formas de compartilhar: catalog messages e templates, catalog link messages (wa.me), checkout button templates (só Índia), single-product e multi-product messages (e templates).
- Novo em 03/08/2026: mensagens de produto **recebidas** documentadas na referência do webhook de mensagens interativas. O catálogo agora pertence à WhatsApp account (WAAC) no novo modelo de contas. Sem outra mudança de catálogo no changelog de 13/07 a 20/10/2026.

### Pagamentos

Fonte: [Offsite Pix](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix), [Payment request CTA](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta), [One-click payments](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/one-click-payments), [Orders](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders).

- **Pix com redirect (16/10/2026):** em `pix_dynamic_code`, o campo opcional `flow_type` aceita `APPSWITCH` (comprador escolhe o banco no WhatsApp e autoriza no app do banco) ou `COPYPASTE`/ausente (copia e cola). O restante do payload não muda; você segue confirmando o pagamento e enviando `order_status`. Na página consultada, `APPSWITCH` ainda exige onboarding manual ou inscrição no Meta Business Agent; renderiza só no app Android/iOS, em conversas 1:1, para compradores elegíveis; os demais (Web, Desktop, app WhatsApp Business, banco indisponível) recebem copia e cola da mesma mensagem. Uma tentativa por pedido.
- **Payment request CTA (05/10/2026):** adiciona `offsite_card_pay` (um clique) e os campos `currency` e `total_amount` (obrigatórios no um clique, opcionais no Pix, não usados em Boleto e Payment Link).
- **Orders (10/09/2026):** `payment_settings.type` lista `offsite_card_pay`, `pix_dynamic_code`, `payment_link` e `boleto`. Pagamento em um clique: página marca como não pública e só para empresas e compradores do Brasil (fale com o Solution Partner).
- Índia: gateways de pagamento em `payments-in/pg`; Prepaid billing (UPI) em [Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/prepaid-billing) (08/09/2026), erro `131042`.

### Conversation Routing

Fonte: [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview), [Routing roles](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/). Documentação nova desde 23/09/2026.

- Decide qual responder recebe cada mensagem recebida quando mais de um está na mesma conta, por **entry point**. Não se ativa por API: vale quando há mais de um responder e o negócio criou a configuração; a configuração é apagada se sobrar menos de dois responders.
- Papéis: `customer_service`, `marketing`, `utility`, `ctwa`, `calls` (Call primary, 05/10), `escalation`, `ai_agent` (hoje Meta Business Agent; não configurável pelo negócio). Standby partner recebe cópia sem poder responder.
- Routing Roles API (12/10): `GET /<PHONE_NUMBER_ID>/routing_roles` retorna `roles` e `is_standby`, só os seus próprios papéis; token com `whatsapp_business_messaging` ou `whatsapp_business_management`; o número precisa ter Conversation Routing ativo.
- Thread control: `pass`, `release`, `take` retornam `request_id` (25/09); erro `131070` para quem não é dono nem escalation partner (08/10). Com routing ativo, só o Call primary opera chamadas; outros recebem `138038`. Standby, escalation e thread control exigem aceite dos Termos de Meta Business Agents and Platform.

### Novo modelo de contas (account-model-evolution)

Fonte: [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/), [Messaging](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/).

- WABA vira **WhatsApp account (WAAC)** (número, usernames futuros, perfil, catálogos; dona do cliente/desenvolvedor direto) e **Messaging account** (templates, cobrança, webhooks; mantém o ID do WABA). Um número pode ter vários parceiros com cobrança separada, e várias moedas por Messaging account.
- Fases: **Phase 1** GA a partir de 23/09/2026, todas as empresas até meados de outubro (escalonado; WhatsApp Manager pode ainda mostrar a experiência antiga até a migração); **Phase 2** H1 2027, nova versão Graph (exige `messaging_account_id` em multi-conta, IDs de WAAC, tópico de webhook `whatsapp_account`, novas permissões); **Phase 3** H1 2028 (todas as versões exigem; endpoints com `PHONE_NUMBER_ID` no caminho passam a usar o ID da WAAC).
- Phase 1: sem mudanças de código exceto cenários multi-Messaging account. Embedded Signup cria uma Messaging account por parceiro. O PIN 2FA de 6 dígitos é depreciado para números Cloud API elegíveis, em rollout gradual. `paid_messaging_account_id` segue como alias depreciado até 31/12/2026.
- Migração de número entre parceiros não é suportada no novo modelo (18/08/2026); compartilhe a WAAC. Coexistência converte a conta do app em Messaging account retrocompatível (22/09/2026).

### Números de telefone: conversational components e AI-enabled numbers

- [Conversational components](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/conversational-components): ice breakers (até 4 por número, 80 caracteres, sem emoji; o toque dispara webhook comum de mensagem recebida com o texto em `body`; wa.me com texto pré-preenchido dispensa a interface) e comandos (até 30; comando até 32 caracteres, dica até 256; sem emoji). Configuração pelo WhatsApp Manager (Automations) ou pela Conversational Automation API (`POST /<PHONE_NUMBER_ID>/conversational_automation`).
- [AI-enabled numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/ai-enabled-numbers): a URL consta no mapa oficial, mas em 21/10/2026 a página não pôde ser lida (`.md` devolve HTML de erro e o scrape do Firecrawl veio sem conteúdo). Não há detalhes confirmados aqui; leia a página viva no navegador antes de afirmar regras. Contexto confirmado no changelog anterior: conversas de serviço são gratuitas, inclusive em experiências com IA.
