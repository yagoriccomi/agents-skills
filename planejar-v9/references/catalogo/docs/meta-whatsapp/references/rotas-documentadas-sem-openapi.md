# Rotas recentes documentadas sem OpenAPI amplo v25

O repositório oficial `facebook/openapi` não disponibiliza um contrato amplo v25 para a Business Platform. Esta tabela cobre rotas recentes cuja fonte é uma página oficial viva, não um YAML. Não as misture silenciosamente com as rotas geradas em `rotas.md`.

| Método | Caminho | Uso | Fonte |
| --- | --- | --- | --- |
| `POST` | `/{PHONE_NUMBER_ID}/messages` | Direct Send de utility/authentication com `category`; beta. | [Direct Send API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/api-reference) |
| `POST` | `/{WABA_ID}/message_samples` | Enviar payloads de exemplo para onboarding/classificação do Direct Send. | [Direct Send API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/api-reference) |
| `GET` | `/{WABA_ID}/message_templates` | Consultar templates auto-gerados do Direct Send; use os filtros documentados. | [Direct Send API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/api-reference) |
| `POST` | `/{WABA_ID}/signups` | Criar deep link de opt-in pelo In-App Signup. Indisponível no Brasil na disponibilidade atual. | [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) |
| `GET` | `/{WABA_ID}/signups` | Listar signups com paginação. | [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) |
| `GET` | `/signups/{SIGNUP_ID}` | Obter detalhes de um signup. | [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) |
| `POST` | `/signups/{SIGNUP_ID}` | Atualizar metadados ou desabilitar um signup. | [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) |
| `POST` | `/{WABA_ID}/set_payment_method_migration_intent` | Iniciar clone/migração de moeda ou método de pagamento da WABA. Alto impacto. | [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) |
| `GET` | `/{MIGRATION_ID}` | Consultar estado da migração até `READY_TO_COMPLETE` ou `COMPLETED`. | [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) |
| `POST` | `/{MIGRATION_ID}/resume_migration` | Concluir migração e trocar os números para a WABA nova. Exige confirmação explícita. | [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) |

Antes de gerar código, confirme versão Graph, permissões, geografia, beta e campos na URL da última coluna. Registre a data de verificação.
