# Arquitetura e autenticação

Fonte primária: [Get Started](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started), [Access Tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens), [Permissions](https://developers.facebook.com/documentation/business-messaging/whatsapp/permissions) e [About the Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform).

## Modelo de recursos

- **Business Portfolio**: contêiner empresarial e de ativos.
- **WABA**: WhatsApp Business Account que possui números, templates e configurações.
- **Business phone number**: número conectado ao WABA; as mensagens normalmente usam `PHONE_NUMBER_ID` no caminho.
- **Messaging Account**: conta de mensageria associada a um app. Um número pode ter mais de uma; em cenários multi-conta, ela define faturamento e analytics da chamada.
- **App**: aplicação Meta que recebe permissões, configura webhooks e emite tokens.
- **Usuário do WhatsApp**: destinatário/remetente; não confundir com o usuário Meta que concede o token.

## Tokens

| Cenário | Token recomendado |
| --- | --- |
| Teste inicial no App Dashboard | User access token temporário |
| Empresa acessando os próprios ativos | System User access token |
| Tech Provider ou Solution Partner acessando clientes onboarded | Business Integration System User access token |

Em chamadas, use `Authorization: Bearer <ACCESS_TOKEN>`. Trate token como opaco: não decodifique, não imponha tamanho fixo e não o coloque em log ou URL. Use `debug_token` para verificar validade e escopos, sem imprimir o valor do token.

## Permissões centrais

- `whatsapp_business_messaging`: envio de qualquer tipo de mensagem e webhooks de mensagens/status.
- `whatsapp_business_management`: metadados da WABA, templates, números, analytics e webhooks administrativos.
- `business_management`: acesso programático ao Business Portfolio quando realmente necessário.
- `whatsapp_business_manage_events`: Marketing Messages API em conjunto com Conversions API.
- `ads_read`: métricas de conversão quando Marketing Messages API usa Insights API.

Para acesso a dados de clientes via parceiro, verifique Advanced Access e App Review. A falta de acesso ao ativo pode produzir erro Graph `200`, que não é o mesmo que HTTP 200.

## IDs e ambiente

Guarde separadamente `APP_ID`, `WABA_ID`, `PHONE_NUMBER_ID`, `BUSINESS_ID`, `MESSAGE_ID`/`wamid` e identificadores de Flow. Use variáveis de ambiente e permita que a versão da API seja configurada. O padrão desta skill é `v26.0` (Graph lançada em 29/07/2026), mas não fixe nenhuma versão como universal: a referência de cada produto aponta sua versão de contrato (hoje v23/v24/v25) e os contratos locais ainda são v25. Ver `references/versoes.md`.

## Evolução de conta e Messaging Account

Consulte [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) antes de atender múltiplos parceiros ou múltiplas contas no mesmo número.

- Se o app tiver acesso a mais de uma Messaging Account no mesmo número, inclua `messaging_account_id` no corpo de mensagens e nas chamadas que a referência indicar.
- `paid_messaging_account_id` é somente um alias retrocompatível, está depreciado e deve ser migrado até **31 de dezembro de 2026**. Se ambos forem enviados, `messaging_account_id` prevalece.
- Na nova versão Graph prevista para H1 2027 (Phase 2), a omissão de `messaging_account_id` em cenários multi-conta passa a ser rejeitada; a transição obrigatória para todas as versões está prevista para H1 2028 (Phase 3), quando os endpoints que usam `PHONE_NUMBER_ID` no caminho passam a exigir o ID da WhatsApp account (WAAC). Trate esses marcos como sujeitos ao changelog vivo.

### Novo modelo de contas (atualização de 21/10/2026)

Fonte: [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/) (changelog de 22/09/2026). O WABA se divide em **WhatsApp account (WAAC)**, dona de número de telefone, perfil e catálogos, e **Messaging account**, dona de templates, cobrança, analytics e assinaturas de webhook (mantém o ID do WABA). A Phase 1 (disponibilidade geral) começou em 23/09/2026 e chega a todas as empresas até meados de outubro de 2026, de forma escalonada. IDs, endpoints e tokens existentes continuam funcionando. Detalhes e fases em `references/recursos-avancados.md`.
