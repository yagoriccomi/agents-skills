<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing -->
WhatsApp Business Platform

Was this helpful?

# Pricing on the WhatsApp Business Platform

Updated: Sep 30, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md)

This page encompasses pricing across Cloud API and the Marketing Messages API for WhatsApp, for the following message categories: Marketing, utility, authentication, service, and Meta Business Agent.

This page reflects pricing updates that became effective as of October 1, 2026 by Messaging account timezone. Full detail on these updates is [below](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#effective-october-1-2026).

## How Meta charges for messages

Effective July 1, 2025 – Meta charges on a **per-message basis**, aligned to industry standards. Meta charges by category–market, and only for messages from businesses to users. Meta does **not** charge for messages from users to businesses.

- Businesses are only charged when a message is _delivered_. Meta does _not_ charge for messages sent.
- Rates for messages vary based on 2 factors: a. the message [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#message-categories) (“category”) and b. the recipient WhatsApp phone number’s [country calling code](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#pricing-regions-on-the-rate-card-country-calling-codes) (“market”).

### Message categories

Meta has 5 different message categories on the WhatsApp Business Platform, with the introduction of Meta Business Agent as of July 1, 2026. A message from a business to a user only has 1 of the 5 categories and thus can only incur up to 1 charge, per the message’s category.

#### Template messages

_Businesses can use template messages to reach out to users_ – **Template messages** (`"type":"template"`) can be delivered at any time. Template messages are categorized into 3 categories, per below; see [template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization) to learn how template message categorization works.

1. **Marketing** – template messages for promotional objectives
2. **Utility** – template messages for transactional or informational objectives
3. **Authentication** – template messages for identity verification objectives

#### Non-template messages

_Businesses can use non-template messages only to respond to users_ – **Non-template messages** (`"type":"text"`, `"type":"image"`, and so on) can only be sent in an open 24-hour [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#customer-service-window-csw), which opens and resets with each user message. Note that a business can also choose to use template messages to respond to users; however, non-template messages _cannot_ be used to reach out to users.

1. **Service** – Any non-template message _not_ powered by the Meta Business Agent Platform. These can be powered by a 3rd-party AI solution or people (like customer service representatives). Message types (outlined in [Send messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types)) include address messages, audio messages, interactive location request messages, and more.
2. **Meta Business Agent** – Any non-template message powered by the Meta Business Agent Platform.

### Charges by message category

#### Charges for marketing, utility, authentication and service messages

- _Charge for_: Delivered message.
- _Meter_: Per message.
- _Rate_: Varies by market, aligned to industry standards. Rates by category vary as well, thus rates vary by market–category.
- _Cost per message_:

  - Utility, authentication, and service: Fixed, per published rates.
  - Marketing: For Cloud API, fixed, per published rates. For Marketing Messages API for WhatsApp, can vary per message if businesses choose to use the [max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing).
- _Volume tiers_: For utility and authentication messages only. Learn more about [volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#volume-tiers-for-utility-and-authentication-messages).
- _Frequency of updates_: Per published pricing calendar.
- _Free messages_: Two instances (all messages in free entry point window; free tier of monthly service messages). Learn more about [when Meta does not charge](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#when-meta-does-not-charge).

#### Charges for Meta Business Agent messages

- _Charge for_: Delivered message.
- _Meter_: Per message, based on one per-token charge that encompasses AI agent processing (token consumption) and message delivery. Meta only charges for input and output tokens and does _not_ charge for cache tokens.
- _Rate_: One global rate of $2.00 USD per 1 million (M) tokens. One message typically consumes 20,000–25,000 tokens, which translates to approximately 4–5 cents (USD) per message.
- _Cost per message_: Varies with complexity. Simple responses consume fewer tokens and cost less; complex responses consume more tokens and cost more.
- _Volume tiers_: Do not apply.
- _Free messages_: Do not apply.

### Pricing example

Below is an example of an interaction between a business and a user. It starts with the business reaching out with a marketing template; using Meta Business Agent to respond to user questions; triggering an escalation to a customer service representative; and ultimately sending an order confirmation, all within one hour. Things to note:

- Meta charges for each message from the business to the user. Since there are 5 delivered messages, there are 5 charges.
- Every message has only one charge, per the category of that message. The “message category” and “charges incurred” columns always align.
- If this had all started with a user messaging a business from an Ad that Clicks to WhatsApp – thus happening in a [free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-window-fep) – 3 of the 5 messages would _not_ be charged. Meta Business Agent remains charged.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Message content** | **Sender** | **Message type** | **Message category** | **Charges incurred** |
| Cart abandonment reminder | Business | Template | Marketing | Marketing |
| “Do you have this in a size Small?” | User | – | – | – |
| Meta-powered response to user’s question | Business | Non-template | Meta Business Agent | Meta Business Agent |
| “Do you have this in white?” | User | – | – | – |
| Meta-powered response to user’s question | Business | Non-template | Meta Business Agent | Meta Business Agent |
| “I’m ready to check-out, but my card is expired” | User | – | – | – |
| _Meta Business Agent hands off to customer service representative_ | – |
| Customer service rep responds to user’s question | Business | Non-template | Service | Service |
| Order confirmation | Business | Template | Utility | Utility |
|  |  |  | **Total charges** | **5 charges** |

### Markets

As of October 1, 2026 – Meta has 47 markets on its rate card. 39 of these represent named countries (like Brazil, Mexico, India) and 8 of these represent regions (like Rest of Latin America). A mapping of these with phone number country calling codes is [below](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#pricing-regions-on-the-rate-card-country-calling-codes). If a business delivers a message to a user in a country that is…

- Named on the rate card → Meta charges that market’s rate
- In a “Rest of” region → Meta charges that region’s rate, across all markets within that region

## What Meta charges for messages

Meta publishes rates for transparency, across all 5 categories x 47 markets. See our [rate cards and volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers).

### Rate cards and volume tiers

Rate cards below reflect our current rates and volume tiers, effective October 1, 2026, based on your Messaging account timezone. Rates are also available interactively on our [WhatsApp Business website⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fplatform-pricing%23rates&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA).

| Currency | Launched in 2026? | **List rates** (CSV) | **Volume tiers for utility and authentication** (CSV) | **List rates and volume tiers** (PDF) |
| --- | --- | --- | --- | --- |
| USD | Available already | [USD list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829311379_1537421421402610_366484812346475911_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DEZUy4sRglp8Q7kNvwEOJIkY%26_nc_oc%3DAdpuclggCJ9yzdBlRANTqzmYz0RHPC3IV13rD65WhXXbPTqjEsidbFWmcZiQxp6LBkM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRwlSVw4ZU_rxZzIkYGkS8eEtc0TCL4dFTMzEvLFo3l2A%26oe%3D6B04EA02&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [USD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830197941_1665057081977768_2267409043178611359_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxjGGRP21QFQQ7kNvwGsiwfi%26_nc_oc%3DAdqHcErS42axw4h2FLM--mFESw-RMZaHCFkJRPOyg0_AtG34axxXGPMqX5_CmMfIDmc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRF4PMpiHHnfAf4PrfJv9mzb7IT5iwN9celOBpo8K_GZw%26oe%3D6B0503D7&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [USD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454456_1096335989550117_8713722417447655185_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DRzy9Uq0sM9wQ7kNvwHwPLuq%26_nc_oc%3DAdqSOxQRKzJAwNGjGh2wbxitCVNKBLS9n_sBKTGQLsT_wAb14lEcLtrsqmV1BlMKjOM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRW49MyUMGP9fswm-lU6jMU7yfWfHIvcZ8WANDkL7hT7A%26oe%3D6B05006A&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| AED | April 1, 2026 | [AED list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829263173_1596473021329937_3163308178380957778_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY5w8pU2zt4MQ7kNvwEOcArv%26_nc_oc%3DAdrORUznCZTj7hXT0BgTWvPt4nAjlILcU1kRQsE1YosF7cIyzco8meceaPJdjFQn7qY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRnCS08tmeapXDeEP_JK-GV1FmYcrRo5vENdg3g-rALCg%26oe%3D6B04DFD5&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [AED volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828552120_1496052882350873_5752346429778386477_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DB25HwlbQTIQQ7kNvwGdNaV2%26_nc_oc%3DAdreXDtMFt-CS88MqB2_SfB8cYky8nr1xrrqHoR3AwliapitaWGA5kj7IY3wYbK21Ak%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRFj9K_FkQKjfO4Mav6QXcAmnnIcEZFMWky42KG18_BoA%26oe%3D6B04E9D3&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [AED rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830729421_2725714994597834_8393010439741345135_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DahH-QgmSPmsQ7kNvwHwGKqv%26_nc_oc%3DAdofH_b8uY54P6R_f5IuKFEb3wrd3oSSLUBY83FlVpFdRPvdahfbM7ugbIdXKoEmzew%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSy-jaYbSNDdP5d64OAnC4b2mjCPUvCYkZJLUfo8HyO8A%26oe%3D6B05022F&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| ARS | April 1, 2026 | [ARS list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160573_2006910680021339_978234198250865501_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dzl6JKzGWbdMQ7kNvwFIw41z%26_nc_oc%3DAdrGrj9O3w4Ri5Jz3gZN95xbT7ts5lLteEkNHCv1aTh4lviJwgKU6ohQL7qUg0TlW4M%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTsLIckl8w4VF5KOEbH8tLywBnp-Spu7A0MFCvE-q5VJw%26oe%3D6B04FD6E&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [ARS volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829518156_1119622100720912_3458855226505096153_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DZfSAjfqOUPsQ7kNvwHWbb8W%26_nc_oc%3DAdpdpcLPcTg2gd8Kgp25qTWUkHEaBHkHZuaQrR0GchBlGeT-yOrTaF47JpBJUTQGj1w%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSSKL-fVuf_Jz7AmcQ1m0Q_wNarqISfGxnEBtErDym-Gw%26oe%3D6B04F19D&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [ARS rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830454442_1450385510485805_7287215990627270236_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D3PdF46Ogv5MQ7kNvwG090Yt%26_nc_oc%3DAdo0xtNGN-ENOzgrhA2sKcZw6bIzaBbULIx9XGlbIVwwXXpm_9RQiFjjqa8CCeZoNMg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTRpIaOBdOgb87Wt-jB9SS23g2wqM3mk_uDacZx4nXAlQ%26oe%3D6B04F8CD&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| AUD | Available already | [AUD list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829508093_1384896203813034_858505145095330958_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D7TOef0La4iMQ7kNvwF3ezg8%26_nc_oc%3DAdpqi0t1Hq8gT_XpHNwckKNT0GNqUmFM04ANVUi9YQFbFaApyOrLrRPttNu5BoGZOec%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSMI7c39LOn2nrXUw6jIRzJO_HXiQPWLe7ehccYo3XPiA%26oe%3D6B04F6E0&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [AUD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830650578_1419245610340245_212332511268909660_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DG0jCWHVTcgIQ7kNvwFyD04X%26_nc_oc%3DAdruALzMH9JbAwPqehXoj9pC3JtrYnBD4PR0FMjNPxkLJ0lFy5itmUEeV53rNbjSdd4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSbK5Pae1vRUYmhDnnPg9fjueZPA41JcQZEOUXVdduCCA%26oe%3D6B04F0AA&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [AUD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828712260_2025281694839995_1390899051075602251_n.pdf%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJnCOA9jDsgQQ7kNvwG-ZxHy%26_nc_oc%3DAdpwifR0M3-y9l2kH47fOZwhAoCi5YtVvlsvmoVoceaJrAG2GBu65McI0wu1GgE34a0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTajN-z0n7hGSi1gpob6P5SFppo0t8GZptzK68eIOcOLA%26oe%3D6B0505CD&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| BRL | July 1, 2026 | [BRL list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829788045_1617107983472492_8786695655875075995_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DY6_-QbE7wwkQ7kNvwGTrr4N%26_nc_oc%3DAdoZR1jE8ZRkm2hIWTv3Tk8AulU7gXeS32vSyVM0UvtifSTGdju-mgQ8bimuvVZMJzo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTWq3chw1n_WD1ZfLr477Oy-MP0c1LGCguKETyLgfMB9w%26oe%3D6B050280&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [BRL volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829269450_2510706652768127_6060894304695032806_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DBk-aW-hxt2EQ7kNvwEtxqw5%26_nc_oc%3DAdoN0xnaYnqR6FFLLGUllWcIKMfLiXRVPz2aD4S6XoPxqVQFduktBIsQvNB0TuodDII%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQiZy4Xpyn-ncA-NEJ1ZlHmJICvBbjED-UHzjvvZhEZbQ%26oe%3D6B04E591&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [BRL rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830934598_2178334613028774_8273312350236532463_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DoVo0GgYj9j8Q7kNvwGVghie%26_nc_oc%3DAdqGsXPk_EqVlRpUXNVnvIaF9gaql8WCiVyy-utEm6PjIqjzSxgQdJf_3ypD6Z8TYxI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRI0VO1SNYkhYLzT6UHcW7ILm6Wjhlm3nbouu4x_k0ZwQ%26oe%3D6B04E25F&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| CLP | April 1, 2026 | [CLP list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829356757_4742038149410784_6145538776563438810_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXTdJ9LTpBUQQ7kNvwGqX3z1%26_nc_oc%3DAdqNvaJ7GR_wocXDLxvSJHm60YAv-OoilzJkzn45-vU1r4NbPNPFoiGtm6A3P4K6WHg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQReNCp1SJE5LYlyD21T323vGXAmLdQdW88B0VoP4rArqg%26oe%3D6B04F438&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [CLP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726017_937708729003310_4155270629725058776_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwuqHPNsqdYYQ7kNvwH5UKNX%26_nc_oc%3DAdqA-h5UJRobHid0IZ0YUGdnDM3SlEfb3fB0ANZtlpP9TP2YwMlPYtGIZXK2ZufOAD8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQAcySpXoSQK0wJztF6zqooPI095PRBU1acJYfusUT51g%26oe%3D6B04D6F8&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [CLP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830272133_1569591571040099_5849596946570095457_n.pdf%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYo_Wj3b_l50Q7kNvwFi3Cov%26_nc_oc%3DAdqbW7sF2GhSXBfU7nk_bA76_Zk3D-zsbgtbGLUcoXv00jpYKt2vfqfHK76irXwWpNU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQS8vpUISiP3FNEMFxbhvRx84iIR4hrt_8Nb5hKRAwk1Gw%26oe%3D6B04D342&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| COP | April 1, 2026 | [COP list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332287_1125232363219907_4843152321873857108_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwrJX69yiUz0Q7kNvwFEHYkw%26_nc_oc%3DAdrBTTqMLOYhbCSzCt727r1qLUkQ2vMZet6GWElfQm-Dl_ehfJfwdPAf-2vJLQ254H8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRiyeayCdtNk1tgiWMjQhCbnvF2-A4nxsPFgTNFy4hDYA%26oe%3D6B04DC61&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [COP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829868149_1127672356467742_6035968734792085419_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DIrz2uj7JcBoQ7kNvwHuBVrm%26_nc_oc%3DAdrvPsUicsfegGiubnuR0hGu9ZmUVMK7-CfpU0RFewE6ChllpWvcX7J5EZ47FgpKiyA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSpnffixBEH6o-ICOcTqAEF7vMOIhD4dqngdIPRxeLZCA%26oe%3D6B04E7E5&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [COP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830068295_2141009673116766_8956279878477999705_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DkGFfcpW6hroQ7kNvwF9FJQu%26_nc_oc%3DAdqoQ-eZc5c7z7kzmuwvHX9nn-jw85Ldvfj2OyuN5nSbatM53p65QSbcj_pnkxgmAls%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTbFbpW3GQrvCGvPe0833KdG8jQzh5lvnJk2QDuQ1VMxQ%26oe%3D6B04DC5A&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| EUR | Available already | [EUR list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829226214_4450806648474572_6038241657831048401_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DRjwrV6a6-McQ7kNvwHqO6MM%26_nc_oc%3DAdqNh_icUArplZNq0i6pfsRVYKIcr6-AN-VPlRyyEqFKZgKgoj7KHqt8GTt-AAP-tiU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRip8J-cxdIGVrxw2E8PUtcgJ7W41gycbto4kj3hpn9Zg%26oe%3D6B04FAD3&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [EUR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829726000_1675503303940933_3335297419383211155_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D88hr3-IWnSMQ7kNvwHjVsoy%26_nc_oc%3DAdrZgwhV_ejiaZZclKqePBQmJ2yF-oFRb4qwzTRfe7oO40QqpUGpp9syEwhaas0U_ss%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSlLjECD0p0u8xySB0K_a7mEF8tTut6_XXLBZ2gGyH8Aw%26oe%3D6B04CE89&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [EUR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831376814_28528769823455562_6254748753759899754_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DaVK6qr4JM2UQ7kNvwExSzIV%26_nc_oc%3DAdoaZns-jU2fGZFL0R_ZFUoxQ-bl4TKrbGotR5K6BJjwwlZKMJj2I4c5dlSex3binyQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQS0iMLPhGEG1jzqyyl5pblbr7fpG6AmpjV8G3Ie1AKn7g%26oe%3D6B04D2CA&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| GBP | Available already | [GBP list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829647835_1516228170522486_6413456748670319811_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DMHfCQv2ChAEQ7kNvwH_NzwD%26_nc_oc%3DAdoMV_CC8IqJJccJu240ATcFqw4n-lkPePp4lpeX51QDcxEMI_zk0ZsIfg3BREkyvlo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQXcm08xcjg86ES8wW67j8AODonZTc5lEvLCvFTxCKi2w%26oe%3D6B04EFF1&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [GBP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829836927_2651395451986632_8887149557831194226_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D4YUIhBxYg-AQ7kNvwESxY9h%26_nc_oc%3DAdppiD54mh2ZbspVcRJ4pOR9aKtxWsxPD_toXv2tkeEcYLOYUnwrMbwnbE0bf3WSmKc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRLdg-sfkAHtnsyYcyY4miXu7gATchzXMO58Tz-FNzq-Q%26oe%3D6B04E789&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [GBP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831208731_1702138875253343_7919864343817330378_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTTazJhJPFkQQ7kNvwEJ0Ly5%26_nc_oc%3DAdonDAkNenK9J9qztkBr7WqNe6dJEUasLOAIKVBu5o0rEycsfLUzkYz-vznDwGYsu4M%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRiZrAvIFoLCwAz6XgRa-uXiiEP8-51LpjtE1sOhUaB7g%26oe%3D6B04ED8C&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| IDR | Available already | [IDR list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829332314_1480654523937471_8585335429658168484_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DJHnnYL64J84Q7kNvwHBMc3R%26_nc_oc%3DAdqEI9ln9E6IXnzdr_HrmkQk7vZP9oTVxmv0cmu4-IMPSCAkhs5aMtsoYzogCKs6xeM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTgy-DYiV1IM_qiJyc0ELyV1QFP_ZCFiaFuMD-gK3Qh6Q%26oe%3D6B04E91E&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [IDR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F833198634_1822773442048161_6238224828055212818_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DBFNAcrTvAHUQ7kNvwHUawSV%26_nc_oc%3DAdoX6J1eM22wYepFvqz1hmqJnAQMRGCKp5qR5Dd3W5xm36CjM9kQH9OlDnikhv1HkK4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTaVicL7RlnxQT3X40gkn3ZRqe3sy4tmz5otjSYxy44GA%26oe%3D6B04F1EB&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [IDR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829433127_1638274981279467_5226767467328989996_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D03z58D3siC0Q7kNvwESgNf7%26_nc_oc%3DAdoAUyUgvWmibz_vHwj6E_UiIccmmPnDM8_TSw3iggsxAuaFyn1XOF5X92f5QTCiPdk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQUKFemdYosH1ojnsJnc-l_TiwuE-1W9JnKqn1j0i63fQ%26oe%3D6B04D079&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| INR | Available already | [INR list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830985615_1819783359150737_3237041219299440415_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvQXr9uwj4r4Q7kNvwHsBb82%26_nc_oc%3DAdpB1_9eJBkoMbmUlNg19peHEm4cys-rZKgnicnFFtUZUZe5jy9CIh1uh7n9iTNvStc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQR-Mip4apsjUVYi-FdAI_fxKjrZ3ZW3LGq2XiZM4g26aA%26oe%3D6B050240&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [INR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828939221_1081733358177980_6811734651913870898_n.csv%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwobaCgtIBUEQ7kNvwHYG51A%26_nc_oc%3DAdogHv1CN6m1vfgRMVcqdzWZt6XSu0JhtoJxyWkh4MCaCwRf0OsgwVM6JKgl7w3CWlI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTda_i8Uedbi6t3cQqsadIyIkU9bPKJF9qQX1HkOIHHyA%26oe%3D6B04ED68&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [INR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_4364654643849500_5602395147012590112_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXUn1LK4bnqcQ7kNvwHEVbEF%26_nc_oc%3DAdruJktlhtg11vCMwSlxp707JIyQhRb72aogMSgJ8amm82Cra59VFt1oQyAnlMesvyo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQT-JThXSIxAf0JyOk0-ilYlIxt1wBncFnnrS2uAB0a_ng%26oe%3D6B04F7BC&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| MXN | January 1, 2026 | [MXN list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830967389_4540205186195913_4590434858195177253_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dbp2zN4wdpnIQ7kNvwHxgpMS%26_nc_oc%3DAdrhs_kklZPFSsDN4xPPHjKFrLsLcC2JI9yP80shkREPrSfuCaYSaafV4aFYM2EoNYQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSb_gitfc53Xgnm2LQaiqc7p1xiHkAg5pNZnqVi9X_hlQ%26oe%3D6B04F143&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [MXN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830612861_1083956194236636_9141273041878337366_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DFgK3P2uoN-AQ7kNvwH2ibdI%26_nc_oc%3DAdoXDazDGnonUfD39SGNaphWIKzwzJiXUmJ2e2Hhvsfk8mpEHpkNCD-1Rb_O8GpsdQ8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQEhV-MSX_eble_QL5qNDwFUikNlKM0ViEJHErs4aZ6RA%26oe%3D6B050679&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [MXN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F832818264_1081835024637449_8937940046145017581_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DWNTMcoye5akQ7kNvwFABT-a%26_nc_oc%3DAdrq-agbXvzRCCZjGAN9rqf5H5r-2KjlsCKY-NmEOgzjQHTA008bFI078eBpPcZIPUw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTwEOaM_HMQHrm4zFvt1QA1saUx0hEq1nQOB4bE_Udrtw%26oe%3D6B04D589&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| MYR | April 1, 2026 | [MYR list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829459472_4312562915554138_5347302863598306308_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQIV9mmNe19oQ7kNvwHjyZzX%26_nc_oc%3DAdrGMcbTqN0yud2joI-IbsqTcXCeU69uf742ksqJTyaO8gMm5n_CTlbOhvN433Ia6wc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRTrUZszNkpRdWRiZRWdWFF3AoQo0r61zvdAiuFKPEukA%26oe%3D6B04F375&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [MYR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829340310_1088117980276431_2241806724073920111_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DlBPTKe7nO4gQ7kNvwEVpq5b%26_nc_oc%3DAdqiaaClDur3PPEhuNoQg8oxXVNCbuLzO6rhGiL0ITEnICIcafm6BaYAR96DuOMyzgg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSLX0HlqMtMrC2_urKu6fcl8cfus6GmJhZIv1HByRUDHw%26oe%3D6B050486&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [MYR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830695435_2936733966659954_20913827016043950_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D2Ur46qQwBQkQ7kNvwEPtJxI%26_nc_oc%3DAdrQGGmf-idIl1EDXyPCQLjchDXIhA9yGAiftQudL4T5FqVV2YIfspPJQs0oG3Q5BhE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSCXXXklW2d5rHIn_0Z5Fzgv2eRTfLPmRjAX-DGWYsv-g%26oe%3D6B04DE61&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| PEN | April 1, 2026 | [PEN list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F831118726_1563455772189292_3875474049549378352_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwpXcXo7BqxsQ7kNvwGY7qyB%26_nc_oc%3DAdpmP4P_5SeGrYrj9EwTbxepfW0jIoTIHVYGNjCM0cxYjq-LN7UUVvGgTeewUJwnE7A%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQ4Wne7korJApedLhhDuhhEM5aTJHWgjCG0rbBewN2t2A%26oe%3D6B04DAE3&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [PEN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F830160569_1639433087814083_8972753349680790804_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DoYlwA4XvbeUQ7kNvwGPDXnQ%26_nc_oc%3DAdpi1C6EOEjwxqV5IV7YvSq7iT64TChPLsj8j9mLv4kCMfnuaQsu2wveLHjnPgav8Bo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQRLLKzqbGF0I7wtVrqEDANWBY7ijjpTxDG5SNoenFzC1Q%26oe%3D6B04D783&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [PEN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829672204_1002965762820395_8354597356625525706_n.pdf%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D8jGEJ0df_LIQ7kNvwHzrVj2%26_nc_oc%3DAdqtJBbmt3wlBhpKi1ubgNqibUl1rlK8fAl9F42-AzhhCSS78cINThmMncI-O91yKg4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQR-buyKm1u_fRXXH_bZ6Kc4O5qyNU4WMIa8xGSV_6bLDw%26oe%3D6B04D8F2&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| SAR | April 1, 2026 | [SAR list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828598234_840337999135829_8964643964056011274_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9hzcDde7jQUQ7kNvwF2pSRI%26_nc_oc%3DAdrjBMUcBBn2uk6tPf5V4-n9ESWjjk1i7foSRSr637JaRcAQUL3xlBkAdDuY2bbhXR0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQTQHhvtBxbyC7uT4YBW9ri6HXy4C-tb86CkIZyQzbiFWg%26oe%3D6B04FCFA&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [SAR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829658471_1101547609037868_7830325607858264015_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxuwZAoWTIGAQ7kNvwFHxWkJ%26_nc_oc%3DAdoc8Smc0Q90xd0mKMguFA0yJ7puHrGULeTBR0phbyOKTTeALKKAX4ob5635LKTXFng%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSHrKFvcO0fpyvT-bYeWTINmPNsF4jkBccBvb5tawBcUw%26oe%3D6B04FCC5&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [SAR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895980_2323618741809185_6433162604758980479_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D9zo5NdQlJ_IQ7kNvwGTENUd%26_nc_oc%3DAdqEBQlqDYoVa8rAGzQ9srrPlzPqT4Vjio0_-01ClW_OzWaCA2npitv88lPMJzMmW_8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQZCAqEJhzH5rIaAhxGUYZV88MxUjkYwHsijDltrx2dpA%26oe%3D6B04E9CB&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |
| SGD | April 1, 2026 | [SGD list rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F828895985_4476907829250752_8363911455886907179_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D3eHyFAIB-c8Q7kNvwG--jk8%26_nc_oc%3DAdqcENb_qwv5lhGGvQomtssVTQklCigRNM77tw4ayIMRtvhQvUAwC4KEs44R_E3tnuo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQQ85aG25lN-dov1UBXOB8A_Iugrv2aNxWhOe8c4FRRMWw%26oe%3D6B0503AA&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [SGD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829973266_3144291539235468_700898932936568124_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DpGU7paL38JgQ7kNvwHY_UO8%26_nc_oc%3DAdqnTsFlMFBgb_lBdbIgqeL_x96l5hTQsv5LkZX0L8ro6vhw0yug1HxnOnQTdfCYjYo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQR7DWqnzsZcXQwEXZdfOAYItrdlHwnS7UeVei5QjrfWtg%26oe%3D6B04F12A&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) | [SGD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F829874382_1675077471012271_2126054047823455600_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dq6yk7HJLaTUQ7kNvwH8HtRQ%26_nc_oc%3DAdpTXJs90R03m2H0aFUuLTxoOZdLtnPTU3dNwHlZQtDJQtQQCFuFttIwkNedC08Q6PM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DLws8E2CHqCFLlxleqNCPyA%26_nc_ss%3D7b289%26oh%3D00_AQSX6df3Ke4c8kU7ep1NjFpentxgz3WGL-Q4bSKFLmc9Fw%26oe%3D6B04DB08&h=AUAA5i_-zUC1gjHMbX9ccRf2KsrXHQ6AIH8eBtMX1meUrrQa2mm5TKWfwdNmY9PQHTrE6M_XNXuPHDxLOT1UdmllgEKrdvlxSMsF_rG_0hteuX9oNU24l0XUobSqowF0cjfFQzP3KhnywA) |

### Currencies

As of July 1, 2026 – Meta has 16 currencies enabled on the WhatsApp Business Platform, after having introduced +10 currencies in 2026, as outlined in the table above. Currency selection is part of the Messaging account creation process; once selected, a currency cannot be changed. Businesses can leverage our [Currency Migration APIs](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) to more easily choose a different currency.

### Comparing Meta Business Agent to service messages

Below is a side-by-side comparison of the expected cost to send 10,000 AI-powered messages in response to users in Brazil via high-complexity AI models vs. Meta Business Agent. Estimates for 3rd-party AI solutions are based on publicly-available information and benchmarks.

| Message category | Service | Meta Business Agent |
| --- | --- | --- |
| **AI agent performance** | Higher-complexity | Higher-complexity |
| **AI agent cost** | **~9 ¢** per message<br>(estimate of 3rd-party cost) | **~4-5 ¢** per message<br>$2.00/1M tokens<br>x ~25k tokens<br>(estimate) |
| **Message delivery** 1 | **0.68 ¢** per message1 |
| **Total** | **~9-10 ¢** per message | **~4-5 ¢** per message |
| **Total for 10k messages** | **~ $968** | **~ $400 - $500** |
| 1 Based on Meta’s [current rate](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) for utility and authentication messages to users in Brazil. |

Also, price per-message for Meta Business Agent can vary by complexity, aligned to industry norms. The following table shows example interactions powered by Meta Business Agent and their estimated cost.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Type of interaction** | **Example user message** | **\# messages to the user in the interaction** | **Tokens consumed** | **Est. Meta Business Agent cost** |
| _Simple inquiry_ | “At what time do you open?” | 4 | ~80k → ~20k/mssg | ~ 16-20 ¢ |
| _Complex interaction_ | “I’m stuck on step 3 of this assembly — can you walk me through it?” | 10 | ~250k → ~25k/mssg | ~ 40 - 50 ¢ |

## When Meta may update pricing

### Pricing calendar

As of September 2025, Meta has published a pricing calendar to provide clear, go-forward guidance to better enable businesses to plan and prepare for pricing updates:

- Meta may update pricing only on the 1st day of each quarter, thus up to 4 times per year: January 1, April 1, July 1, and/or October 1.
- Meta will provide advanced notice that is better aligned to the effort required to implement different types of pricing updates, per below:

|     |     |     |
| --- | --- | --- |
| **Type of pricing update** | **Examples** | **Minimum advanced notice** |
| **Rate card update** | Updating the rate for a given market–category<br>Updating the volume tiers for a given market–category (utility and authentication only)<br>Moving a market from one [pricing region](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#pricing-regions-on-the-rate-card-country-calling-codes) (for example, “Other”) to another OR to be standalone on the rate card | 1 month |
| **Pricing model add-on** | Our July 1, 2025, introduction of new [volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#volume-tiers-for-utility-and-authentication-messages) for utility and authentication messages | 3 months |
| **Pricing model change** | Our July 1, 2025 update to our pricing model, from conversation-based pricing to per-message pricing | 6 months |

## When Meta does _not_ charge

There are two instances where Meta does _not_ charge for a message a business delivers to a WhatsApp user:

- _In the_ [free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-window-fep) – In this window, Meta does _not_ charge for marketing, utility, authentication or service messages. Meta Business Agent messages remain charged.
- _For the_ [first 1,000 service messages each month](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages) – For each business phone number, Meta provides 1,000 free service messages per month, which do not roll over but reset monthly. Thus, Meta only charges as of the 1,001st service message for each business phone number.

Also, as noted above, Meta does not charge for messages from a WhatsApp user to a business.

## Ways Meta provides value via pricing

### Free entry point window (FEP)

If a WhatsApp user messages you via an ad that clicks to WhatsApp (CTWA) using a device running our Android or iOS app (since our desktop and web apps are not supported):

1. A [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) is opened.
2. If you respond within the [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#customer-service-window-csw) with a marketing, utility, authentication or service message:

   - That message is _not_ charged and opens a Free Entry Point (“FEP”) window, starting from the time when you responded.
   - The FEP window may remain open for up to 7 days.
   - While open, Meta does _not_ charge for marketing, utility, authentication or service messages. Meta continues to charge for Meta Business Agent messages in the FEP window.

In the example below, all messages from the business to the user are _not_ charged because they opened or were in the FEP window.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **Message content** | **Sender** | **Message type** | **Message category** | **Charges incurred** |
| User messages from a CTWA ad:<br>“Do you have this in white?” | User | – | – | – |
| [Interactive media carousel message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-media-carousel-messages/) to showcase available colors for that product | Business | Template | Marketing | _No charge_<br>_Opens FEP window_ |
| “Do you have this in size small?” | User | – | – | – |
| Customer service rep responds to user’s question | Business | Non-template | Service | _No charge_ in open FEP window |
| Order confirmation | Business | Template | Utility | _No charge in open FEP window_ |
|  |  |  | **Total charges** | **0 charges** |

#### Free entry point windows with multiple Messaging accounts

Like customer service windows, a free entry point window is tracked for the business and WhatsApp user pair, not for an individual Messaging account. When several Messaging accounts send on the same business phone number, they all share the same FEP window:

- Any Messaging account sending on that phone number can send free messages while the FEP window is open.
- The Messaging account that funded the Click to WhatsApp ad does not get exclusive use of the window.
- If a different Messaging account responds to the WhatsApp user than the one that funded the ad, messages are still free while the window is open.

### Free tier of monthly service messages

This only applies to service messages, as of 12am by Messaging account timezone on October 1, 2026.

As Meta resumes charging for service messages, Meta provides every business phone number with a free tier of 1,000 service messages per month.

- Each business phone number has one free tier of 1,000 delivered service messages per month. Meta charges as of the 1,001st service message per month, after the free tier has been used.
- Unused service messages in the free tier do not roll over to the next month. The free tier resets monthly for each business phone number (for example, 1,000 for October with no roll-over; 1,000 for November with no roll-over). This reset happens at 12am by Messaging account timezone.
- If businesses do not have a payment method for their Messaging account(s), Meta will deliver service messages within the free tier but _not_ deliver them after the free tier has been used. To ensure continuity of service messages as of October 1, 2026, please ensure you have a payment method in [Billing Hub⁠](https://business.facebook.com/latest/billing_hub/).

When Meta begins to charge – as of the 1,001st service message each month – the pricing type (`<PRICING_TYPE>`) in the pricing object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks for messages with a pricing category (`<PRICING_CATEGORY>`) of service will change from `free_customer_service` to `regular` as outlined below:

| Which service messages | Through Sep. 30, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| `type` | Charged | `type` | Charged |
| --- | --- | --- | --- |
| Service messages in the free tier, per business phone number | `free_customer_service` | **No** | `free_customer_service` | **No** |
| Service messages after the free tier has been used, per business phone number | `free_customer_service` | **No** | `regular` | **Yes** |

**Service message in the free monthly tier** – For a service message delivered while the business phone number is within its free tier:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "service"
}
```

**Service message that is charged** – For a service message delivered _after_ the business phone number’s free tier has been used:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "service"
}
```

### Volume tiers for utility and authentication messages

Volume tiers only apply to utility and authentication messages.

Businesses can unlock lower utility and authentication rates based on the number of messages they send in a month, by market–category.

#### Tiering accrual

- Messages are aggregated at the business portfolio level, across all Messaging accounts owned by the portfolio — To determine what tier rates may apply in a given month for a given market–category pair, Meta aggregates messages across all of a business portfolio’s Messaging accounts for each market-category pair (for example, Brazil–authentication, Brazil–utility, India–authentication, and so on).
- Only messages that are charged count toward the tiers. Thus, any utility or authentication messages sent in a free entry point window do _not_ count toward volume tiers.
- Volume tiers will be determined solely by Meta — All insights data is approximate due to small variations in data processing. Undue reliance should not be placed on insights data.

#### How volume tiers work

- Tiers are market–category specific — Volume tiers are aligned to our rate cards and differ by market (for example, Brazil or Rest of Latin America) and category (utility, authentication).
- Rates are tier-specific — When a business sends enough messages at a given market–category pair to reach the next tier, they unlock the rate of the next tier, specifically for messages in that tier. This rate applies across all of their Messaging accounts.
- Tiers reset monthly — At the start of the next month (12am Messaging account timezone), message count resets to 0 and businesses begin to accrue messages toward that month.

#### Volume tier examples

The table below is illustrative and only highlights the dynamics of volume tiers. Please refer to our [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) to see the rates charged.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
| **India x Authentication messages** (specific market x message category) |
| **Messages per month** | **What Meta charges** (illustrative) | **How it works** |
| **From** | **To** | **Rate** | **vs. List rate** |
| 0 | A | List rate | 0% | First A messages are charged list rate |
| A + 1 | B | Tier rate 1 | – 5% | Only messages A+1 to B are charged tier Rate 1 |
| B + 1 | C | Tier rate 2 | – 10% | Only messages B+1 to C are charged tier Rate 2 |
| C + 1 | ∞ | Tier rate 3 | – 15% | Only messages C+1 onward are charged tier rate 3 |

Below are several examples to highlight how the tiers work and what is charged in a given month, for a given market–category. These examples refer to the illustrative table above:

- _Example 1: A business that sends a total of B authentication messages in a month to India is charged:_
  - List rate for the first A messages.
  - Tier rate 1 for messages A+1 to B.
  - Total charges for that month = Rate per tier 𝗑 messages in each tier.
- _Example 2: A business that starts to be charged our authentication-international rates on the 15th day of the month:_
  - Day 1 to 14 of that month: Volume tiers apply on the authentication rate.
  - Day 15 onward of that month: Volume tiers apply on the authentication-international rate, with messages continuing to accrue in that month. For example, if a business has already reached the Tier 2, the business would be charged Tier 2’s authentication-international rate.

- _Example 3: A business has 3 Messaging accounts sending authentication messages to India. For Messaging account A, it is still July 31 based on their timezone. For Messaging accounts B and C, it is already August 1 based on their timezone. For July, the business is already being charged Tier Rate 1._
  - The business portfolio will be accruing toward tiers for both July (via Messaging account A) and August (via Messaging accounts B, C) for a period of time.
  - The business can reach the next tier for July, via Messaging account A. If that happens, messages for the remainder of July for Messaging account A will be charged Tier Rate 2.
- _Example 4: A business has 3 Messaging accounts, integrated across 2 partners. Provider 1 sends the first B messages in a given month, and provider 2 starts sending messages as of when the business is in the 3rd tier. The business does not send enough messages that month to reach the next tier. What Meta charges each provider:_
  - Provider 1: List rate for A messages, then Tier Rate 1 from A+1 to B, and Tier Rate 2 for B+1 to C.
  - Provider 2: Tier Rate 2 across all of their messages.

#### Tiering webhooks

Starting October 1, 2025, an [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook with `event` set to `VOLUME_BASED_PRICING_TIER_UPDATE` will be triggered when your Messaging account reaches a new volume tier, in any market, in a given month. This complements our [`pricing_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) endpoint, which will continue to provide intra-month tiering progress and tiering information for delivered messages.

Example webhook:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "volume_tier_info": {\
              "tier_update_time": 1743451903,\
              "pricing_category": "UTILITY",\
              "tier": "25000001:50000000",\
              "effective_month": "2025-11",\
              "region": "India"\
            },\
            "event": "VOLUME_BASED_PRICING_TIER_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

- `tier_update_time` tells when your Messaging account reached a higher volume tier (Unix timestamp).
- `pricing_category` tells you the template category (`UTILITY` or `AUTHENTICATION`) for which your new volume tier rate applies.
- `tier` tells you the new volume tier’s lower and upper bounds.
- `effective_month` tells you the month in which your new volume tier rate is in effect.
- `region` tells you the WhatsApp user country/region for which your new volume tier rate applies.

Note it’s possible for multiple [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhooks to be triggered that describe the same tier switch event. In these cases, use the webhook with the smaller `tier_update_time` Unix timestamp as the official webhook.

#### Tiering analytics

You can get [volume tier information](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#volume-tier-information) via [pricing analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics).

## Other pricing mechanics

### Customer service window (CSW)

When a WhatsApp user messages you or [calls you](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing#how-calling-changes-the-24-hour-customer-service-window), a 24-hour timer called a _customer service window_ starts. If the user messages or calls you again before the timer expires, the timer resets to 24 hours. Businesses can only send non-template messages to users when this window is open. If it is not open, businesses can only send template messages to reach out to users.

As a reminder, you can only send messages to WhatsApp users who have opted in to receiving messages from you. Learn more about [customer service windows](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).

### Authentication-international rates

Specific markets have an authentication-international rate. Our [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) reflect these rates, for the markets where they apply. See [Authentication-International rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) to learn about these rates and if they apply to your business.

### Pricing regions on the rate card (country calling codes)

Charges by message category vary based on the recipient WhatsApp phone number’s country calling code (“market”). The table below shows how Meta maps country calling codes and ISO 3166 Alpha-2 country codes to countries or regions. If a country is not listed below, it maps to Other.

- **Standalone on rate cards**– 39 markets

  - Argentina (AR) - 54
  - Bangladesh (BD) - 880
  - Brazil (BR) - 55
  - Chile (CL) - 56
  - Colombia (CO) - 57
  - Egypt (EG) - 20
  - France (FR) - 33
  - Germany (DE) - 49
  - Hong Kong (HK) - 852
  - Hungary (HU) - 36
  - India (IN) - 91
  - Indonesia (ID) - 62
  - Israel (IL) - 972
  - Iraq (IQ) - 964
  - Italy (IT) - 39
  - Kazakhstan (KZ) - 7
  - Kuwait (KW) - 965
  - Malaysia (MY) - 60
  - Mexico (MX) - 52
  - Morocco (MA) - 212
  - Nepal (NP) - 977
  - Netherlands (NL) - 31
  - Nigeria (NG) - 234
  - Oman (OM) - 968
  - Pakistan (PK) - 92
  - Peru (PE) - 51
  - Poland (PL) - 48
  - Qatar (QA) - 974
  - Romania (RO) - 40
  - Russia (RU) - 7
  - Saudi Arabia (SA) - 966
  - Singapore (SG) - 65
  - Sri Lanka (LK) - 94
  - South Africa (ZA) - 27
  - Spain (ES) - 34
  - Turkey (TR) - 90
  - Ukraine (UA) - 380
  - United Arab Emirates (AE) - 971
  - United Kingdom (GB) - 44
- **Charged based on regional rates**– 8 pricing regions

  - **North America – 2 markets**
    - Canada (CA) - 1
    - United States (US) - 1
  - **Rest of Africa – 40 markets**
    - Algeria (DZ) - 213
    - Angola (AO) - 244
    - Benin (BJ) - 229
    - Botswana (BW) - 267
    - Burkina Faso (BF) - 226
    - Burundi (BI) - 257
    - Cameroon (CM) - 237
    - Chad (TD) - 235
    - Republic of the Congo (CG) - 242
    - Eritrea (ER) - 291
    - Ethiopia (ET) - 251
    - Gabon (GA) - 241
    - Gambia (GM) - 220
    - Ghana (GH) - 233
    - Guinea-Bissau (GW) - 245
    - Ivory Coast (CI) - 225
    - Kenya (KE) - 254
    - Lesotho (LS) - 266
    - Liberia (LR) - 231
    - Libya (LY) - 218
    - Madagascar (MG) - 261
    - Malawi (MW) - 265
    - Mali (ML) - 223
    - Mauritania (MR) - 222
    - Mozambique (MZ) - 258
    - Namibia (NA) - 264
    - Niger (NE) - 227
    - Rwanda (RW) - 250
    - Senegal (SN) - 221
    - Sierra Leone (SL) - 232
    - Somalia (SO) - 252
    - South Sudan (SS) - 211
    - Sudan (SD) - 249
    - Eswatini (SZ) - 268
    - Tanzania (TZ) - 255
    - Togo (TG) - 228
    - Tunisia (TN) - 216
    - Uganda (UG) - 256
    - Zambia (ZM) - 260
    - Zimbabwe (ZW) - 263
  - **Rest of Asia Pacific – 16 markets**
    - Afghanistan (AF) - 93
    - Australia (AU) - 61
    - Cambodia (KH) - 855
    - China (CN) - 86
    - Japan (JP) - 81
    - Laos (LA) - 856
    - Mongolia (MN) - 976
    - New Zealand (NZ) - 64
    - Papua New Guinea (PG) - 675
    - Philippines (PH) - 63
    - Taiwan (TW) - 886
    - Tajikistan (TJ) - 992
    - Thailand (TH) - 66
    - Turkmenistan (TM) - 993
    - Uzbekistan (UZ) - 998
    - Vietnam (VN) - 84
  - **Rest of Central & Eastern Europe – 16 markets**
    - Albania (AL) - 355
    - Armenia (AM) - 374
    - Azerbaijan (AZ) - 994
    - Belarus (BY) - 375
    - Bulgaria (BG) - 359
    - Croatia (HR) - 385
    - Czech Republic (CZ) - 420
    - Georgia (GE) - 995
    - Greece (GR) - 30
    - Latvia (LV) - 371
    - Lithuania (LT) - 370
    - Moldova (MD) - 373
    - North Macedonia (MK) - 389
    - Serbia (RS) - 381
    - Slovakia (SK) - 421
    - Slovenia (SI) - 386
  - **Rest of Western Europe – 9 markets**
    - Austria (AT) - 43
    - Belgium (BE) - 32
    - Denmark (DK) - 45
    - Finland (FI) - 358
    - Ireland (IE) - 353
    - Norway (NO) - 47
    - Portugal (PT) - 351
    - Sweden (SE) - 46
    - Switzerland (CH) - 41
  - **Rest of Latin America – 15 markets**
    - Bolivia (BO) - 591
    - Costa Rica (CR) - 506
    - Dominican Republic (DO) - 1 (809, 829, 849)
    - Ecuador (EC) - 593
    - El Salvador (SV) - 503
    - Guatemala (GT) - 502
    - Haiti (HT) - 509
    - Honduras (HN) - 504
    - Jamaica (JM) - 1 (658, 876)
    - Nicaragua (NI) - 505
    - Panama (PA) - 507
    - Paraguay (PY) - 595
    - Puerto Rico (PR) - 1 (787, 939)
    - Uruguay (UY) - 598
    - Venezuela (VE) - 58
  - **Rest of Middle East – 4 markets**
    - Bahrain (BH) - 973
    - Jordan (JO) - 962
    - Lebanon (LB) - 961
    - Yemen (YE) - 967
  - **Other – All other markets**

## Prior updates to pricing and rates

### Ongoing

This section outlines ongoing pricing or billing updates for the WhatsApp Business Platform.

#### Billing localization for Brazil

For Brazil, gradual roll-out began as planned on July 1, 2026. As of July 16, 2026, all eligible Solution Providers and directly-integrated businesses can create new Messaging accounts in BRL.

- Effective July 1, 2026, as of 9am PT – Only Solution Providers and directly-integrated businesses whose Sold-To country is Brazil in [Billing Hub⁠](https://business.facebook.com/billing_hub/legal_entities) (eligible customers) can create new Messaging accounts in BRL (Brazilian Reals). Learn more about [billing localization for Brazil⁠](https://www.facebook.com/business/help/4344414845795884).
- Per-message rates in BRL are published in our [rate cards and volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers). Charges from any BRL Messaging account will be invoiced in BRL by Meta’s local entity in Brazil, Facebook Brasil.
- As a reminder, eligible customers must ensure all Messaging accounts in their business portfolio are migrated to BRL **by June 30, 2027** to avoid disruptions, since as of July 1, 2027 Meta will no longer deliver the messages of non-BRL Messaging accounts of eligible customers. To make this migration process easier and faster, use the [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), which is available as of June 1, 2026.

#### Billing localization for India

- Billing localization launched on January 1, 2026 for Solution Providers and directly-integrated businesses whose Sold-To country is India in [Billing Hub⁠](https://business.facebook.com/billing_hub/legal_entities) (eligible customers). Learn more about [billing localization for India⁠](https://www.facebook.com/business/help/2301408543603167).
- Eligible customers must ensure all Messaging accounts in their business portfolio are migrated to INR **by December 31, 2026** to avoid disruptions, since as of January 1, 2027 Meta will no longer deliver the messages of non-INR Messaging accounts of eligible customers. To make this migration process easier and faster, use the [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), which is available as of June 1, 2026.

### Prior updates

This section outlines prior pricing or billing updates for the WhatsApp Business Platform over the last 12 months.

#### Effective October 1, 2026

##### 1\. Charging for messages that were previously free

For any Solution Provider or directly-integrated businesses that do not have a payment method on file by September 30, 2026, Meta will stop delivering service messages as of when they become charged on October 1, 2026. To avoid disruptions to your service messages, please [add a payment method⁠](https://business.facebook.com/latest/billing_hub/payment_methods/) for your Messaging account(s) by September 30, 2026.

Meta resumed charging, on a per-message basis, for messages that were previously free:

- Service messages, which became free as of Nov. 1, 2024. How Meta charges for these messages is outlined [above](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#charges-by-message-category). Additionally, Meta introduced a [free monthly tier](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages) of service messages per business phone number.
- Utility messages sent in response to users (thus in an open [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#customer-service-window-csw)), which became free as of July 1, 2025. How Meta charges for these messages is outlined [above](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#charges-by-message-category). For messages with a pricing category (`<PRICING_CATEGORY>`) of utility that are sent in an open [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#customer-service-window-csw), the pricing type (`<PRICING_TYPE>`) in the pricing object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks changed from `free_customer_service` to `regular` as of October 1, 2026.

##### 2\. Oct. ‘26 rate card updates

Meta updated 40 rates, as summarized and in the table below:

- _Moved markets out of their respective “Rest Of” region to be named on the rate card_– 9 markets.

  - Across message categories – Until September 30, 2026, messages to users in these markets were charged the respective regional rates (for example, Rest of Middle East for Kuwait). These markets have been moved out of regional rate pricing to be named on rate cards, with market-specific rates.
  - For utility and authentication messages – Volume tiers for these markets became market-specific. For example, messages businesses send to users in Kuwait a/ no longer count toward the volume tiers of Rest of Middle East and instead b/ count toward the volume tiers of Kuwait.

| Pricing element | Until Sep. 30, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| Rate charged | Rate of respective “Rest Of” pricing region | Rate of newly-standalone market |
| Accrual for volume tiers | Toward volume tiers of respective “Rest Of” pricing region | Toward volume tiers specific of newly-standalone market |
| Example | Morocco was charged “Rest of Africa” rate<br>Messages to users in Morocco contributed to “Rest of Africa” volume tiers | Morocco is charged its rate<br>Messages to users in Morocco count toward Morocco’s volume tiers |

- _Marketing_: 7 markets, with 7 increases and 0 decreases.
- _Utility, authentication_: 12 markets, with 8 increases and 4 decreases.
- _Authentication-International_: 9 markets with new rates (see section 3 below).

| Effective date | Market | Category | Change in rate | Note |
| --- | --- | --- | --- | --- |
| October 1, 2026 | Bangladesh | Utility<br>Authentication | Decrease | Moved out of “Rest of Asia Pacific” region |
| Auth-int’l | New |
| October 1, 2026 | Iraq | Utility<br>Authentication | Decrease | Moved out of “Rest of Middle East” region |
| Auth-int’l | New |
| October 1, 2026 | Kazakhstan | Utility<br>Authentication | Increase | Moved out of “Other” region |
| Auth-int’l | New |
| October 1, 2026 | Kuwait | Marketing | Increase | Moved out of “Rest of Middle East” region |
| Utility<br>Authentication | Increase |
| Auth-int’l | New |
| October 1, 2026 | Mexico | Marketing | Increase | – |
| October 1, 2026 | Morocco | Marketing<br>Utility<br>Authentication | Increase | Moved out of “Rest of Africa” region |
| Auth-int’l | New |
| October 1, 2026 | Nepal | Utility<br>Authentication | Decrease | Moved out of “Rest of Asia Pacific” region |
| Auth-int’l | New |
| October 1, 2026 | Oman | Utility<br>Authentication | Increase | Moved out of “Rest of Middle East” region |
| Auth-int’l | New |
| October 1, 2026 | Pakistan | Utility<br>Authentication | Increase | – |
| October 1, 2026 | Peru | Utility<br>Authentication | Increase | – |
| October 1, 2026 | Rest of Asia Pacific | Marketing | Increase | – |
| October 1, 2026 | Rest of Middle East | Marketing | Increase | – |
| October 1, 2026 | Saudi Arabia | Marketing | Increase | – |
| October 1, 2026 | South Africa | Utility<br>Authentication | Increase | – |
| October 1, 2026 | Sri Lanka | Utility<br>Authentication | Decrease | Moved out of “Rest of Asia Pacific” region |
| Auth-int’l | New |
| October 1, 2026 | Ukraine | Utility<br>Authentication | Increase | Moved out of “Rest of Central & Eastern Europe” region |
| Auth-int’l | New |
| October 1, 2026 | United Arab Emirates | Marketing | Increase | – |

##### 3\. New authentication-international rates in 9 markets

These are higher than the utility and authentication rates in these markets, aligned to industry standards. This means:

- There is no change to how Meta determines eligibility for authentication-international rates. Learn more about [authentication-international eligibility](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility).

  - _Effective September 1, 2026_ – Meta determines eligibility based on authentication messages delivered across not 9 but 18 markets with authentication-international rates, including the additional 9 markets with a new authentication-international rate as of Oct. 1, 2026.
  - _Effective October 1, 2026_ – Business may be charged authentication-international rates in up to +9 markets or begin to be charged authentication-international rates, per the table below.

| As of Aug. 30, 2026 | As of Sep. 1, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| **Eligible for auth-int’l rates.**<br>Thus, charged auth-int’l rates in up to 9 markets1 | No change; existing eligibility applies to new markets with auth-int’l rates | Charged auth-int’l rates in up to 9 additional markets, thus up to 18 markets |
| **Not yet eligible for auth-int’l rates.**<br>Thus, not charged auth-int’l rates in any markets | May become eligible for auth-int’l rates, per messages across not 9 but 18 markets2 | Charged auth-int’l rates in up to 18 markets |

1 Per their [Primary Business Location](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location), businesses may continue to be charged the authentication rate in one of these 18 markets

2 Meta continues to provide a 30-day [eligibility notice](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility-email) to all admins of newly-eligible Messaging account(s) before authentication-international charges begin. This provides time for businesses to set their Primary Business Location.

#### Effective July 1, 2026

Meta updated the 16 rates, as summarized and in the table below:

- _Moved markets out of their respective “Rest Of” region to be named on the rate card_– 6 markets.

  - Across message categories – Until June 30, 2026, messages to users in these markets were charged the respective regional rates (for example, Rest of Central and Eastern Europe for Poland). These markets have been moved out of regional rate pricing to be named on rate cards, with market-specific rates.
  - For utility and authentication messages – Volume tiers for these markets became market-specific. For example, messages businesses send to users in Poland a/ no longer count toward the volume tiers of Rest of Central and Eastern Europe and instead b/ count toward the volume tiers of Poland.

| Pricing element | Until Jun. 30, 2026 | As of Jul. 1, 2026 |
| --- | --- | --- |
| Rate charged | Rate of respective “Rest Of” pricing region | Rate of newly-standalone market |
| Accrual for volume tiers | Toward volume tiers of respective “Rest Of” pricing region | Toward volume tiers specific of newly-standalone market |
| Example | Singapore was charged “Rest of Asia Pacific” rate<br>Messages to users in Singapore contributed to “Rest of Asia Pacific” volume tiers | Singapore is charged its rate<br>Messages to users in Singapore count toward Singapore’s volume tiers |

- _Marketing_: 4 markets, with 3 increases and 1 decrease.
- _Utility, authentication_: 6 markets, with 5 increases and 1 decrease.
- _Authentication-International_: No changes.

| Effective date | Market | Category | Change in rate | Note |
| --- | --- | --- | --- | --- |
| July 1, 2026 | Hong Kong | Utility<br>Authentication | Higher | Moved out of “Rest of Asia Pacific” region |
| July 1, 2026 | Hungary | Utility<br>Authentication | Higher | Moved out of “Rest of Central & Eastern Europe” region |
| July 1, 2026 | Italy | Marketing | Higher | – |
| July 1, 2026 | Poland | Marketing<br>Utility<br>Authentication | Lower | Moved out of “Rest of Central & Eastern Europe” region |
| July 1, 2026 | Qatar | Utility<br>Authentication | Higher | Moved out of “Rest of Middle East” region |
| July 1, 2026 | Romania | Utility<br>Authentication | Higher | Moved out of “Rest of Central & Eastern Europe” region |
| July 1, 2026 | Singapore | Utility<br>Authentication | Higher | Moved out of “Rest of Asia Pacific” region |
| July 1, 2026 | Spain | Marketing | Higher | – |
| July 1, 2026 | United Kingdom | Marketing | Higher | – |

#### Effective April 1, 2026

Meta updated the 6 rates, as summarized and in the table below:

- _Marketing_: 1 market, with 1 increase.
- _Utility, authentication_: 2 markets, with 1 increase and 1 decrease.
- _Authentication-International_: 1 market, with 1 increase.

| Effective date | Market | Category | Change in rate |
| --- | --- | --- | --- |
| April 1, 2026 | India | Auth-int’l | Higher |
| April 1, 2026 | Pakistan | Utility<br>Authentication | Higher |
| April 1, 2026 | Saudi Arabia | Marketing | Higher |
| April 1, 2026 | Turkey | Utility<br>Authentication | Lower |

#### Effective January 1, 2026

Meta updated the 5 rates, as summarized and in the table below:

- _Marketing_: 3 markets, with 1 increase and 2 decreases.
- _Utility, authentication_: 1 market, with 0 increases and 1 decrease.
- _Authentication-International_: No changes.

| Effective date | Market | Category | Change in rate |
| --- | --- | --- | --- |
| January 1, 2026 | Egypt | Marketing | Lower |
| January 1, 2026 | France | Marketing | Lower |
| January 1, 2026 | India | Marketing | Higher |
| January 1, 2026 | North America | Utility<br>Authentication | Lower |

#### Effective October 1, 2025

In September 2025, alongside announcing Oct.1 ‘25 rate card updates, Meta published its [pricing calendar](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#pricing-calendar), which applies going forward.

Meta updated the 13 rates, as summarized and in the table below:

- _Marketing_: 2 markets, with 1 increase and 1 decrease.
- _Utility, authentication_: 4 markets, with 1 increase and 3 decreases.
- _Authentication-International_: No changes.
- _Moved markets to a different “Rest Of”_: 1 market

| Effective date | Market | Category | Change in rate | Note |
| --- | --- | --- | --- | --- |
| October 1, 2025 | Argentina | Utility<br>Authentication | Lower | – |
| October 1, 2025 | Colombia | Utility<br>Authentication | Higher | – |
| October 1, 2025 | Egypt | Utility<br>Authentication | Lower | – |
| October 1, 2025 | Mexico | Marketing | Lower | – |
| October 1, 2025 | Saudi Arabia | Utility<br>Authentication | Lower | – |
| October 1, 2025 | United Arab Emirates | Marketing | Higher | – |
| October 1, 2025 | Zimbabwe | All | – | Moved from “Other” to “Rest of Africa” region1 |

1 Thus, messages delivered to WhatsApp users with a +263 country calling code (Zimbabwe) will be charged “Rest of Africa” rates.

#### Effective July 1, 2025 or prior

- Effective July 1, 2025 – Lower utility and authentication message rates across several markets, to ensure pricing is on-par to alternate channels for these use cases. Marketing conversation rates became marketing message rates.
- Effective April 1, 2025 – Lowered [authentication-international conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Nigeria, Pakistan, and South Africa.
- Effective February 1, 2025 – Lowered [authentication conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.
- Effective November 1, 2024 – [Service conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing#service-conversations) are now free for all businesses.
- Effective October 1, 2024 – Updated [marketing conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages) in India, Saudi Arabia, the United Arab Emirates, and the United Kingdom.
- Effective August 1, 2024 – Lowered [utility conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages).

## Other pricing topics

### Marketing – Max-price feature for Marketing Messages API for WhatsApp

Starting in 2026, businesses integrated into Marketing Messages API for WhatsApp can choose to set a [max-price](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) per marketing message delivery; when a max-price is set, Meta will charge that max-price or lower for delivery.

### Service – Pricing policy for AI Providers leveraging WhatsApp Business Platform

See the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers), effective February 16, 2026 and updated as of May 12, 2026. Pricing updates for service messages launching October 1, 2026 do not apply to AI Providers; see the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) for how Meta charges them for service messages.

### Service - Pricing policy for eligible governments and non-profits using the WhatsApp Business Platform

Starting October 1, 2026 - Service messages remain free beyond the monthly free tier only for eligible government and non-profit organizations using the WhatsApp Business Platform. This pricing policy will be in effect through December 31, 2027.

Meta continues to support governments and non-profit organizations, and this policy allows Meta to enable eligible governments and non-profits to maintain an always-on presence on WhatsApp, to respond to and engage with WhatsApp users.

Eligible organizations include:

- Government departments and agencies; inter-governmental organizations
- Community non-profit organizations, including those in public health, crisis response, disaster relief and non-partisan civic engagement

For organizations Meta has identified as eligible, this policy will apply as of 12am by Messaging account timezone on October 1, 2026.

#### Understand if you are eligible

There are two ways for Solution Providers and businesses to understand eligibility for this policy:

- As of October 12, 2026, via webhooks. Ingest the new `subtype` field to build a view of which Messaging accounts are eligible.
- As of October 23, 2026, via the `service_pricing_policy` field. This scales better: you can query any or all of the Messaging accounts you manage, and Meta confirms which are eligible.

**New `subtype` field in webhooks**

Status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks include a new `subtype` field in the pricing object. Service messages that are free because the organization is eligible for this policy have `subtype` set to `paid_exempt`.

Example pricing object in a [status messages webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status), for a service message from an eligible government or non-profit organization:

```
{
  "pricing": {
    "billable": false,
    "pricing_model": "PMP",
    "category": "service",
    "type": "free_customer_service",
    "subtype": "paid_exempt"
  }
}
```

- `type` is `free_customer_service`, or `free_group_customer_service` for group messages.
- `subtype` is `paid_exempt` when the service message is free because the organization is eligible for this policy.

**New `service_pricing_policy` field on accounts**

To check whether a Messaging account is eligible:

```
GET /<WHATSAPP_BUSINESS_ACCOUNT_ID>?fields=id,name,service_pricing_policy
```

Get the value for Messaging accounts your business portfolio owns or manages on behalf of your clients:

```
GET /<BUSINESS_PORTFOLIO_ID>/owned_whatsapp_business_accounts?fields=id,name,service_pricing_policy
GET /<BUSINESS_PORTFOLIO_ID>/client_whatsapp_business_accounts?fields=id,name,service_pricing_policy
```

Based on the results, you can understand which Messaging accounts are eligible:

- **Eligible** if `service_pricing_policy` is `PAID_EXEMPT`. Service messages from this Messaging account are free under this policy.
- **Not eligible** if `service_pricing_policy` is `REGULAR`. These Messaging accounts would be charged at [published rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#what-meta-charges-for-messages) for service messages as of October 1, 2026, and still benefit from the [free monthly tier of service messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages).

#### Request a review of eligibility

Meta is also building a way for Solution Providers and businesses to request a review of their eligibility for this policy, and will provide an update once it is available.

### Calling – WhatsApp Business Calling API pricing

The WhatsApp Business Calling API has different pricing. See our [Calling API pricing document](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) to learn more.

### Conversation-based pricing

[Conversation-based pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing) is deprecated. It was replaced with per-message pricing on July 1, 2025.

## Analytics

Use the [`pricing_analytics` field](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) to get per-message pricing breakdowns and tiering information for delivered messages.

## Pricing webhooks

Billable messages have `type` set to `regular` in the pricing object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "<PRICING_CATEGORY>"
}
```

The `<PRICING_CATEGORY>` tells you what rate was applied (for example, marketing). See the status messages webhook reference for a list of possible values.

Note that currently, tiering information is not included in any webhooks. Use the [`pricing_analytics` field](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) to get tiering information for delivered messages.

## Billing

Billing and billing-related actions are handled through the Meta Business Suite. See [About Billing For Your WhatsApp Business Account⁠](https://www.facebook.com/business/help/2225184664363779) for more information.

### Billing attribution with multiple Messaging accounts

When several Messaging accounts send on the same business phone number, charges are attributed to the specific Messaging account that sent each message. The `messaging_account_id` — passed on the send message API call, or resolved from your app token — determines which Messaging account is billed for a given template message delivery.

- Each Messaging account maintains its own billing relationship, payment method, and spend limits, regardless of how many other Messaging accounts send on the same phone number.
- Volume tiers are calculated at the business portfolio level across all Messaging accounts the portfolio owns, not per phone number.
- Solution Providers are charged only for messages sent through their own Messaging account. Messages sent by other partners on the same phone number do not appear on their invoice.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *