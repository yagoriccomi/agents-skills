# Delta adversarial do changelog — 13 de julho de 2026 (BRT)

Esta referência transforma alterações recentes do [changelog oficial](https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog) em decisões de implementação. Ela não substitui a página viva: disponibilidade, beta, cronograma e preço podem mudar.

## Bloqueadores e migrações

| Tema | Decisão operacional | Fonte primária |
| --- | --- | --- |
| In-App Signup | Não disponibilizar no Brasil. A API cria/consulta/lista/atualiza deep links de opt-in e exige a URL de ToS aprovada em `policy.tos`; URL diferente falha com `2494177`. | [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) |
| Multi-Messaging Account | Código novo usa `messaging_account_id`. O alias `paid_messaging_account_id` está depreciado; migração até 31/12/2026. Em multi-conta, a exigência aumenta nas fases futuras. | [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) |
| BSUID e usernames | Persistir e aceitar BSUID de webhook/consulta como identidade do usuário; não depender de telefone. O ID é escopado ao Business Portfolio. | [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) |
| Moeda/faturamento | A Currency Migration API cria uma WABA clonada e migra ativos; é uma operação de alto impacto, requer confirmação e validação pós-migração. Dados históricos de insights permanecem na WABA antiga. | [Change billing currency](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) |

## Recursos recentes

- **Direct Send API — beta aberto:** mensagens de utility/authentication iniciadas pela empresa sem pré-criação manual do template. O endpoint continua sendo `/{PHONE_NUMBER_ID}/messages`; a Meta faz associação, fallback e criação posterior de template. Consulte [guia](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send), [limites](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits) e [integridade](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/integrity-and-content-guidelines) antes de ativar.
- **`REQUEST_CONTACT_INFO`:** pode ser usado para pedir o telefone em templates utility/marketing ou em mensagem interativa. Confirme o payload atual na página BSUID.
- **Flows:** se o Flow usar endpoint de dados, verifique a versão Data API e os requisitos de segurança atuais; não replique exemplos antigos com `data_channel_uri` depreciado.

## Checagem antes de produção

1. Rode `scripts/consultar-changelog.sh` e registre a data.
2. Revalide a URL viva do recurso e a versão Graph indicada na própria página.
3. Para beta, geografia, preço, limite ou transição futura, trate o resultado como condicional e não deduza disponibilidade por uma rota existir.
4. Atualize snapshots com `scripts/atualizar-catalogo.sh` (ou `--full`) e execute `scripts/validar-cobertura.sh`.
