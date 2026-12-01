<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated -->
WhatsApp Business Platform

Was this helpful?

# Pricing (deprecated)

Updated: Sep 30, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated.md)

Please refer to our [main pricing page](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing), which reflects updates effective as of October 1, 2026.

This document explains how pricing works on the WhatsApp Business Platform.

Pricing updates for Meta Business Agent, service, and utility messages will launch on August 1, 2026 and October 1, 2026. [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages).

## Cloud API and Marketing Messages API for WhatsApp

Effective July 1, 2025, Meta charges on a **per-message basis** for messages businesses deliver to WhatsApp users:

- You are only charged when a [template message](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview) is _delivered_ (`"type":"template"`).
- Rates vary based on the template’s [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#message-template-categories) and the recipient WhatsApp phone number’s [country calling code](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#country-calling-codes).

Meta offers value to businesses in the following ways:

- As of November 1, 2024 - Meta does not charge for [non-template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#non-template-messages) (`"type":"text"`, `"type":"image"`, and so on). Non-template messages can only be sent within an open [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows). See [Sending messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#sending-messages) for a list of message types.
- As of July 1, 2025 - Meta does not charge for [utility templates in response to users](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#Utility-template-messages-in-response-to-users) (delivered within an open customer service window).
- As of July 1, 2025 - You can unlock [lower rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#volume-tiers) for utility and authentication template messages, based on messaging volume.
- Free entry point window - All messages are free within the [free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#free-entry-point-windows) that may extend up to 7 days.

## Pricing explainer

Pricing updates for Meta Business Agent, service, and utility messages will launch on August 1, 2026 and October 1, 2026. [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages).

The pricing explainer PDF outlines how Meta charges businesses, in PDF form, and reflects updates launching October 1, 2026:
[Pricing explainer (PDF)](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F763333816_1560703845500850_2315324045681598010_n.pdf%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DDmsBpNkJ_V0Q7kNvwF7X2Os%26_nc_oc%3DAdpYKeGk0iCvfPxEcJWm5ZJSennLk_6aIN8H7FcqstWTegWK6yL2BHTXK-gpcdChGx4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTEqyjEF_WYZtt3DBsLcF4zOQ7FugoJRIcWXWQ9fgNcdw%26oe%3D6B02A7A5&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM)

## Message template categories

Template messages are the only message type that can be sent outside of a customer service window, to reach out to users. Templates can be categorized as:

- Marketing
- Utility
- Authentication

See [Template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization) to learn how template categorization works.

### Template messages vs. non-template messages

![Diagram showing template messages vs non-template messages pricing](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/571069280_1541820816822527_6328052606712176022_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=jSI2qV3JIfQQ7kNvwETuIJD&_nc_oc=AdoixUQyWcBqlmYmZH7cn0t2JeGw2nZ2HpGDoj5qLKO5FgJC-PUi3hb2lvQUfrGbT_Y&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=I5vn7JCZ7mZXFaxtKm9FVg&_nc_ss=7b289&oh=00_AQTaAwyMgPRGhzaWBMn0PfYNl1GrdtlA_yoM_pSFRMYBxQ&oe=6B17282F)

- CSW = [Customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows)
- FEP = [Free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#free-entry-point-windows)

Businesses are responsible for reviewing the category assigned to their approved templates. Whenever a template is used, a business accepts the charges associated with the category applied to the template at time of use.

## Charge example

In the example below, a business sends 4 messages to a WhatsApp user but is only charged for 2 (1 marketing charge, 1 utility charge).

| Hour | Action | Rate | Reason |
| --- | --- | --- | --- |
| 0 | You send a marketing template message to a WhatsApp user, promoting your new product. | Marketing | All marketing template messages are charged. |
| 2 | The user messages you about the product.<br>This opens a 24 hour [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) (“CSW”). | - | Messages sent from a WhatsApp user to a business are not charged. |
| 3 | You send a [text message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/text-messages) to the user (`"type":"text"`), describing the product in more detail. | None | All non-template messages are free within an open customer service window. |
| 4 | The user purchases the product and you send them a utility template confirming their order. | None | The CSW is still open, and utility templates sent within an open CSW are free. |
| 26 | The CSW closes, which means you can no longer send non-template messages. | - | 24 hours have passed since the user last messaged you. |
| 30 | You send a utility template message to the user, updating them on their order. | Utility | Utility template messages sent outside of a CSW are charged, and no open CSW exists between you and the user. |

## Billing attribution with multiple Messaging accounts

When several Messaging accounts send on the same business phone number, charges are attributed to the specific Messaging account that sent each message. The `messaging_account_id` — passed on the send message API call, or resolved from your app token — determines which Messaging account is billed for a given template message delivery.

- Each Messaging account maintains its own billing relationship, payment method, and spend limits, regardless of how many other Messaging accounts send on the same phone number.
- Volume tiers are calculated at the business portfolio level across all Messaging accounts the portfolio owns, not per phone number.
- Solution Partners are charged only for messages sent through their own Messaging account. Messages sent by other partners on the same phone number do not appear on their invoice.

## Pricing calendar

To better enable our customers to plan and prepare for pricing updates, the following pricing calendar applies for messaging and voice on the WhatsApp Business Platform:

- Meta may update pricing only _on the 1st day of each quarter_, thus up to 4 times per year: January 1, April 1, July 1, and/or October 1.
- Meta will provide advanced notice that is better aligned to the effort required to implement different types of pricing updates, per below:

| Type of pricing update | Examples | Minimum advance notice |
| --- | --- | --- |
| **Rate card update** | Updating the [rate](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rates) for a given market–product<br>Updating the volume tiers for a given market–product (utility and authentication only)<br>Moving a market from one [pricing region](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#country-calling-codes) (for example, “Other”) to another or to be standalone on the rate card | 1 month |
| **Pricing model add-on** | Our July 1, 2025, introduction of new [volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#volume-tiers) for utility and authentication messages | 3 months |
| **Pricing model change** | Our July 1, 2025 update to our pricing model, from conversation-based pricing to per-message pricing | 6 months |

## Rates

Rates vary based on [template category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization), [volume tier](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#volume-tiers), and [country/region](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#country-calling-codes) rate.

### Rate cards and volume tiers

These rate cards reflect our current rates and volume tiers, effective July 1, 2026, based on Messaging account timezone. This information is also available interactively on our [WhatsApp Business website⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fplatform-pricing%23rates&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM).

| Currency | Rates(CSV) | Volume tiers(CSV) | Rates and Volume tiers(PDF) |
| --- | --- | --- | --- |
| USD | [USD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735608455_876449615529066_702006520977041900_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DSJ6_pXsLJuoQ7kNvwH0uxvQ%26_nc_oc%3DAdqzc-geARqy9dLSqTuz5seH55gp2Xrm0dWa5HeTPEmJxgXJE2cAVxaJGTKLu_A2v5Q%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSs1lL_-YM2fEEB69A4lDRdrEiUUya1ib7ysBeTQ0tg9A%26oe%3D6B02CE8A&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [USD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737075891_1702232854373489_5701801020098956708_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D3zaDmQqiXI8Q7kNvwHcsOYi%26_nc_oc%3DAdpp8-KO1nEJWo4vcYdXGf4C7f5iDO4OxQADdSR2G_5AOdJJwhQIbArVLGz6OwcMdz4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSf15EquOrXQRCKBwkHPkm8zAV-Hj1TKHid4fET6enOiQ%26oe%3D6B02BFB2&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [USD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735958960_1334659692185186_1051304524066939928_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DZIultfxEZkMQ7kNvwHdTncl%26_nc_oc%3DAdrBPo03eiy3khrmzh5O8LtTujZabHQcKhRnsiKFMnCbVP9vf6W5Ytv47VsCQxnvfC4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQsoKycVj_0a0FpOk9Dn1caSE_0DiPPb2aslsOEgMdObw%26oe%3D6B02A902&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| AED | [AED rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736007923_1007780768825862_1511088673050509864_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Doq2_2GfA9PQQ7kNvwHp3v5N%26_nc_oc%3DAdrTR1aRRE1FzTAJAxMx5Kv7dZkIBOQ02EsFG_0a8LJtUHQ5TnTeQTn8xzqUbI4U33I%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQR7NJQ89hqTTpXwbrade8ZAx2qWI9IUQMUfHVT6yjZJUw%26oe%3D6B02DCC3&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AED volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737543898_2205636523614147_3149899026296297993_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DUWEsYPeZegQQ7kNvwGqQJWA%26_nc_oc%3DAdrWGhFMBW_aMfPZU5kqQeim9foJ03FxvHRkN8erj6ALnJbif8rzY8oHNx6DqFJf6R0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRQKw55eg6xbrd3F_7AzZm8HyxSIqUPHLJ_5cRYeJBlmQ%26oe%3D6B02CE59&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AED rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737577477_1529340172226220_5555586059054904533_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DlAWegFT8YgIQ7kNvwGNgPsY%26_nc_oc%3DAdqc3QJZs4zTn7TE5edlYQkcqvE_NlKCrZAduDkR94OdN_nO6NvDYrMDLm7U9eq3odE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT_3hM5FRKI74KiJ4AElrtTSro8oB1zo_MW09HseYHRuA%26oe%3D6B02BF5E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| ARS | [ARS rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735544505_1951035662214119_8041070606606550692_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DOUO5kzFYHpMQ7kNvwFrnByY%26_nc_oc%3DAdqC_2kXG6qWZQ3UmVidBW6B7u8VqmJv7B_sinLNDe8bOf2aXTZ7gumEQTcm8g6tUis%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQKhchMge02DaWTMrWZ02CllMV1RhTGEOjjzBi81rLXFQ%26oe%3D6B02DC04&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [ARS volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736032900_1646538203123299_3991554277711287498_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DDrzn5NoBcUsQ7kNvwGyQk-Y%26_nc_oc%3DAdp4ZkADH9maMd-jeaOdppowTfXstlHcbzKYv0c1pil5aH-ieVtBtU9mdlpfWmfZjms%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSw_7BEWChqeDswrlitw3tMUqTaSWDVyLYRdIxM-r48JA%26oe%3D6B02A5EF&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [ARS rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737413236_1579756600476488_3419930143722592762_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DFA57NyZP9PQQ7kNvwETggIp%26_nc_oc%3DAdpA7qguycMy6vnrtRGn0iMGJ9BzSD-jbNEKsOr3jpf3v6jRsnoOAmW4BpaqOUU_jRA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRlW-abzzP4xyC_uaNyw1Yo0G3Y2nhnVNFlB7-s5HrbHQ%26oe%3D6B02CBC6&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| AUD | [AUD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737819602_2250319009144778_2723599044309184961_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dh7N6SnjyzQcQ7kNvwEbC4Di%26_nc_oc%3DAdpDGQmZiPhtW-sUYy90YlaOOy1yNN3eVDxMZQhGxeoGQP4WtL2I8a_QbJIUoXq7bCM%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQB8u-xnIfWUhX2GDzayszN_T9fGQgR119aXpKeVuZq-g%26oe%3D6B02BEE1&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AUD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F738188485_1032545096390806_7329272158665046349_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DLBGPZh4632wQ7kNvwFNvn9t%26_nc_oc%3DAdoSq9CfaYeZJ3qaAN7gohwedZqlCIA0_54lmUWX-ygNb_57t9u2WopPM4_KzHFu7rE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRRqRUMJAkMGCFMk0-eHOuyhUcqhS2j1SQ5pCm2bs8Mcg%26oe%3D6B02C54F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AUD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735210839_884591274108825_6944922357200504424_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTTvYU6mUCRcQ7kNvwEGiC1Y%26_nc_oc%3DAdqrJY-bGge00_9qLxJP6DcTXa8TQgc5HkQiVJo6jflBUzsWM-eOhMq8z7sUZ0vfHPE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSFWZ-IwnoLlmnu5o-PI54djJQcu37l8iPktohVwO1_5w%26oe%3D6B02D505&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| BRL | [BRL rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735552825_1485054360056316_195551103792202202_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYrxMgXtcl1QQ7kNvwGdorUw%26_nc_oc%3DAdrwctiJI1kjCaE9IPqTbPN4nDgoQFHN90wd6IeW6PM95uMDcbz445Vh036T-hG4Cg8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQwKXgrhK2hpm8OUtQi9OTHxGB2rKpWGWptI0a88NP6_A%26oe%3D6B02D5D5&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [BRL volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735595288_1739825867366495_2229215757296612949_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DCECVaMPHiJEQ7kNvwEEsv7P%26_nc_oc%3DAdr9CMbHiZ1GP7g-z7kRNx3cZYneQOFTRCWTRTs0QszPE8ZY1Q05NvqjvhoOmdIVTkY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQlNcM_XFIEEyEnZzjgWMAObbD5uU_nfLgr_ZpS9_7_Qw%26oe%3D6B02D766&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [BRL rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737730541_1380600147294120_5812385598624907160_n.pdf%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DMKzlUmo-dHkQ7kNvwE53f4v%26_nc_oc%3DAdqlHw4J2qWg25yd5zUKUD0B9O7yCOof59gvXIRm8-nVYP4GZuNTvD8r_RYK_J8fkJY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQMmHZjRlcwqA-BxLluxERouGDIMfWadmle8UFmoj6IXg%26oe%3D6B02A741&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| CLP | [CLP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737577492_1804373267193354_4636676735932956940_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Di4sEMjynTq8Q7kNvwFpJASF%26_nc_oc%3DAdrkAg3Z3INauNT3RgG5DteWGb-5xNFC5Eba9BovdATyiUEiV-xX0LnbwiORB8hM9bU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSMgwJ9tEtWsqU_T7IS8x7JOHKkJDqulAjhwHnDiHZbFg%26oe%3D6B02A684&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [CLP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736413128_1042652738200319_72159566375144995_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D98IoSea6tf8Q7kNvwEGPiT3%26_nc_oc%3DAdoTG3BpYnE6180qZ54POv25dIBb0-QhBBAX7-HX3p5tlKQ6UOt3aruc1RRbIUHZHA4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSKHwmcuHlQQ5UV-UF_jbQgZLTFuSE1gG11F-D97v0yoA%26oe%3D6B02AF38&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [CLP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736413007_999185086362914_3868948611378535219_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D2gPbGvklNUEQ7kNvwGgxIwF%26_nc_oc%3DAdpWDBPOgZmSLhkgcvelkd4shbiY3bucxUL9rk1cU62PCjOBi69hYpULkWpFYryfMn8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQiInmRgumQ7Jjux4A0p8O44rvRgFAR2DyFruhfiJOp2A%26oe%3D6B02D850&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| COP | [COP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735482743_2296023081140804_2474258772751213192_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvpYzR_FQqVUQ7kNvwGqQfZ-%26_nc_oc%3DAdq499q0WnnCKG5eF4mNSleU0pV2NqjjJbMGsNaijdH80be4i1LtJlSvyb05Bctxulw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT-JBA0LQvumBVop3t1xeNJUPpalPpzoP-7AeRaEzp-6g%26oe%3D6B02DD71&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [COP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735786322_1563169278856774_8318221048910614101_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DjVd4CTNF44YQ7kNvwGpAl2G%26_nc_oc%3DAdqGbrtzL1vPju_o08kohk45y2dV9iPeLfEtl-Re1TYPMQMRBCIm6cWrtrQKynpvuCs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT5UGt3qmMKsP1S4LHxe8kHwOxHlhEyZb63FSqPl5MSkg%26oe%3D6B02DB5B&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [COP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736261268_3399672776863686_6664467053461918579_n.pdf%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D0hM6VF7lABQQ7kNvwFKNOnz%26_nc_oc%3DAdpGAhWdPjURUo3nxJ4riQBfpWn3wgXCBJrD7GAjPPnz4OXRhDuBZGen7fyfk--Xitc%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTkgjvOl1xTP1-XD7SxGWr1wr6EW-1apgJn5Y0CX_sCqA%26oe%3D6B02C78E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| EUR | [EUR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735577288_880523067910219_5282602229183099875_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DjICvJ3ADHRoQ7kNvwEZfccv%26_nc_oc%3DAdo6_TMIfYk8EJOcT4STULOxDdNMFg7xTy62TsrnSo139l5lXG4DiD_UDDLysJkhrv4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQS6ZWIRe3M9Tlp8QSmLGTU2skRaXkkbGn_hgKNDrw_rOw%26oe%3D6B02BE8A&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [EUR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F738438435_4431554183839532_4085221187255469478_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D8YvduajoH1wQ7kNvwENMteb%26_nc_oc%3DAdpLh4DvKw3Do9CPcnxpGL2CtTkutO2S-VMfsKRLiC52fJ6dsIV-gfpb9f3FL6FdO48%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQkNyMW95cDwfJJRisJDlPHEQkW3gHVp--PMrdOyphZdA%26oe%3D6B02ACC5&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [EUR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F734958213_26993049673710039_8772457889658925801_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DjBGGCQ6iwp0Q7kNvwFvoTTv%26_nc_oc%3DAdonONbH1fuEvR_riHbcOH-P1FR75-Ecj-q0cKj0HNF6I9DsVZbnXu8HF9Cj4yA4mqk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSYnF85e-2VCMNC78debIYfSETsUo_JjRF-gwsoOf_zhw%26oe%3D6B02AC0C&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| GBP | [GBP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735430054_26918261854536870_5055388467024304012_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D1dFIveU8Dx4Q7kNvwGThkpB%26_nc_oc%3DAdokm8qxnqCXWahvcU8Zmzl_QV_0WF3S7uMOlRTCQuBePTw2SC455aWS0BvHa8XA8GI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQWesiYuz_0qpGYxZBZRgxb-JHmD4EsPCL8YERb_DTeDQ%26oe%3D6B02A94E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [GBP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735504700_2096207764666537_2245163982827477699_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dx3cxwS24XWIQ7kNvwG2Gs2B%26_nc_oc%3DAdrIeUX7U8Eglr6I9vqswTLo4nZVjxnHjAk0AT7i9A1zh7wBXAfG8rLoWOGOGfkae4I%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQST-UJhh1cpozFJbnA_SAZmKJk0-1qWLYCAsdvdezd4dQ%26oe%3D6B02B04E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [GBP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735608285_4417940318486706_4352340668351392604_n.pdf%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DGALsCKR-hu4Q7kNvwEyS4QT%26_nc_oc%3DAdp_YXssEiHOEn3KdLqZqs-SZMRasUcPstvyrtPg3AJMAa3BeaToLbAezfxNbU5kdQs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQgEnqS2w7PUGoeFAbyLe8dG3_FHymrKpRqsfl992Wp2w%26oe%3D6B02BF26&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| IDR | [IDR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736248761_4017328625226592_348718840733499952_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTpmnGEFLQHUQ7kNvwHrHD88%26_nc_oc%3DAdobNZHaMZl59-XeemITaw705TD11B5Pi_emj-3JIqjQ5nKC9pZ9gpHmdhfT-IVHG80%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRMqUxQs3ulMmyR4nokKzysHobd17Vg83_uyqV9OzWbCg%26oe%3D6B02B8E9&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [IDR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F738217727_1011684251610955_29790659035043351_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DW0cjNbuC5vgQ7kNvwFuHmNz%26_nc_oc%3DAdpsbuuwR7h7X4bIXQIrXS0xCVFR_DmKX9u0IvvTxFXU4tCg4G58SruWo1B1gQkvcuo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTLneGqht8fRSKX1aL1_s4IE3ttkHLchuhSvwpglL-31Q%26oe%3D6B02AECA&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [IDR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737249720_4588912348010993_3128121200416753655_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvLgor1MnNOkQ7kNvwF-bsi-%26_nc_oc%3DAdrDE4ZIzfZpX5AKHOLxDwszw3S_tTtkA6JlyvioC7oriLxA2aD9__NtbQttwwjJkF8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTHabDEtgnZE_x3iB9s10I4B-_71Mxr8ZDO0iy3QBlxaQ%26oe%3D6B02BA82&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| INR | [INR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736778577_2057477481812167_3914865669314423839_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DYZrN7w0HSdwQ7kNvwFhU42b%26_nc_oc%3DAdqnID0lQB60uWcWpleTO63uXreLVbZgNtQV3VYSK51QLxpXawJm04HCOHQcY_FLZZ0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSfyeT8qAuQKyPJuGKcGQ4N1uiOTh3QaS1EOsVj-5Ptcw%26oe%3D6B02D32D&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [INR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735482746_895954676210792_8671102688426610970_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DkNXzNRpgTKcQ7kNvwEjTlhm%26_nc_oc%3DAdoCn5S6UqOh6oU-yp7MntIyJEr2j5tC7mgteU5zQsmyh4GIl8zP_3p7BMYw5pkBVz4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRkX0Jch3s40RPWU50ScAlNpEonXD2JEhkTqDvgFDUMeQ%26oe%3D6B02B0E0&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [INR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736384855_1505842434676019_4947936918470739818_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dh7HPQ5fko_UQ7kNvwFYjdMb%26_nc_oc%3DAdp-kP1_enGHoWT9PE6UA19MJarP_FsLXxgtlnusZXW04OGAs2-PmirpFanjOFZEwfQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQttjqVntBIyPjHoytWMUaIPcxcQ-lP0nypx_Yf18Ex8g%26oe%3D6B02CBF7&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| MXN | [MXN rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F738303933_2082142922514658_5654975035703609718_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DBD5h-5jZSbcQ7kNvwGXZNSN%26_nc_oc%3DAdpToe7m8adhlsqF945W0jjJXTmBPG9cFwKPa-4l9uvvirECN6rxt0ICEEgP2oPlm2E%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQTHj7TCOjUbmXbza4pr8Sxy0UXDFqOCaqcBnAbHbjRqA%26oe%3D6B02C267&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MXN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737467685_1942444759760824_5108418538792223432_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D8aYJnO6t6coQ7kNvwEh3I4X%26_nc_oc%3DAdo69Bd56XC-_EOgeIH9xdIQa0oL6GYVGO8J7i6n-LlJrwUfUjjJObb1aoQWvPgEd0U%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRpFJq8ArdOrrTQRJGucQOFxJSEqeESXKWpZD4VvSPB-A%26oe%3D6B02A983&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MXN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735010003_1033289046050785_4574233614213498855_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DtD31tP1tzFEQ7kNvwFJec8X%26_nc_oc%3DAdqBzUbxKml3jxjYmGY9N08KEUo9frJ4_4brbmFlTHBhR-mnRZqaT3Wyv4afngLSpUU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTv0sBRhwsx2-lyj3B3NQBb2X80A1O_UaHlrH0dMjEubw%26oe%3D6B02AE0F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| MYR | [MYR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736019878_2036940027213698_6346536453281015409_n.csv%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D_AnDcNfRZ6IQ7kNvwHEtNxQ%26_nc_oc%3DAdoHPo3zyQsLbB3UXGWFAvOYmLDwIZPr7f4PbryK3XMDrKnyzDXQlSGpvH-sR1sXGJQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRh6kITVLq019Ycz2AGb-OlXMm1xlHSi1lHt5i66SSn1A%26oe%3D6B02BAA1&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MYR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737249720_1529462038920457_4883100668876133763_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D89dFUci3oAMQ7kNvwFZAxwW%26_nc_oc%3DAdq8BZR0B6VIw2YHrH6ez3BtR_TnbkOo_WiVc2JkM6pLmWUjDdiJfbwS7qjS2c3w6Qs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSVLBQAa_l6AeQbuuuFRJOrJFxYJ6eSP031QtLlkZf8qw%26oe%3D6B02C62F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MYR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735597616_991741870500391_6460664815430493087_n.pdf%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D6sORRhgQ8mwQ7kNvwHPOTD6%26_nc_oc%3DAdqeixw2xQ_-pnfJp0cbyskh3g8w2JrDP4vn3xcwyhLcnHtOHZyQJDz_FAWvtAhT_kU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTJO3936_-1qXr8GKsAksNotNUnh9gcP3yfzJDBcIhZEg%26oe%3D6B02ACDD&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| PEN | [PEN rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735210839_913840621730202_4639960200844523870_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DF6zZdZCAC4gQ7kNvwEv9T_A%26_nc_oc%3DAdpdI2i--svaKVkYP14bdy7u2a4Ty_-69H-obKBH7pzi-3wdFPyN1rCSoCtFRton6Us%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQO-FQ9Ry11PqjmmiDOGgKka2VmjTaCQX1rHXYXIr5Crw%26oe%3D6B02C10F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [PEN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735608282_2191695831666586_6461143467874321366_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DVzwZj8neVQUQ7kNvwH6CUxS%26_nc_oc%3DAdqmfl1ZyvS0OadMKtbH8CDCNPYEXQt_kbPkomescd-1STOHfjnxU7W70u3-kMe561o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSgulW1c2W0g6j9tyyTcF3rDOUdC3ZG4KFwBs--Bi23Ug%26oe%3D6B02B223&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [PEN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735994319_3400176270160441_2750577549294559078_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DzYoChChQepQQ7kNvwFTySwn%26_nc_oc%3DAdq7HpqaAULxSeUNHsx7havbykpyvQoBolXh2Tg0h42PMrPJ9FSy6GbBjgQWsqu9m6g%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTeIXhkUfoGAY-i313uMDoDxnDmDDeokCHiWKinMzL8Kw%26oe%3D6B02D577&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| SAR | [SAR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F734958344_1400197512001211_1727363918616552387_n.csv%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DpAu3BLLZpl4Q7kNvwGkE1gC%26_nc_oc%3DAdpdRuZoXFonvEeKrR13CAmHvaE1rQ0pJWF9w6DKcPVxVUeki8fvKVmsaq0jKjIgRSU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTOwErOcULLUmgmE_VMyJUI1jmHyN4LojXIqapEypHjzA%26oe%3D6B02CCBD&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SAR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F736045144_4611753665817050_6210021807198769413_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DSplR0dkhdwgQ7kNvwF5NtJv%26_nc_oc%3DAdpcPfLuCqkdByKgJxxDdib377_yQCsebweQzL18vVTjcAzqzmRK1aMS8ztzNBBg0U4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSJzrrR9IWtpkUQjFAwpe-FAV_IfKWjs0_fXSuCZPQ54Q%26oe%3D6B02BC63&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SAR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F737674863_845888481708031_7067407008342933548_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D2T5IAy9fqjIQ7kNvwGvD2mv%26_nc_oc%3DAdpF8BSuzB4ztVSFPC01nQy7F0XhBiGYm4MyllYDwCotoFDRVvHoONK74q0KMEz2CyY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQS9CASWicp0VfcifzXirKgtxfMb-WB-bAGqB2TisdkoKA%26oe%3D6B02C251&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| SGD | [SGD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F738235648_27545834748410359_3612846730455957655_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DlMWbeJx3jZYQ7kNvwE-uUx-%26_nc_oc%3DAdpJFRpabCCDUWLOgf4vMGaxIKnz4QJEDJBVP7MHVcbr5S5LF6NgXWiGwHHcDyLCySQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQfqdyFWLILnxbWnpN-rVGKFCKYKB2qVKqCtuNmdyW0sw%26oe%3D6B02B324&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SGD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735544502_1024960916924033_6280503177956106671_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DK-S_ZnfYiGQQ7kNvwF4CnJZ%26_nc_oc%3DAdqDge5wV_bRh_rkcI8bFZXP1uOv5hqom3vwpEx4WAGRhy_rq4EelsXck7zvA4dB_Os%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQTGpullKlRTOg4z1MlcNspiRjlD_110DzDR5bf91KQYg%26oe%3D6B02DC9D&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SGD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F735687605_1604668864416234_1010790687769924176_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D5R-VtsHTr-wQ7kNvwEOQcdQ%26_nc_oc%3DAdqceeqGBkQnfb7V1eZzYlif69iddqv7DvfoILTpIHd2KfcwnAJ_I01RQzKocJeDAMI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT4Hs3ZcQ8aAN8TtvWTALSZnZGOUGxW4FNP9bCJBMEOcQ%26oe%3D6B02C448&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |

### Updates to rate cards

Below are future updates to our rates. See our [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rate-cards-and-volume-tiers) above for current rates.

Rate cards effective October 1, 2026 - including service rates - are [**now published below**](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rate-cards-effective-october-1-2026) and will be moved to our ‘Rate cards and volume tiers’ section as of October 1, 2026.

Rate updates below apply as of 12am by Messaging account timezone and encompass:

1. Quarterly [updates to rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#updates-to-rates-effective-october-1-2026), for marketing, utility and authentication messages.

   - Additionally, as [announced May 27, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#as-announced-may-27-2026) to provide not 1-month notice but 4-month notice: Moving 9 markets out of respective “Rest Of” pricing region (marked with \* below) with a new authentication-international rate in each of the 9 newly-standalone markets.
2. Charging for [service messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#service-rates-effective-october-1-2026), with rates the same as those of utility and authentication, by market.

   - \[ **New**\] Additionally, Meta will introduce a free monthly tier of 1,000 service messages per business phone number.
3. Charging for [utility messages in response to users](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#utility-rates-effective-october-1-2026) (within the 24h customer service window), which have not been charged since July 1, 2025.

#### 1\. Updates to rates, effective October 1, 2026

**1a. Rate card updates, effective October 1, 2026**

- **Marketing** rates – Increases in Kuwait\*, Mexico, Morocco\*, Saudi Arabia, UAE, Rest of Middle East, Rest of Asia Pacific
- **Utility and authentication**rates –

  - Increases in Kazakhstan\*, Kuwait\*, Morocco\*, Oman\*, Pakistan, Peru, South Africa, Ukraine\*.
  - Decreases in Bangladesh\*, Iraq\*, Nepal\*, Sri Lanka\*.
- **Authentication-international** rates - New rates in Bangladesh\*, Iraq\*, Kazakhstan\*, Kuwait\*, Morocco\*, Nepal\*, Oman\*, Sri Lanka\*, Ukraine\*, as announced [on May 27, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#as-announced-may-27-2026) to provide not 1-month but 4-month notice.

\\* Market is being moved out of its respective “Rest Of” pricing region to be standalone on rate cards. The 9 with updates for utility, authentication and authentication-international rates were [announced May 27, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#as-announced-may-27-2026).

**1b. Newly-standalone markets, effective October 1, 2026**

Meta [announced on May 27, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#as-announced-may-27-2026) that 6 markets would be moved out of their respective “Rest Of” pricing region on July 1, 2026 and at least 9 other markets would be as of October 1, 2026. For those becoming standalone as of October 1, 2026, this means:

| Charge | Until Sep. 30, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| Rate charged | Rate of respective "Rest Of" pricing region | Rate of newly-standalone market |
| Accrual for volume tiers | Volume tiers of respective "Rest Of" pricing region | Volume tiers specific of newly-standalone market |

**1c. Markets with a new [authentication-international rate](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#countries-with-authentication-international-rates), effective October 1, 2026**

- _Effective September 1, 2026_ – Per [below](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#as-announced-may-27-2026), as announced on May 27, 2026, Meta will determine eligibility for authentication-international rates based on authentication messages across not 9 but 18 markets with authentication-international rates, including the additional 9 markets that will have an authentication-international rate as of Oct. 1, 2026.
- _Effective October 1, 2026_ \- Business may be charged authentication-international rates in up to +9 markets _or_ begin to be charged authentication-international rates, per the table below.

| As of Aug. 30, 2026 | As of Sep. 1, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| Eligible for auth-int’l rates. Thus, charged auth-int’l rates in up to 9 markets1 | No change; existing eligibility applies to new markets with auth-int’l rates | Charged auth-int’l rates in up to 9 additional markets, thus up to 18 markets |
| Not yet eligible for auth-int’l rates. Thus, not charged auth-int’l rates in any markets | May become eligible for auth-int’l rates, per messages across not 9 but 18 markets2 | Charged auth-int’l rates in up to 18 markets |

1. Per their [Primary Business Location](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location), businesses may continue to be charged the authentication rate in one of these 18 markets.
2. Meta would continue to provide 30-day [eligibility notice](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#eligibility-email) before authentication-international charges begin.

#### 2\. Service rates, effective October 1, 2026

To-be service rates are [now published below](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rate-cards-effective-october-1-2026).

- _Effective October 1, 2026_ – Meta will charge on a per-message basis for service messages. As announced July 1, 2026, rates for service messages will be the same as those of utility and authentication, by market. Updates to utility and authentication rates (per above) are reflected in to-be service rates.
- There is no change to when a service message can be sent - it still can only be sent in an open [24-hour customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) which opens and resets with each user message.
- **(NEW)** _Effective October 1, 2026_– Meta will introduce a monthly free tier for service messages.

1. Each business phone number has one shared free tier of 1,000 delivered service messages per month. Both 1:1 and group service deliveries draw from this same free tier. A 1:1 delivery consumes one unit; a group send consumes one unit per delivered recipient. Meta charges for service messages after the free tier has been used.
2. Unused service messages in the free tier do not roll over. The free tier resets monthly for each business phone number (for example, 1,000 for October with no roll-over; 1,000 for November with no roll-over).
3. If you do not have a payment method for your WhatsApp Business account, Meta _will_ deliver service messages within the shared free tier but _not_ deliver them after the free tier has been used. To ensure continuity of your service messages, please ensure you have a payment method in [Billing Hub⁠](https://business.facebook.com/latest/billing_hub/).
- The only service message type that will continue to **not** be charged for all businesses as of October 1, 2026 is a [reaction message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types). These messages do not count toward the 1,000 free monthly service messages by business phone number. Separately, service messages remain free for [eligible governments and non-profits](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#service-pricing-policy-for-eligible-governments-and-non-profits), and are charged differently for [AI Providers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers).

The pricing type (`<PRICING_TYPE>`) in the `pricing` object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks will change as follows for messages with a pricing category (`<PRICING_CATEGORY>`) of `service` or `group_service`:

| Which messages | Through Sep. 30, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| `type` | Charged | `type` | Charged |
| 1:1 service messages in the free tier, per business phone number | `free_customer_service` | No | `free_customer_service` | No |
| Group service messages in the free tier, per business phone number | `free_group_customer_service` | No | `free_group_customer_service` | No |
| 1:1 service messages after the free tier has been used | `free_customer_service` | No | `regular` | Yes |
| Group service messages after the free tier has been used | `free_group_customer_service` | No | `regular` | Yes |

##### Service message in the free monthly tier

For a 1:1 service message delivered while the business phone number is within its free tier:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "service"
}
```

For a group service message within the free tier:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_group_customer_service",
  "category": "group_service"
}
```

##### Service message that is charged

For a 1:1 service message delivered after the business phone number’s free tier has been used:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "service"
}
```

For a group service message delivered after the free tier has been used:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "group_service"
}
```

#### 3\. Utility rates, effective October 1, 2026

- _Effective October 1, 2026_ – Meta will charge for utility messages sent in an open [24-hour customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows), as [announced July 1, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages#upcoming-pricing-updates).
- There is no change to when a utility message can be sent; businesses can leverage a utility template message to either reach out to or respond to users, thus even when there is _not_ an open customer service window.

The pricing type (`<PRICING_TYPE>`) in the `pricing` object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks will change as follows for messages with a pricing category (`<PRICING_CATEGORY>`) of `utility` or `group_utility` that are sent in response to users, within an open customer service window:

| Which messages | Through Sep. 30, 2026 | As of Oct. 1, 2026 |
| --- | --- | --- |
| `type` | Charged | `type` | Charged |
| 1:1 utility messages sent in response to users, so within the 24-hour customer service window | `free_customer_service` | No | `regular` | Yes |
| Group utility messages sent within an open group customer service window | `free_group_customer_service` | No | `regular` | Yes |

##### Utility message sent in response to a user

Through September 30, 2026, the `pricing` object for a 1:1 utility message sent within an open customer service window is:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "utility"
}
```

For a group utility message sent within an open group customer service window through September 30, 2026:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_group_customer_service",
  "category": "group_utility"
}
```

As of October 1, 2026, the `pricing` object for a 1:1 utility message sent within an open customer service window is:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "utility"
}
```

For a group utility message sent within an open group customer service window as of October 1, 2026:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "group_utility"
}
```

#### Rate cards effective October 1, 2026

Below are future updates to our rates. See our [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rate-cards-and-volume-tiers) above for current rates.

| Currency | Rates (csv) | Volume tiers (csv) | Rates and volume tiers (PDF) |
| --- | --- | --- | --- |
| USD | [USD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789612890_1382606183999337_7470194220917189092_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DG4wU7X_Fbu0Q7kNvwGNophD%26_nc_oc%3DAdqxIySSHbl3kTr-N0wu9hdJA3lO_j18qN9-oZ0z4EZF8JQZPo5DB4NqzyCnjiHT62M%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSGL5SDDBlQz7yvjX7p8v4kGLOwLj7Upf59toG21nRNhw%26oe%3D6B02AFD0&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [USD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F820199048_1618088013285311_1658551415709480180_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dojk8bm1Tig4Q7kNvwFRXIKx%26_nc_oc%3DAdpgGzk2CdIoUVssrVFETGN6Ej-fvEX8BNicPNyDl7za0EXZ0Pv2AzK97lwSipZ-Wcw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQWdkjSa0gmEa0phDXqcz8StH6nREdb66aLR7xl4QDWjA%26oe%3D6B02CEA4&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) 2 | [USD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F820211458_1047247421642229_482683771557747283_n.pdf%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DNRqLRG9pGawQ7kNvwFaKVEt%26_nc_oc%3DAdpPLxfXiuOo5k46bWAvdDnMTpfGQf2SWK3zxnmpYNNI6MdN63sS4Ntp43KVEOrFiSA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTXxhNTGqSn3P48rBiFGMk1hf8Xq4JYJgpApUopdUMKQQ%26oe%3D6B02C499&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) 1,2 |
| AED | [AED rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788545459_39274505252148832_7885097663818324357_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DwrZIyPlWd6AQ7kNvwGPCp_M%26_nc_oc%3DAdpNRYj6PVlnKEl69F2oZ08SKwwt1Zl6YRsviARS0AR7zZHjugy4haKsOf7G6IC3_cA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTrn3_9zAD3i6pIK40VHWf6mhY5bqRbH2TgkD4MDLaoJQ%26oe%3D6B02CC84&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AED volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788060386_1113414568024139_3347393786172996246_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DRs68SJpfpRwQ7kNvwGRWtCZ%26_nc_oc%3DAdp7h-MGziwXJkIhUbFNczxBoM-pyqgTTHpErOECfjiyW8c8ZPPtV0r_aXHBn8ooV5o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSp2LuXZ2T_k9XdhWn55MZWyCDCY35Yy-mc8mfHr5SvAw%26oe%3D6B02CC8F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AED rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F791254733_1066020612951271_9034811995393858562_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DxhwdCAUzCfEQ7kNvwG1-GKo%26_nc_oc%3DAdpjCVTlLS0Wt0OSvZxOyEF3Z4-bpvfCQR90pj0KubqoGF9f5pNliPZm5nN4igzUo1c%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRFo9HRPD2HiOdNqGOMYC40E22ndjw1VFXe9dbP416mzg%26oe%3D6B02A982&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| ARS | [ARS rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789432066_914285148412286_5948428300359490658_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DIjAIIRCmqm4Q7kNvwFl2Vxq%26_nc_oc%3DAdp_I7B9imFsdwMvnIMecfsXfRBGYGhvPKyiA9K8pWmHxcBol9840pdSk6iGAS1nyyY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRt6DpNAcJoyybc3ADA3-EtH6EkkOvULWp1uhrmvQhXAQ%26oe%3D6B02D94C&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [ARS volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789612888_2172844046973179_2455174004751624013_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DuZyhv_mbldAQ7kNvwE9nPrT%26_nc_oc%3DAdqtp6_xIJ2jWkJ_Ykku5uxNRY4l8KyyU3vsvcTMLLrZx_OupPZAN1lW5ytaP7K9QH8%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQThHlN_clqzfcST411g1N2QcHYdgANq1SJ5Xsl9yxLggw%26oe%3D6B02C4A8&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [ARS rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790434572_920836580673631_5684421446796605200_n.pdf%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DE6rgo57WV1sQ7kNvwEQmaw-%26_nc_oc%3DAdpOS1wQMwgGTwkoZ1Ak2y4fFKtA-SWCtDqZW11Ld8j9QqPt49myrdHTkPmFtj-2_ho%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQTEjhMryrqHz5TWljThezfqnC_CGF_OPBM1l0TOpU4Kw%26oe%3D6B02D85D&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| AUD | [AUD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788414398_1117250833967158_2517816147227107940_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DBaW8Nnz4PyYQ7kNvwFlPVVf%26_nc_oc%3DAdr9_L2vaBghutBRoOrPCg-zXLLbRP67nKZj5ktzNios-OGLUCcmqiy7dRLh7dmnIfg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQR889pOKhH3Tk_vDmBDHtup1ZxgIlnIF6QSbAUQS_HW1Q%26oe%3D6B02D757&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AUD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788196781_2519657628501351_5367652124621323866_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D1hfdWfp31PQQ7kNvwEOzqra%26_nc_oc%3DAdpMmBlwWvZljtcAJwkm2Fp6zorfXmobee_BGjO-u1hwCDHpE4RzoNk1vKQ0i8p_RVQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTKO5BIE2wToI_gPwef1egVUgc0uO3qX0sdgjLXfIjnyQ%26oe%3D6B02B8E7&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [AUD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789161468_1123243323360619_109357765940973298_n.pdf%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQZ58vups2nwQ7kNvwEKStFM%26_nc_oc%3DAdpRMcbDV1_o2tPQTBE2n-quNF_BKQsgnYVU991d4u2CSMxzQ2wgjfIOdr2i4-cIRFo%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQbE0WIPBlWWszNN2aYyJdtTypG8YV3wtJv-s1ScralLg%26oe%3D6B02AAE9&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| BRL | [BRL rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790628192_1593439225505177_2489735051397581416_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DeMmfTdh9Z_kQ7kNvwGj5-9U%26_nc_oc%3DAdo3HQQcM47m4ORhmayo1n7QrFnCkzUgD-4ko0ivTr7hMdW01m3R_0olJqVYrWItYuw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRhFYid6l5ubLN6gUrM3ybgReautpWum77P9FRRRBzmJQ%26oe%3D6B02CAB3&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [BRL volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790341074_4490892384531927_5919644806862347016_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DV83_VynTdBYQ7kNvwGL6Dqx%26_nc_oc%3DAdpWsacYQ1g1yDNAL2Ehj66HwtevWZqFf7k-nACClBTU_TcYMwcaBqFMNree86EV22o%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTmQxzfMdsNx3ZR4LiEQ_LNDUrl_jN8qlJy-_ViVkw1uA%26oe%3D6B02D90E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [BRL rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790651256_1774800986892612_5227901925650809427_n.pdf%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DN1JsBRtvk_YQ7kNvwHCYVqf%26_nc_oc%3DAdpyzyAP6Cx4oWuK5_fN4ZovkwmERHFCPq56uhS-dNHnMbNz5YhEQKG5oQdx2fTI3NY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSdITFSuzWWDsuupi7K2tm5xUcdsfh2wp3cxvkzSH3mRg%26oe%3D6B02CB02&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| CLP | [CLP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F791144087_2711508805913200_2133378135146288044_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D6xPsduWWFEEQ7kNvwFnwGE7%26_nc_oc%3DAdrEV3DL_ZaZ2Xu8EYCLM470AXe8T9Vq0N6EbGAHREoJ6Al9ys1Mav19dtHNyTklLyU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTw8FF4PJ_IixUapWh6YF-cmCN9d-JH1bTu1H5NA5Bx4A%26oe%3D6B02B876&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [CLP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F787718124_1067709819562315_6714045422259630639_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DnmdXCnTAoqQQ7kNvwG0ny8F%26_nc_oc%3DAdpjOYgYjeQ4sQLEtt-BXrUsiiBVi-_4MTCSSLl69o1lhJ74lV-m85MGbaZWcNkCPGk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSSA962hI8bDb_QbyS0v7z3xOiZEhLq-R_NQRNbB5YsDg%26oe%3D6B02C5AA&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [CLP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F791280600_2159211781670402_8227714103831804975_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DvySLdoECrnEQ7kNvwHoZyxx%26_nc_oc%3DAdr9w-IErygFRPP-n_Df0r9vG82_qOLRidy4gAT2DNS710odhKpZIMi0J6KPUxNECuA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT837sqLut1SsEre2AHYsq0Ce-Q1hyd5XQCedAbyRag-Q%26oe%3D6B02C7ED&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| COP | [COP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789740745_1989457894930581_212461347617315538_n.csv%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D0AlCK3Z-Dr4Q7kNvwHlK-xU%26_nc_oc%3DAdoQvigvW2PkOkxoBXOSkK9YlQOobLGl3KO7cGp0lF9RJ41nXQ2tlSflciXh-gNKW2I%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT_GYxnVa1igPVv_GebZnnoBiZ4qqrzAMciST2UYVq_7A%26oe%3D6B02DAD0&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [COP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789934534_1452561773590373_1271639899761646361_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dir6JDkrimmEQ7kNvwGYM_5d%26_nc_oc%3DAdqEEKjU2PS3b4TjGSju4uxfUEUxqZXQkg4XTtSJsE-Z2AOzofC350LulolAfWLvQ7c%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRjIaVAU_wEzQoBdqqol2m4mTCoCwXhItHmdqlDLvA4LA%26oe%3D6B02D94A&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [COP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790434579_2135918393706611_7097348096410157439_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXPbtYqFiNBsQ7kNvwHsnF7U%26_nc_oc%3DAdrgrUi3AZLkL_4PeQIbXLpqgGMuJ3L32Yfm-6UFwJLlKcBSTYvbMxqCUp2-gWVQM38%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTxVp3EONisxzbHbwCiawvP9GX4tVeqgy_s8vciLqxf8g%26oe%3D6B02B920&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| EUR | [EUR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F787997047_1563064938100352_5618462220250756823_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Di2uQ_CqMJnAQ7kNvwEsBn-C%26_nc_oc%3DAdp7r5XxnLLghbuRYCDV3ORqWQj-0obwUdAhBDM5AhUAcU_b82XlGEVkGKD9S_N9dLY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQReHUhaezrhN3zDOOLvN6Pjg3mYN6G2DVXRvCAg7lIJQw%26oe%3D6B02ADE6&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [EUR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F787718119_3229552673894826_4448032146154053788_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DlzyE_VpU-tUQ7kNvwGkg3Zl%26_nc_oc%3DAdqdCwnueuN6Yk0L6hQ_piV9j2US34awQz_ulGKJnXxwatIwHXdNk8SG3Jt4LClcMew%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRIYX8bl9xaOOcz5sfWnz6_L0xS-iccEKW9UOBL605Pag%26oe%3D6B02D148&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [EUR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788017922_1418001746893906_6480113727602558351_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DQJC25jy2348Q7kNvwFeOB6V%26_nc_oc%3DAdpkD0jAN6bfWHt0ty2tUF9cuYeVPOJsrxhT3Wsjx7waIUvDwVT7ZSVNLeGHFnZ6vlE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRyY7SUxY93eqB1odV1ke7h-lTCyeUwa8mjomtqWJvpTA%26oe%3D6B02CEAD&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| GBP | [GBP rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788060376_3004931896523501_8013857998205900484_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DF2gvirRIqQUQ7kNvwEg5Skl%26_nc_oc%3DAdqSTCzLTqDpB41-jU2zGxJAdhhPQuW8fpr4DZoEFBeQtIzWJv_YtaH1AIzULMTTdQI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT0gPkonzmCSXEeOHUGzoQ7-6HxeLOg6NA0W81KkYRC4Q%26oe%3D6B02AD3B&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [GBP volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789327274_1685885872513402_3794803288911415108_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DjkLf9cO4uugQ7kNvwEnrdBQ%26_nc_oc%3DAdr50SmRRlP1VNzY1_fvQg1D01yn4ZVbG03mAxH3c9bSFCaiTkEHoPP4aFuFUdBjhUk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQWEjhAs9amrlG-YApfWmSS8_m-r-KCip16TlAa5OkKQQ%26oe%3D6B02BC06&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [GBP rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789760288_1136080278806236_8019656140258634356_n.pdf%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DnvA5b1TFy0kQ7kNvwGw5zc9%26_nc_oc%3DAdpduKM5Syt6Z5AEJrNx0lKo6ApoLdDhqLo_Qjp9AvCn5LeytqPpeveprqCBMFyaqwk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTJjQPlPPatRaMRBQPKaPH0XMn5fT0ma3AzEX9gdblzfQ%26oe%3D6B02AF4D&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| IDR | [IDR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788592723_38623693477214316_8055541768225154067_n.csv%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DmYq4fysvZTkQ7kNvwGxjVM1%26_nc_oc%3DAdoa9Jm4jvmbTcCROp_wjL5PelUd2bmkixqQdNfboqCJVlQ0LWOYjwFx9tuL-Nrssvw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTsY2gFKPk1ePouPFLm4uqTENX7sorSoUOO5UazUabAFg%26oe%3D6B02D8FD&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [IDR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790544474_3087547281450242_222100451689403121_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D6kRj1XqTMXMQ7kNvwFw9uvf%26_nc_oc%3DAdpTJuJFa0WO5awMLIxQ5hfncf42zz8LaOrLMrPWe46LxpklNjzzvVX2e2nQ9cGACHk%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTOafJAUmIBBodtmQKX8S3LztyPSYyTbrgl2b15kvoUZw%26oe%3D6B02C3B0&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [IDR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789612887_1347467550801012_8005390950553363571_n.pdf%3F_nc_cat%3D104%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dmyk9UET9qqAQ7kNvwFrHloo%26_nc_oc%3DAdo-hpaC2dxLKvnDwK8vYd7cxA7PrgNKC9sa7wNAHIUVgss-CAMacBK7VnyA-gwKqcA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRcIumePoUVO02k6DZaPmY8MjJsCQOGv5U3SFOiqLUkAg%26oe%3D6B02DCD0&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| INR | [INR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790341025_1875066487192593_1789047529793124465_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DsmfPBi97xCQQ7kNvwFuBiVF%26_nc_oc%3DAdqxGBXXhJSmKQp2e1EG5fbrXQUelh1k0QTQI1ur-CKKT5R_Goy1HAX74-KKuQRwaNw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSGSUuF1rFb0HccFAUz1wlSKhuNPuplR4JCEVUaMe9yag%26oe%3D6B02C665&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [INR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F787936041_1556013745726091_7239601266642325792_n.csv%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dcxb9DnPO6E8Q7kNvwHyI2nh%26_nc_oc%3DAdpwegB7tdIbMO2RY41Tbo5BX1MnWcmW-xKu3KG3Bm544FnwP3ya44YS2-hgbysWbq4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSfBCZh35AcrHI9hcMr6cPf3KC7le1bDqC-ehakKOMH9Q%26oe%3D6B02D279&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [INR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788439497_1586228703051683_3720180082875890903_n.pdf%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DXvlL1rffBuAQ7kNvwHtIQLt%26_nc_oc%3DAdo1oJZPftKsPVmJlq5NPehMSLrR9a4806mhdEdcYJoxy4jYKA5hIsIbRnMo8ke6mcY%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQR9jk18KL6ZjOj7Tf37bz8-DdBH2DrFdLIlcintc6_MOw%26oe%3D6B02D44E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| MXN | [MXN rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789327282_1765078951469633_6934180456045800635_n.csv%3F_nc_cat%3D103%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DcSbeFNs8gNAQ7kNvwHRq65y%26_nc_oc%3DAdqXDsMMU_lFJM-BEHAx_r39JBABLia-q3so1hgFllqA8OM9zX8BqofNBQxuRIQeqqI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRkWPcwjs3yOniUvz-CqQHnNt8oV8l-JdFUHQjuM8YbdQ%26oe%3D6B02D4AF&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MXN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789217819_1726604708938561_69669547083680742_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DVBmK5kZrK3IQ7kNvwHjdN1M%26_nc_oc%3DAdrnumRyPYWGLf3h9EwNRjmRsw9STy0RZu5Tzf4tSTI1eTwnQr7_MiHxQILZXEt_XQQ%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTwlO_R8ewiZao-mSHeXsyptDxhNQdTvT7n08-PNxjDVA%26oe%3D6B02BBAD&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MXN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789612887_1881173882857474_8151060613510810562_n.pdf%3F_nc_cat%3D109%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DdQR9UZbcfJQQ7kNvwEvjtXZ%26_nc_oc%3DAdowLbe--UMLgsce_ZIFkodHS6Fi1a3B8Wv9VOYhd6HF4Q0_ZsR3aXyH8S3GgM4ECYs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQ8_HH94SI7gEfbf3xJB_7jS2A_idOF5hwepu2wJYeY8Q%26oe%3D6B02B414&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| MYR | [MYR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790400570_2551331105313534_1488999289416990092_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DUO52U_-rsuIQ7kNvwGZtX3i%26_nc_oc%3DAdrDEUQHVg4S-12lwh_gpmXeTjYcRzIb3lVfV_s1MV8UJELsXkRNyrCkUUPkwrmegSw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRShl9YKresO9FCZ9-Kwxnmhj-O2VunTZhHh2Qhhxsu6Q%26oe%3D6B02C2D6&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MYR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F787342374_2124196815164385_4278311203605842112_n.csv%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D0QwaLoL4S1wQ7kNvwEkjgEa%26_nc_oc%3DAdpSyCHv5xdLOaaCgwA3EXP1FWjVUPaNS-lUJQok3D9s71M9UOL1E3UJCEN-Tt1B8c0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRVEvEkptZABI-vzJk5lgVv5h55F3guyllATYFF9PaKfA%26oe%3D6B02B91F&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [MYR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790198272_1599444045149972_5520932081492091822_n.pdf%3F_nc_cat%3D108%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D8vMRVZ6g1wYQ7kNvwFGWNkQ%26_nc_oc%3DAdorwYN0kX4SNvC5dztXwlBMlE4ao-YYrHwdwaFe9SR5FFqY7T2Yf8sttknAjYqGt8Y%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRnGt19d9Pc7thneEomLssk2uosvX6P7A402-o7ydWVyg%26oe%3D6B02BA5E&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| PEN | [PEN rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790684218_1741382563759777_8773226672546507300_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DZtmTdoaZTkIQ7kNvwHfAsHb%26_nc_oc%3DAdr_RF2g4ISc28scBwocLQg-fftxCIAvrjDiez3-aJrBLKAERrL4hf2QwcKEt5IVeUw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQS1uVXXdWmmQNMftcoRk4VclsfTig7E7lvavpTFbv0jKw%26oe%3D6B02C7C6&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [PEN volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F791443296_2288527928578016_5748876114727582520_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DD0NuIPsR2poQ7kNvwExVB-G%26_nc_oc%3DAdpwQoRQ_DS3L8h89kCD0qHY0NBaoL2frSYrzMVoIl9O65Yh96SzsITQ3-dGRiPoHnE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTU95zBOT6gT0J0IWo6Mf_JmeiiA3d4jyp7i9_6UoDJ4w%26oe%3D6B02CDD1&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [PEN rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F789498665_1524618236087100_7263014998600544939_n.pdf%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DIEhNpTEUCRAQ7kNvwEKijqr%26_nc_oc%3DAdrSr8dfSnWsn1dFL6D_JRUCinJ-spa7p_vGeulNx4MP7oHa4x9guRMcUBHMQaEmATg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTa5RZvANV4QXpvDopbQT4ZvOELFdhdgcf-Gy_hXuryDg%26oe%3D6B02BB5D&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| SAR | [SAR rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790310350_1273933831487113_6486461986245290371_n.csv%3F_nc_cat%3D101%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dp0x1a-33LawQ7kNvwGc_3xl%26_nc_oc%3DAdpUoUhharDdhdelK54ztw5ufR3DspW1Qga2mqvzpWfvPyIa6Z5lg-hZhLK9eyPNDzI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQSGV0djuIPu2GlCqUrE664g_Rt4tV77BO6c4o64iDo8TA%26oe%3D6B02B617&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SAR volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790614964_2525843101218680_965157759075397040_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DkABQopWSZ4AQ7kNvwG26j4F%26_nc_oc%3DAdpzbq3h28Vn-x0svhf8BI2_iiSl6zWVrVmvRqcmAQ652uFDTux9Mr1t--qVYE9-1fU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQkPYswDvcSUofO-E_EqNmuq-g3jIkPYrVoX2UL7HQjIg%26oe%3D6B02B529&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SAR rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788001847_1753055675933300_8211110253054789902_n.pdf%3F_nc_cat%3D107%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dgr2SW8WDVAYQ7kNvwEFmeca%26_nc_oc%3DAdr4Fc2eGH7rw0H2ElU9nKrPFnEnDxeCFKzFrBLsXyHjQAW_spz-6wAdm9IK5odpLMI%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQQwIiooxdqH-qNYZKEVyY9HOmBky8t-mc_PGt9WupmAnQ%26oe%3D6B02DDDF&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |
| SGD | [SGD rates](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F788780259_1086199834109212_257462832028222236_n.csv%3F_nc_cat%3D105%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DcNNmFx4cSw4Q7kNvwE2QD4f%26_nc_oc%3DAdrCcchdamHjpzZMrBTFySrV56s0xqKGqzEHrkcbkI2lAHtLAR0gCoEdQB4ubfGz6Q4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQT2bsH4m-Eo3Vh7ShTxqlVHdknhl_ILGa-KbqVg24udAg%26oe%3D6B02CD3B&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SGD volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790310365_1071749778563626_2365920950275637660_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DazDUTmwegMMQ7kNvwFhCG8M%26_nc_oc%3DAdoRoNeYBHKDxMvYOOSsBq8PR-uYCfADNAvxHhj7t8r3mIwjm4TY08kEobuEjWz5YHg%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQRfcNs7S2TprJT5yVMSRql3Mb2DH_YnYqCtw4PmE_pDLQ%26oe%3D6B02C585&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) | [SGD rates and volume tiers](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F790750019_1080446407773553_2169333869029862282_n.pdf%3F_nc_cat%3D100%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DdBQvdz075mAQ7kNvwGvohzg%26_nc_oc%3DAdq7tBJ2rPPYG42LNcsO0pEQwlZew7SUoApf40o2G9nLGs94XW-4UHsxGXiWCdjdDNA%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DI5vn7JCZ7mZXFaxtKm9FVg%26_nc_ss%3D7b289%26oh%3D00_AQTP2gHERQPFEOC_ZSts6eCAPMrmV8LfYIDAUmucVAyJ8A%26oe%3D6B02DB78&h=AUB-GShHFoFTZM4rHEermhe128yDP58tQyeE46zyvVpRXFI16tzqdNdqv4IW707TfHiD7FrSnK2tpgaWiJtUZMRIH0l0Yyo8I1sQ1l_EmVuqQg-t2N3Sca1i5ycSgJ6Bl5N2IZW0tell2XuzzHRpAQgJPBM) |

1. For USD only - The PDF contained errors for volume tiers of specific markets. This was updated as of Sep. 14, 2026.
2. For USD only - The PDF and CSV of volume tiers contained errors for Rest of Central & Eastern Europe; it showed updates to 2 of the tier rates. There is no pricing change for Oct. 1 ‘26 for this pricing region. This was updated as of Sep. 24, 2026.

#### As announced May 27, 2026

To provide more than 1-month notice - more time to plan and prepare - Meta shared pricing updates launching October 1, 2026 by June 1, 2026. Consistent with July 1, 2026, Meta will move additional markets out of their respective “Rest Of” pricing region to be standalone on rate cards. Below are at least the markets Meta will move out, and the corresponding updates to rates. Meta will announce to-be rates no later than September 1, 2026, per the [pricing calendar](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#pricing-calendar).

- Bangladesh\*, Iraq\*, Nepal\*, Sri Lanka\* – Lower utility and authentication rates, plus a new authentication-international rate that is higher vs. the current regional authentication rate
- Kazakhstan\*, Kuwait\*, Morocco\*, Oman\*, Ukraine\* – Higher utility and authentication rates, plus a new authentication-international rate that is higher vs. the current regional authentication rate

### Pricing updates effective August 1, 2026 and October 1, 2026

Pricing updates for Meta Business Agent, service, and utility messages will launch on August 1, 2026 and October 1, 2026. Refer [here to learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages).

### Billing localization for Brazil and India

**Brazil**

For Brazil, gradual roll-out began as planned on July 1, 2026. As of July 16, 2026, all eligible Solution Providers and directly-integrated businesses can create new Messaging accounts in BRL.

_Effective July 1, 2026, as of 9am PT_ – Only Solution Providers and directly-integrated businesses whose Sold-To country is Brazil in [Billing Hub⁠](https://business.facebook.com/billing_hub/legal_entities) (eligible customers) can create new Messaging accounts in BRL (Brazilian Reals). Learn more about billing localization for Brazil [here⁠](https://www.facebook.com/business/help/4344414845795884).

Per-message rates in BRL are now published [below](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#updates-to-rate-cards). Charges from any BRL Messaging account will be invoiced in BRL by Meta’s local entity in Brazil, Facebook Brasil.

As a reminder, eligible customers must ensure all Messaging accounts in their business portfolio are migrated to BRL by June 30, 2027 to avoid disruptions, since as of July 1, 2027 Meta will no longer deliver the messages of non-BRL Messaging accounts of eligible customers. To make this migration process easier and faster, use the [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), which is available as of June 1, 2026.

**India**

Billing localization launched on January 1, 2026 for Solution Providers and directly-integrated businesses whose Sold-To country is India in [Billing Hub⁠](https://business.facebook.com/billing_hub/legal_entities) (eligible customers). Learn more [here⁠](https://www.facebook.com/business/help/2301408543603167).

Eligible customers must ensure all Messaging accounts in their business portfolio are migrated to INR by December 31, 2026 to avoid disruptions, since as of January 1, 2027 Meta will no longer deliver the messages of non-INR Messaging accounts of eligible customers. To make this migration process easier and faster, use the [Currency Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency), which is available as of June 1, 2026.

### Previous rate card updates

- Effective July 1, 2026 at 12am by Messaging account timezone, the rate updates below applied:


  - Hong Kong\* – Higher utility and authentication rates.
  - Hungary\* – Higher utility and authentication rates.
  - Italy – Higher marketing message rate.
  - Poland\* – Lower marketing, utility and authentication rates.
  - Qatar\* – Higher utility and authentication rates.
  - Romania\* – Higher utility and authentication rates.
  - Singapore\* – Higher utility and authentication rates.
  - Spain – Higher marketing message rate.
  - United Kingdom – Higher marketing message rate.

\\* Until June 30, 2026, messages to users in these markets were charged the respective regional rates (e.g., Rest of Central and Eastern Europe for Poland). These markets have been moved out of regional rate pricing to be standalone on rate cards, with market-specific rates.

For utility and authentication messages – Volume tiers for these markets are now market-specific. For example, messages businesses send to users in Poland a/ no longer count toward the volume tiers of Rest of Central and Eastern Europe and instead b/ count toward the volume tiers of Poland.

- Effective April 1, 2026 at 12am by Messaging account timezone, the rate updates below applied:
  - Saudi Arabia – Higher marketing message rate.
  - India – Higher authentication-international rate.
  - Pakistan – Higher utility and authentication rates. No change to the authentication-international rate.
  - Turkey – Lower utility and authentication rates.
  - 8 new billing currencies introduced: ARS (Argentina), CLP (Chile), COP (Colombia), MYR (Malaysia), PEN (Peru), SAR (Saudi Arabia), SGD (Singapore), AED (United Arab Emirates).
- Effective January 1, 2026 at 12am by Messaging account timezone, the rate updates below applied:
  - India - Higher marketing rate.
  - France, Egypt - Lower marketing rates.
  - North America - Lower utility and authentication rates.
- Effective October 1, 2025 at 12am by Messaging account timezone, the rate updates below applied:
  - Colombia – Higher utility and authentication rates.
  - Mexico – Lower marketing rates.
  - United Arab Emirates – Higher marketing message rate.
  - Argentina, Egypt, Saudi Arabia – Lower utility and authentication rates.
  - Zimbabwe is mapped to our “Rest of Africa” region vs. “Other”. Messages delivered to WhatsApp users with a +263 country calling code (Zimbabwe) will be charged “Rest of Africa” rates.
- Effective July 1, 2025 – Lower utility and authentication message rates across several markets, to ensure pricing is on-par to alternate channels for these use cases. Marketing conversation rates became marketing message rates.
- Effective April 1, 2025 – Lowered [authentication-international conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Nigeria, Pakistan, and South Africa.
- Effective February 1, 2025 – Lowered [authentication conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.
- Effective November 1, 2024 – [Service conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing#service-conversations) are now free for all businesses.
- Effective October 1, 2024 – Updated [marketing conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) in India, Saudi Arabia, the United Arab Emirates, and the United Kingdom.
- Effective August 1, 2024 – Lowered [utility conversation rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates).

### Authentication-international rates

Specific countries have an authentication-international rate. Our rate cards reflect these rates. See [Authentication-International rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) to learn about these rates and if they apply to you.

### Country calling codes

Charges for messages are based on the country calling code of the recipient WhatsApp phone number. The table below shows how Meta maps country calling codes and ISO 3166 Alpha-2 country codes to countries or regions. If a country is not listed below, it maps to **Other**.

| Markets | Calling Code<br>(and network prefix if applicable) | ISO Country Code |
| --- | --- | --- |
| Countries<br>Argentina<br>Brazil<br>Chile<br>Colombia<br>Egypt<br>France<br>Germany<br>Hong Kong<br>Hungary<br>India<br>Indonesia<br>Israel<br>Italy<br>Malaysia<br>Mexico<br>Netherlands<br>Nigeria<br>Pakistan<br>Peru<br>Poland<br>Qatar<br>Romania<br>Russia<br>Saudi Arabia<br>Singapore<br>South Africa<br>Spain<br>Turkey<br>United Arab Emirates<br>United Kingdom | 54<br>55<br>56<br>57<br>20<br>33<br>49<br>852<br>36<br>91<br>62<br>972<br>39<br>60<br>52<br>31<br>234<br>92<br>51<br>48<br>974<br>40<br>7<br>966<br>65<br>27<br>34<br>90<br>971<br>44 | AR<br>BR<br>CL<br>CO<br>EG<br>FR<br>DE<br>HK<br>HU<br>IN<br>ID<br>IL<br>IT<br>MY<br>MX<br>NL<br>NG<br>PK<br>PE<br>PL<br>QA<br>RO<br>RU<br>SA<br>SG<br>ZA<br>ES<br>TR<br>AE<br>GB |
| North America<br>Canada<br>United States | 1<br>1 | CA<br>US |
| Rest of Africa<br>Algeria<br>Angola<br>Benin<br>Botswana<br>Burkina Faso<br>Burundi<br>Cameroon<br>Chad<br>Republic of the Congo (Brazzaville)<br>Eritrea<br>Ethiopia<br>Gabon<br>Gambia<br>Ghana<br>Guinea-Bissau<br>Ivory Coast<br>Kenya<br>Lesotho<br>Liberia<br>Libya<br>Madagascar<br>Malawi<br>Mali<br>Mauritania<br>Morocco<br>Mozambique<br>Namibia<br>Niger<br>Rwanda<br>Senegal<br>Sierra Leone<br>Somalia<br>South Sudan<br>Sudan<br>Swaziland<br>Tanzania<br>Togo<br>Tunisia<br>Uganda<br>Zambia<br>Zimbabwe | 213<br>244<br>229<br>267<br>226<br>257<br>237<br>235<br>242<br>291<br>251<br>241<br>220<br>233<br>245<br>225<br>254<br>266<br>231<br>218<br>261<br>265<br>223<br>222<br>212<br>258<br>264<br>227<br>250<br>221<br>232<br>252<br>211<br>249<br>268<br>255<br>228<br>216<br>256<br>260<br>263 | DZ<br>AO<br>BJ<br>BW<br>BF<br>BI<br>CM<br>TD<br>CG<br>ER<br>ET<br>GA<br>GM<br>GH<br>GW<br>CI<br>KE<br>LS<br>LR<br>LY<br>MG<br>MW<br>ML<br>MR<br>MA<br>MZ<br>NA<br>NE<br>RW<br>SN<br>SL<br>SO<br>SS<br>SD<br>SZ<br>TZ<br>TG<br>TN<br>UG<br>ZM<br>ZW |
| Rest of Asia Pacific<br>Afghanistan<br>Australia<br>Bangladesh<br>Cambodia<br>China<br>Japan<br>Laos<br>Mongolia<br>Nepal<br>New Zealand<br>Papua New Guinea<br>Philippines<br>Sri Lanka<br>Taiwan<br>Tajikistan<br>Thailand<br>Turkmenistan<br>Uzbekistan<br>Vietnam | 93<br>61<br>880<br>855<br>86<br>81<br>856<br>976<br>977<br>64<br>675<br>63<br>94<br>886<br>992<br>66<br>993<br>998<br>84 | AF<br>AU<br>BD<br>KH<br>CN<br>JP<br>LA<br>MN<br>NP<br>NZ<br>PG<br>PH<br>LK<br>TW<br>TJ<br>TH<br>TM<br>UZ<br>VN |
| Rest of Central and Eastern Europe<br>Albania<br>Armenia<br>Azerbaijan<br>Belarus<br>Bulgaria<br>Croatia<br>Czech Republic<br>Georgia<br>Greece<br>Latvia<br>Lithuania<br>Moldova<br>North Macedonia<br>Serbia<br>Slovakia<br>Slovenia<br>Ukraine | 355<br>374<br>994<br>375<br>359<br>385<br>420<br>995<br>30<br>371<br>370<br>373<br>389<br>381<br>421<br>386<br>380 | AL<br>AM<br>AZ<br>BY<br>BG<br>HR<br>CZ<br>GE<br>GR<br>LV<br>LT<br>MD<br>MK<br>RS<br>SK<br>SI<br>UA |
| Rest of Western Europe<br>Austria<br>Belgium<br>Denmark<br>Finland<br>Ireland<br>Norway<br>Portugal<br>Sweden<br>Switzerland | 43<br>32<br>45<br>358<br>353<br>47<br>351<br>46<br>41 | AT<br>BE<br>DK<br>FI<br>IE<br>NO<br>PT<br>SE<br>CH |
| Rest of Latin America<br>Bolivia<br>Costa Rica<br>Dominican Republic<br>Ecuador<br>El Salvador<br>Guatemala<br>Haiti<br>Honduras<br>Jamaica<br>Nicaragua<br>Panama<br>Paraguay<br>Puerto Rico<br>Uruguay<br>Venezuela | 591<br>506<br>1 (809, 829, 849)<br>593<br>503<br>502<br>509<br>504<br>1 (658, 876)<br>505<br>507<br>595<br>1 (787, 939)<br>598<br>58 | BO<br>CR<br>DO<br>EC<br>SV<br>GT<br>HT<br>HN<br>JM<br>NI<br>PA<br>PY<br>PR<br>UY<br>VE |
| Rest of Middle East<br>Bahrain<br>Iraq<br>Jordan<br>Kuwait<br>Lebanon<br>Oman<br>Yemen | 973<br>964<br>962<br>965<br>961<br>968<br>967 | BH<br>IQ<br>JO<br>KW<br>LB<br>OM<br>YE |
| Other<br>All other countries | Varies by country |  |

## Volume tiers

You can unlock lower utility and authentication rates based on the number of messages you send in a month.

### Tiering accrual

- **Messages are aggregated at the business portfolio level, across all Messaging accounts owned by the portfolio** — To determine what tier rates may apply in a given month for a given market–category pair, Meta aggregates messages across all of a business portfolio’s Messaging accounts for each market-category pair (for example, Brazil–authentication, Brazil–utility, India–authentication, and so on).
- **Only messages that are charged count toward the tiers**— Thus, the following messages do not count:

  - Utility templates delivered to WhatsApp users within an open customer service window.
  - Utility templates delivered within a [free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#free-entry-point-windows).
- **Volume tiers will be determined solely by Meta** — All insights data is approximate due to small variations in data processing. Undue reliance should not be placed on insights data.

### Key dynamics

- **Tiers are market–category specific** — Volume tiers are aligned to our rate cards and differ by market (e.g., Brazil or Rest of Latin America) and category (utility, authentication).
- **Rates are tier-specific** — When a business sends enough messages at a given market–category pair to reach the next tier, they unlock the rate of the next tier, specifically for messages in that tier. This rate applies across all of their Messaging accounts.
- **Tiers reset monthly** — At the start of the next month (12am Messaging account timezone), message count resets to 0 and businesses begin to accrue messages toward that month.

### Volume tiers examples

The table below is illustrative and only highlights the dynamics of volume tiers. Please refer to our [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated/#rate-cards-and-volume-tiers) to see the rates charged.

![Table showing volume tier rate examples](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/502514970_1202956304344062_4629097874159039633_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=3IXSTGlTx7EQ7kNvwGaw6BX&_nc_oc=AdpmPjTADlA-vs4MsGiDmvKAMz9t3MVzbTSjO_DQ0RNlWM4Tq9GLsyEZ5svvlFpM9ro&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=I5vn7JCZ7mZXFaxtKm9FVg&_nc_ss=7b289&oh=00_AQSte4Ej6auyTLd0lfvgRxwtYXYU3fU5TxEs-uSkMvhxkw&oe=6B172851)

Below are several examples to highlight how the tiers work and what is charged in a given month, for a given market–category. These examples refer to the illustrative table above:

Example 1: A business that sends a total of B authentication messages in a month to India is charged:

- List rate for the first A messages.
- Tier rate 1 for messages A+1 to B.
- Total charges for that month = Rate per tier 𝗑 messages in each tier.

Example 2: A business that starts to be charged our authentication-international rates on the 15th day of the month:

- Day 1 to 14 of that month: Volume tiers apply on the authentication rate.
- Day 15 onward of that month: Volume tiers apply on the authentication-international rate, with messages continuing to accrue in that month. For example, if a business has already reached the Tier 2, the business would be charged Tier 2’s authentication-international rate:

Example 3: A business has 3 Messaging accounts sending authentication messages to India. For Messaging account A, it is still July 31 based on their timezone. For Messaging accounts B and C, it is already August 1 based on their timezone. For July, the business is already being charged Tier Rate 1.

- The business portfolio will be accruing toward tiers for both July (via Messaging account A) and August (via Messaging accounts B, C) for a period of time.
- The business can reach the next tier for July, via Messaging account A. If that happens, messages for the remainder of July for Messaging account A will be charged Tier Rate 2.

Example 4: A business has 3 Messaging accounts, integrated across 2 partners. Provider 1 sends the first B messages in a given month, and provider 2 starts sending messages as of when the business is in the 3rd tier. The business does not send enough messages that month to reach the next tier. What Meta charges each provider:

- Provider 1: List rate for A messages, then Tier Rate 1 from A+1 to B, and Tier Rate 2 for B+1 to C.
- Provider 2: Tier Rate 2 across all of their messages.

### Tiering webhooks

Starting October 1, 2025, an [account\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook with `event` set to `VOLUME_BASED_PRICING_TIER_UPDATE` will be triggered when your Messaging account reaches a new volume tier, in any market, in a given month. This complements our [pricing\_analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) endpoint, which will continue to provide intra-month tiering progress and tiering information for delivered messages.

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

Note that it’s possible for multiple [account\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhooks to be triggered that describe the same tier switch event. In these cases, use the webhook with the smaller `tier_update_time` Unix timestamp as the official webhook.

### Tiering analytics

You can get [volume tier information](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#volume-tier-information) via [template analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics).

## When messages are not charged

Meta does not charge for messages in certain cases, as outlined below.

### Non-template messages

Pricing updates for Meta Business Agent, service, and utility messages will launch on August 1, 2026 and October 1, 2026. [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages).

Non-template messages, which can only be sent within an open [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows), are not charged as of November 1, 2024. These messages have `type` set to `free_customer_service` in the `pricing` object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "service"
}
```

### Customer service windows with multiple Messaging accounts

A customer service window is tracked at the business phone number level, for each business phone number and WhatsApp user pair. It is not scoped to a Messaging account.

When several Messaging accounts send on the same business phone number, they all share the same customer service window with a given WhatsApp user:

- Any Messaging account sending on that phone number can send free non-template messages while the window is open.
- Free utility template delivery within an open window applies to any Messaging account sending on that phone number.
- Handing a conversation between partners does not open a separate window, because the window follows the phone number rather than the Messaging account.

### Utility template messages in response to users

Pricing updates for Meta Business Agent, service, and utility messages will launch on August 1, 2026 and October 1, 2026. [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages).

Utility template messages sent within an open [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) are not charged as of July 1, 2025. These messages will have `type` set to `free_customer_service` and `category` set to `utility` in the `pricing` object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks:

```
"pricing": {
  "billable": false,
  "pricing_model": "PMP",
  "type": "free_customer_service",
  "category": "utility"
}
```

#### Edge case

If you send a message to a WhatsApp user prior to July 1, 2025 (which is when Meta switched from conversation-based pricing to per-message pricing), a utility conversation is opened between you and a user that spans the switch to per-message pricing (the conversation was opened before the switch but won’t close until after the switch). In this case, utility templates sent to the user after the switch while the conversation is open will be free, but attributed to the open conversation. In status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks, these messages will have a `pricing_model` of `CBP` and the utility conversation ID will be assigned to `conversation.id`. Once the conversation closes, subsequent utility messages will use per-message pricing, which will be reflected in new webhooks.

### Free entry point windows (FEP)

If a WhatsApp user messages you via an ad that clicks to WhatsApp using a device running our Android or iOS app (our desktop and web apps are not supported):

- A [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) is opened.
- If you respond within the customer service window using any type of message, the message will be free, and a Free Entry Point (“FEP”) window will be opened, starting from the time when you responded.
- FEP windows may remain open for up to 7 days. While open, you can send any type of message to the user at no charge.

#### Free entry point windows with multiple Messaging accounts

Like customer service windows, a free entry point window is tracked for the business and WhatsApp user pair, not for an individual Messaging account.

When several Messaging accounts send on the same business phone number, they all share the same FEP window:

- Any Messaging account sending on that phone number can send free messages while the FEP window is open.
- The Messaging account that funded the Click to WhatsApp ad does not get exclusive use of the window.
- If a different Messaging account responds to the WhatsApp user than the one that funded the ad, messages are still free while the window is open.

## Other pricing topics

### Marketing - Max-price feature for Marketing Messages API for WhatsApp

Starting in 2026, businesses integrated into Marketing Messages API for WhatsApp can choose to set a [max-price](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) per marketing message delivery; when a max-price is set, Meta will charge that max-price or lower for delivery.

### Service - Pricing policy for AI Providers using the WhatsApp Business Platform

See the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers), effective February 16, 2026 and updated as of May 12, 2026. Pricing updates for service messages launching October 1, 2026 do **not** apply to AI Providers; see the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) for how Meta charges them for service messages.

### Service - Pricing policy for eligible governments and non-profits using the WhatsApp Business Platform

Starting October 1, 2026 - Service messages remain free beyond the monthly free tier only for eligible government and non-profit organizations using the WhatsApp Business Platform. This pricing policy will be in effect through December 31, 2027.

Meta continues to support governments and non-profit organizations, and this update allows Meta to enable eligible governments and non-profits to maintain an always-on presence on WhatsApp, to respond to and engage with WhatsApp users. Eligible cohorts include:

- Government departments and agencies; inter-governmental organizations
- Community non-profit organizations, including those in public health, crisis response, disaster relief and non-partisan civic engagement

For organizations Meta has already identified as eligible, this policy will apply as of 12am by WhatsApp Business account timezone on October 1, 2026. In parallel, Meta is investing to build programmatic ways for Solution Providers and/or these organizations to a/ understand if they are eligible and b/ request a review of their eligibility to Meta. Meta will provide an update once these are available.

### WhatsApp Business Calling API pricing

The WhatsApp Business Calling API has different pricing. See our [Calling API pricing document](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) to learn more.

### Conversation-based pricing

[Conversation-based pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing) is deprecated. It was replaced with per-message pricing on July 1, 2025.

## Analytics

Use the [pricing\_analytics field](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) to get per-message pricing breakdowns and tiering information for delivered messages.

## Webhooks

Billable messages have `type` set to `regular` in the `pricing` object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks:

```
"pricing": {
  "billable": true,
  "pricing_model": "PMP",
  "type": "regular",
  "category": "<PRICING_CATEGORY>"
}
```

The `<PRICING_CATEGORY>` tells you what rate was applied (for example, `marketing`). See the status messages webhook reference for a list of possible values.

Note that currently, tiering information is not included in any webhooks. Use the [pricing\_analytics field](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics) to get tiering information for delivered messages.

## Billing

Billing and billing-related actions are handled through the Meta Business Suite. See [About Billing For Your WhatsApp Business Account⁠](https://www.facebook.com/business/help/2225184664363779) for more information.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *