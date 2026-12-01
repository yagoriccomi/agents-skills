<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding -->
WhatsApp Business Platform

Was this helpful?

# Onboarding changes

Updated: Oct 27, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding.md)

With the new account model, standard onboarding flows automatically create a separate Messaging account per partner and return the ID in the existing WABA ID field. WhatsApp Business app [coexistence onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) is an exception. For coexistence, Meta converts the existing WhatsApp Business account into a backward-compatible Messaging account and shares that account and the associated WhatsApp account with your partner business. No partner-specific Messaging account is created.

## Embedded Signup

Under the new account model, Embedded Signup flows reflect the following changes:

- “WhatsApp Business account” and “Messaging Account” appear in Embedded Signup screens and in Meta Business Suite for onboarded clients
- Standard onboarding creates a WhatsApp account and a Messaging account when a client completes the flow. Coexistence converts the client’s existing WhatsApp Business account into a Messaging account instead.
- In Embedded Signup v5, WhatsApp account IDs start appearing in the `primary_waac_ids` array of the [session info](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5#session-info) starting in [Phase 2 — New Graph API version](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/#onboarding-changes-by-phase) (H1 2027). Earlier Embedded Signup versions do not return this field

![Embedded Signup screen showing business asset selection, including business portfolio and WhatsApp account.](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/687037137_1496157952242854_8647551524920721314_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=nO_zPIPqi_YQ7kNvwEHClvB&_nc_oc=AdrIDEmneJri9rzxQA6F17ubsOeNGUMKXuEP8wChhzu8rx6zgvxrzu2FxAB0lqFhQAc&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=4ehV8y6yUbWkRfCmMqYqWw&_nc_ss=7b289&oh=00_AQRUW4eldug8hkhR8xuF5CZzgEfLQyo0AHCGSVt9FaNdhg&oe=6B195258)![Embedded Signup screen showing review of what you will share with the partner, including WhatsApp account and Messaging account access.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/686298255_1496157992242850_7951476350365429832_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=rlWp4pfI6bkQ7kNvwHeiNZZ&_nc_oc=Adra4EgPXQtEdl_jTj1Z6yAjmvvKYl4ag1F43nQfxQKeS2ts-4rekHDTGqUrLUYRiBY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=4ehV8y6yUbWkRfCmMqYqWw&_nc_ss=7b289&oh=00_AQRKv4EUmUOhK-gI_OVgW4FFT6D4FWKHF0SgmxMt8iXVXw&oe=6B1957AE)

![Embedded Signup confirmation screen showing the WhatsApp account and Messaging account that were created.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/684492607_1496157998909516_4234667336711844346_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=YWxGZOYBRfUQ7kNvwHUd40t&_nc_oc=AdoU-IvgAUD7vsJfx38hWR4kdyc1MUn3Qt2Y_nwyfw6qd03UYzuP5Ubtm0P_Xxc1je4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4ehV8y6yUbWkRfCmMqYqWw&_nc_ss=7b289&oh=00_AQSADsuZ5DVuZNU3liuwkfVecVrIL2TLTsoyQ2ZR-7kCNA&oe=6B19333E)

## Partner-initiated account creation

With [partner-initiated account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation), the same asset creation and sharing logic applies. Starting at **Phase 1 — General availability**, when a client accepts the partner’s request to create and share a Messaging account, they must provide a phone number. Adding a phone number is no longer optional.

## Onboarding changes by phase

Onboarding updates roll out in phases. Each phase is additive — your existing integration continues to work without code changes.

| Phase | Timing | What ships | What you need to do |
| --- | --- | --- | --- |
| **Phase 1 — General availability** | H2 2026 | - Standard Embedded Signup creates a separate Messaging account per partner automatically whenever a client completes the onboarding flow. Coexistence converts the client's existing WhatsApp Business account into a Messaging account instead<br>- "Add phone number later" is removed; the flow is phone-number-first<br>- [Partner-initiated account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation): clients must now provide a phone number when accepting a partner's request to create and share a Messaging account<br>- Clients already onboarded with one partner can onboard with a different partner using their existing phone number. In Embedded Signup v5, the `primary_waac_ids` array in the session info stays empty until Phase 2 | No code changes, but `waba_id` in [message events](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) now refers to a Messaging account ID. |
| **Phase 2 — New Graph API version** | H1 2027 | - `primary_waac_ids` (WhatsApp account IDs) now filled in the [Embedded Signup v5 session info](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5#session-info) alongside `phone_number_id`<br>- New Embedded Signup settings allow you to control if and where the Messaging account gets created (details to follow) | - Start capturing `primary_waac_ids` (WhatsApp account IDs) alongside `phone_number_id` (business phone number ID) and `messaging_account_ids` (Messaging account IDs) from the [Embedded Signup v5 session info](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5#session-info)<br>- Can now optionally use WhatsApp account IDs and Messaging account IDs with new Graph API endpoints |
| **Phase 3 — Mandatory transition** | H1 2028 | - All Messages API versions require `messaging_account_id` (`waba_id` value in message events) for [multiple Messaging account scenarios](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/#multiple-messaging-account-scenarios)<br>- All APIs that target a phone number ID in the endpoint path, or accept a phone number ID as a query parameter, now must use the ID of the WhatsApp account (WAAC) that holds that phone number instead | Plan engineering work in 2027 to be on the new APIs before this date. |

## Learn more

- [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/) — overview of the new account model
- [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) — how the new account model affects messaging
- [Embedded Signup overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview/) — current Embedded Signup documentation

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *