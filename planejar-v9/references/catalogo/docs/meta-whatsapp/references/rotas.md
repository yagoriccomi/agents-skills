# Catálogo de rotas REST

> Índice gerado dos OpenAPI oficiais da Meta. A versão de execução padrão é `v26.0`, mas os contratos OpenAPI da Meta disponíveis neste acervo ainda são v25.0 (e um inventário amplo em v23); a Meta não publicou os `v26.0.openapi.yaml`. Cada linha informa sua fonte e versão real; confirme a referência viva antes de implementar.

- Caminhos únicos: **78**
- Operações únicas: **113**
- Versão padrão: `v26.0`
- Gerado em: `2026-11-19T16:34:46+00:00`

## Especificações locais

| Arquivo | Versão | Caminhos | Operações |
| --- | --- | ---: | ---: |
| `business-client-whatsapp-business-accounts-api_v25.0.yaml` | `v25.0` | 1 | 1 |
| `business-messaging-api_v23.0.yaml` | `v23.0` | 78 | 113 |
| `business-owned-whatsapp-business-accounts_v25.0.yaml` | `v25.0` | 1 | 1 |
| `webhooks-whatsapp-incoming-webhook-payload_v25.0.yaml` | `v25.0` | 1 | 1 |
| `whatsapp-business-account-subscribed-apps-api_v25.0.yaml` | `v25.0` | 1 | 3 |
| `whatsapp-business-phone-number-message-api_v25.0.yaml` | `v25.0` | 1 | 1 |

## Operações deduplicadas

| Método | Caminho | Operação | Versão | Fonte |
| --- | --- | --- | --- | --- |
| `POST` | `/whatsapp/webhooks` | `—` | `v25.0` | `webhooks-whatsapp-incoming-webhook-payload_v25.0.yaml` |
| `GET` | `/{Version}/{Application-ID}/connected_client_businesses` | `getConnectedClientBusinesses` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Application-ID}/whatsapp_business_solution` | `createWhatsAppBusinessSolution` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Application-ID}/whatsapp_business_solutions` | `getApplicationWhatsAppBusinessSolutions` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Business-ID}` | `getBusinessPortfolioSpecificFields` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Business-ID}/add_phone_numbers` | `addPhoneNumbers` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Business-ID}/client_whatsapp_business_accounts` | `getClientWhatsAppBusinessAccounts` | `v25.0` | `business-client-whatsapp-business-accounts-api_v25.0.yaml` |
| `GET` | `/{Version}/{Business-ID}/extendedcredits` | `getCreditLines` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Business-ID}/onboard_partners_to_mm_lite` | `onboardPartnersToMMLite` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Business-ID}/owned_whatsapp_business_accounts` | `getOwnedWhatsAppBusinessAccounts` | `v25.0` | `business-owned-whatsapp-business-accounts_v25.0.yaml` |
| `GET` | `/{Version}/{Business-ID}/preverified_numbers` | `getPreVerifiedPhoneNumbers` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Business-ID}/share_preverified_numbers` | `sharePreVerifiedPhoneNumber` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{Flow-ID}` | `deleteFlow` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Flow-ID}` | `getFlow` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Flow-ID}` | `updateFlowMetadata` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Flow-ID}/assets` | `listAssetsGetFlowJsonUrl` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Flow-ID}/assets` | `updateFlowJson` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Flow-ID}/deprecate` | `deprecateFlow` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Flow-ID}/publish` | `publishFlow` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{Media-ID}` | `deleteMedia` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Media-ID}` | `retrieveMediaUrl` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Media-URL}` | `downloadMedia` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Message-History-ID}/events` | `getMessageHistoryEvents` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Migration-Intent-ID}` | `getMigrationIntentDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{OBO-Mobility-Intent-ID}` | `getOBOMobilityIntent` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}` | `getPhoneNumberById` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}` | `updatePhoneNumberStatus` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{Phone-Number-ID}/block_users` | `unblockUserS` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/block_users` | `getBlockedUsers` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/block_users` | `blockUserS` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/business_compliance_info` | `getBusinessComplianceInfo` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/business_compliance_info` | `updateBusinessComplianceInfo` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/call_permissions` | `checkCallPermissions` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/calls` | `manageCalls` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/conversational_automation` | `configureConversationalAutomation` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/deregister` | `deregisterPhoneNumber` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/groups` | `getActiveGroups` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/groups` | `createGroup` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/marketing_messages` | `sendMarketingMessage` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/media` | `uploadImage` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/message_history` | `getMessageHistory` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/message_qrdls` | `listAllQrCodes` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/message_qrdls` | `createOrUpdateQrCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{Phone-Number-ID}/message_qrdls/{QR-Code-ID}` | `deleteIndividualQrCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/message_qrdls/{QR-Code-ID}` | `getIndividualQrCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/messages` | `sendMessage` | `v25.0` | `whatsapp-business-phone-number-message-api_v25.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/messages_encrypted` | `sendEncryptedMessage` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/official_business_account` | `getOfficialBusinessAccountStatus` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/official_business_account` | `GraphWhatsAppBusinessAccountToNumberCurrentStatusOfficialBusinessAccountPost` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/register` | `registerWhatsAppBusinessPhoneNumber` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/request_code` | `requestVerificationCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/settings` | `getPhoneNumberSettings` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/settings` | `updatePhoneNumberSettings` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/verify_code` | `verifyPhoneNumberCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/whatsapp_business_encryption` | `getBusinessEncryptionPublicKey` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/whatsapp_business_encryption` | `setBusinessEncryptionPublicKey` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/whatsapp_business_profile` | `getWhatsAppBusinessProfile` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/whatsapp_business_profile` | `updateWhatsAppBusinessProfileInformation` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Phone-Number-ID}/whatsapp_commerce_settings` | `getCommerceSettings` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Phone-Number-ID}/whatsapp_commerce_settings` | `setOrUpdateCommerceSettings` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{Pre-Verified-Phone-Number-ID}` | `deletePreVerifiedPhoneNumber` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Pre-Verified-Phone-Number-ID}` | `getPreVerifiedPhoneNumberDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Pre-Verified-Phone-Number-ID}/partners` | `getPreVerifiedPhoneNumberPartners` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Pre-Verified-Phone-Number-ID}/request_code` | `requestPreVerifiedPhoneNumberCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Pre-Verified-Phone-Number-ID}/verify_code` | `verifyPreVerifiedPhoneNumberCode` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Solution-ID}` | `getSolutionDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Solution-ID}/accept` | `acceptWhatsAppBusinessSolution` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Solution-ID}/accept_deactivation_request` | `acceptWhatsAppBusinessSolutionDeactivationRequest` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{Solution-ID}/access_token` | `getSolutionAccessToken` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Solution-ID}/reject` | `rejectSolutionRequest` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Solution-ID}/reject_deactivation_request` | `rejectSolutionDeactivationRequest` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{Solution-ID}/send_deactivation_request` | `sendSolutionDeactivationRequest` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{TEMPLATE_ID}` | `getTemplateByIdDefaultFields` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{TEMPLATE_ID}` | `editTemplate` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{User-ID}/assigned_whatsapp_business_accounts` | `getAssignedWhatsAppBusinessAccounts` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-Bot-ID}` | `getWhatsAppBusinessBotDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}` | `getWhatsAppBusinessAccountDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}` | `updateWhatsAppBusinessAccount` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/activities` | `getWhatsAppBusinessAccountActivities` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/flows` | `listFlows` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/flows` | `createFlow` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/in_progress_onbehalf_request` | `getInProgressOnBehalfRequests` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{WABA-ID}/message_templates` | `deleteTemplateByName` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/message_templates` | `getTemplateByNameDefaultFields` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/message_templates` | `createAuthenticationTemplateWOtpCopyCodeButton` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/migrate_flows` | `migrateFlows` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/obo_mobility_intent` | `createOBOMobilityIntent` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/phone_numbers` | `getWhatsAppBusinessAccountPhoneNumbers` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/phone_numbers` | `createWhatsAppBusinessAccountPhoneNumber` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/schedules` | `getWhatsAppBusinessAccountSchedules` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/schedules` | `createWhatsAppBusinessAccountSchedule` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/set_obo_mobility_intent` | `setOBOMobilityIntent` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/set_solution_migration_intent` | `setSolutionMigrationIntent` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/solutions` | `listWabaSolutions` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{WABA-ID}/subscribed_apps` | `unsubscribeFromWabaWebhooks` | `v25.0` | `whatsapp-business-account-subscribed-apps-api_v25.0.yaml` |
| `GET` | `/{Version}/{WABA-ID}/subscribed_apps` | `getAllSubscriptionsForAWaba` | `v25.0` | `whatsapp-business-account-subscribed-apps-api_v25.0.yaml` |
| `POST` | `/{Version}/{WABA-ID}/subscribed_apps` | `subscribeToWabaWebhooks` | `v25.0` | `whatsapp-business-account-subscribed-apps-api_v25.0.yaml` |
| `GET` | `/{Version}/{WhatsApp-Account-Number-ID}` | `getWhatsAppAccountNumberDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{WhatsApp-Business-Account-ID}/assigned_users` | `removeAssignedUser` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WhatsApp-Business-Account-ID}/assigned_users` | `getAssignedUsers` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WhatsApp-Business-Account-ID}/assigned_users` | `addAssignedUser` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{WhatsApp-Business-Profile-ID}` | `getWhatsAppBusinessProfileDetails` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{WhatsApp-Business-Profile-ID}` | `updateWhatsAppBusinessProfile` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{group_id}` | `deleteGroup` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{group_id}` | `getGroupInfo` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{group_id}` | `updateGroupSettings` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{group_id}/invite_link` | `deleteGroupInviteLink` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{group_id}/invite_link` | `createGroupInviteLink` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{group_id}/join_requests` | `rejectJoinRequests` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `GET` | `/{Version}/{group_id}/join_requests` | `getJoinRequests` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{group_id}/join_requests` | `approveJoinRequests` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `DELETE` | `/{Version}/{group_id}/participants` | `removeGroupParticipants` | `v23.0` | `business-messaging-api_v23.0.yaml` |
| `POST` | `/{Version}/{group_id}/participants` | `addGroupParticipants` | `v23.0` | `business-messaging-api_v23.0.yaml` |
