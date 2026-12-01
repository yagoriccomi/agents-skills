<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status -->
WhatsApp Business Platform

Was this helpful?

# Status messages webhook reference

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status.md)

This reference describes trigger events and payload contents for Messaging account status **messages** webhook.

## Triggers

- Your message is sent to a WhatsApp user.
- Your message is delivered to a WhatsApp user’s device.
- Your message is displayed (that is, “read”) in the WhatsApp client on a WhatsApp user’s device.
- Your message is unable to be sent to a WhatsApp user.
- Your message is unable to be delivered to a WhatsApp user’s device.
- Your message is sent to a WhatsApp user in a group chat.
- Your voice message is played by the WhatsApp user’s device.

The triggers above also apply to a WhatsApp user who is part of a group chat.

A status is considered read only if it has been delivered. In some cases, like when a user receives a message while in the chat screen, the message is both delivered and read at the same time. In these cases, the “delivered” webhook is not sent because it’s implied that the message was delivered since it was read. This behavior is due to internal optimization.

## Syntax

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_DISPLAY_PHONE_NUMBER>",\
              "phone_number_id": "<BUSINESS_PHONE_NUMBER_ID>"\
            },\
\
            <!-- omitted with failed status, and with sent status of group messages -->\
            "contacts": [\
              {\
                "profile": {\
                  "name": "<WHATSAPP_USER_PROFILE_NAME>",\
                  "username": "<USERNAME>" <!-- only included with delivered or read status, if user has adopted a username -->\
                },\
                "wa_id": "<USER_PHONE_NUMBER>", <!-- omitted if message sent to BSUID and user's phone number is unavailable -->\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>" <!-- only included if parent BSUIDs enabled -->\
              }\
            ],\
\
            "statuses": [\
              {\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "status": "<STATUS>",\
                "timestamp": "<WEBHOOK_TRIGGER_TIMESTAMP>",\
                "recipient_id": "<USER_PHONE_NUMBER_OR_GROUP_ID>", <!-- omitted if message sent to BSUID and user's phone number is unavailable -->\
                "recipient_user_id": "<BSUID>", <!-- omitted with failed status if message sent to phone number -->\
                "recipient_parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
\
                "recipient_type": "group", <!-- Only included if message sent to a group -->\
                "recipient_participant_id": "<GROUP_PARTICIPANT_USER_PHONE_NUMBER>", <!-- Only included if message sent to a group -->\
                "recipient_identity_key_hash": "<IDENTITY_KEY_HASH>", <!-- Only included if identity change check enabled -->\
                "biz_opaque_callback_data": "<BUSINESS_OPAQUE_DATA>", <!-- Only included if message sent with biz_opaque_callback_data -->\
\
                <!-- (1) Only included with sent status, and one of either delivered or read status\
                     (2) Omitted entirely for v24.0+ unless webhook is for a free entry point conversation -->\
                "conversation": {\
                  "id": "<CONVERSATION_ID>",\
                  "expiration_timestamp": "<CONVERSATION_EXPIRATION_TIMESTAMP>",\
                  "origin": {\
                    "type": "<CONVERSATION_CATEGORY>"\
                  }\
                },\
\
                <!-- only included with sent status, and one of either delivered or read status -->\
                "pricing": {\
                  "billable": <IS_BILLABLE?>,\
                  "pricing_model": "<PRICING_MODEL>",\
                  "type": "<PRICING_TYPE>",\
                  "category": "<PRICING_CATEGORY>",\
                  "subtype": "<PRICING_SUBTYPE>" <!-- Only included for service messages that are free because the organization is eligible for the pricing policy for eligible governments and non-profits -->\
                },\
\
                <!-- only included if failure to send or deliver message -->\
                "errors": [\
                  {\
                    "code": <ERROR_CODE>,\
                    "title": "<ERROR_TITLE>",\
                    "message": "<ERROR_MESSAGE>",\
                    "error_data": {\
                      "details": "<ERROR_DETAILS>"\
                    },\
                    "href": "<ERROR_CODES_URL>"\
                  }\
                ]\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

Use `user_id` and `recipient_user_id` to identify the WhatsApp user. If you sent the message to the user’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) (BSUID) and their phone number is unavailable, `wa_id` and `recipient_id` are omitted.

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BSUID>`<br>_String_ | WhatsApp user’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) (BSUID), whether you sent the message to their phone number or their BSUID.<br>For failed status webhooks, `recipient_user_id` is omitted if the message was sent to the user’s phone number. | `US.13491208655302741918` |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<BUSINESS_OPAQUE_DATA>`<br>_String_ | String assigned by the business to the `biz_opaque_callback_data` property in the send message request.<br>Only included if the business set a `biz_opaque_callback_data` value when [sending](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#messages) the message. | `1744434060` |
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | Business phone number ID. | `106540352242922` |
| `<CONVERSATION_CATEGORY>`<br>_String_ | [Conversation category](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#conversation-categories). Values can be:<br>`authentication` — Indicates an authentication conversation.<br>`authentication_international` — Indicates an [authentication-international](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) conversation.<br>`marketing` — Indicates a marketing conversation.<br>`marketing_lite` — Indicates a [Marketing Messages API for WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) conversation.<br>`referral_conversion` — Indicates a free entry point conversation.<br>`service` — Indicates a service conversation.<br>`utility` — Indicates a utility conversation. | `service` |
| `<CONVERSATION_EXPIRATION_TIMESTAMP>`<br>_String_ | Unix timestamp indicating when the conversation will expire.<br>The expiration\_timestamp property is only included for `sent` status. | `1744434060` |
| `<CONVERSATION_ID>`<br>_String_ | Version 24.0 and higher:<br>The `conversation` object will be omitted entirely, unless the webhook is for a message sent within an open free entry point window, in which case the value will be unique per window.<br>Version 23.0 and lower:<br>Value will now be set to a unique ID per-message, unless the webhook is for a message sent with an open free entry point window, in which case the value will be unique per window. | `8f842dbba350821654c9dfed31f5635c` |
| `<ERROR_CODE>`<br>_Integer_ | [Error code](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes). | `131050` |
| `<ERROR_CODES_URL>`<br>_String_ | Link to [error code documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes). | `/docs/whatsapp/cloud-api/support/error-codes/` |
| `<ERROR_DETAILS>`<br>_String_ | [Error code](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) details. | `In order to maintain a healthy ecosystem engagement, the message failed to be delivered.` |
| `<ERROR_MESSAGE>`<br>_String_ | [Error code](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) message. This value is the same as the `title` property value. | `This message was not delivered to maintain healthy ecosystem engagement.` |
| `<ERROR_TITLE>`<br>_String_ | [Error code](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) title. This value is the same as the `message` property value. | `This message was not delivered to maintain healthy ecosystem engagement.` |
| `<GROUP_PARTICIPANT_USER_PHONE_NUMBER>`<br>_String_ | WhatsApp user phone number. Property only included if message was sent to a [group](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups). | `16505551234` |
| `<IDENTITY_KEY_HASH>`<br>_String_ | Identity key hash. Only included if you have enabled the [identity change check](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) feature. | `DF2lS5v2W6x=` |
| `<IS_BILLABLE?>`<br>_Boolean_ | Indicates if the message is billable (`true`) or not (`false`).<br>The `billable` property will be deprecated in a future versioned release. Use `pricing.type` and `pricing.category` together to determine whether a message is billable and, if so, its billing rate. | `true` |
| `<PARENT_BSUID>`<br>_String_ | WhatsApp user’s [parent business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if your business portfolio is enrolled in parent BSUIDs. | `US.ENT.11815799212886844830` |
| `<PRICING_CATEGORY>`<br>_String_ | Pricing category ( [rate](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates)) applied if billable. Values can be:<br>`authentication` — Indicates authentication rate applied.<br>`authentication-international` — Indicates authentication-international rate applied.<br>`group_marketing` — Indicates a group marketing template message.<br>`group_service` — Indicates a group non-template message.<br>`group_utility` — Indicates a group utility template message.<br>`marketing` — Indicates marketing rate applied.<br>`marketing_lite` — Indicates a [Marketing Messages API for WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) pricing applied.<br>`referral_conversion` — Indicates a [free entry point conversation](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-conversations).<br>`service` – Indicates service rate applied.<br>`utility` — Indicates utility rate applied. | `service` |
| `<PRICING_MODEL>`<br>_String_ | Pricing model. Values can be:<br>`CBP` — Indicates conversation-based pricing applies. Will only be set to this value if the webhook was sent before July 1, 2025.<br>`PMP` — Indicates [per-message pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) applies. | `PMP` |
| `<PRICING_SUBTYPE>`<br>_String_ | Pricing subtype. Only included for service messages that are free because the organization is eligible for the [pricing policy for eligible governments and non-profits](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#service-pricing-policy-for-eligible-governments-and-non-profits). Values can be:<br>`paid_exempt` — Indicates the service message is free because the organization is eligible for this policy. | `paid_exempt` |
| `<PRICING_TYPE>`<br>_String_ | Pricing type.<br>`regular` — Indicates the message is billable. As of October 1, 2026, this includes 1:1 utility messages sent within an open customer service window, group utility messages sent within an open group customer service window, and 1:1 and group service messages delivered after the business phone number’s free tier has been used.<br>`free_customer_service` — Through September 30, 2026, indicates a utility template message or non-template message sent within a customer service window. As of October 1, 2026, indicates a 1:1 service delivery within the business phone number’s free tier.<br>`free_entry_point` — Indicates the message is free because it was sent within an open free entry point window.<br>`free_group_customer_service` — Through September 30, 2026, indicates a group utility or non-template message delivered within an open group customer service window. As of October 1, 2026, indicates a group service delivery within the business phone number’s free tier. | `regular` |
| `<STATUS>`<br>_String_ | Message status. Values can be:<br>`delivered` — Indicates message was successfully delivered to the WhatsApp user’s device.<br>- WhatsApp UI equivalent: Two checkmarks.<br>`failed` — Indicates failure to send or deliver the message to the WhatsApp user’s device.<br>- WhatsApp UI equivalent: Red error triangle.<br>`played` — Indicates the first time a voice message is played by the WhatsApp user’s device.<br>- WhatsApp UI equivalent: Blue microphone.<br>`read` — Indicates the message was displayed in an open chat thread in the WhatsApp user’s device.<br>- WhatsApp UI equivalent: Two blue checkmarks.<br>`sent` — Indicates the message was successfully sent from our servers.<br>- WhatsApp UI equivalent: One checkmark. | `read` |
| `<USERNAME>`<br>_String_ | WhatsApp user’s [username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#user-usernames). Only included in `delivered` and `read` statuses, if the user has adopted a username. | `pablomorales` |
| `<USER_PHONE_NUMBER_OR_GROUP_ID>`<br>_String_ | WhatsApp user phone number or group ID.<br>Value set to the WhatsApp user’s phone number if the message was sent to their phone number, or set to a [group ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups) if sent to a group ID. If sent to a group ID, the WhatsApp user’s phone number is instead assigned to the `recipient_participant_id` property.<br>Omitted if the message was sent to the user’s BSUID and their phone number is unavailable. Use `recipient_user_id` instead. | `16505551234` |
| `<USER_PHONE_NUMBER>`<br>_String_ | WhatsApp user’s phone number. Omitted if the message was sent to the user’s BSUID and their phone number is unavailable. | `16505551234` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_String_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |
| `<WHATSAPP_MESSAGE_ID>`<br>_String_ | WhatsApp message ID. | `wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=` |
| `<WHATSAPP_USER_PROFILE_NAME>`<br>_String_ | WhatsApp user’s name as it appears in their profile in the WhatsApp client. | `Sheena Nelson` |

## Examples

This example webhook describes a marketing message that has been successfully sent from our servers.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "contacts": [\
              {\
                "profile": {\
                  "name": "Pablo M."\
                },\
                "wa_id": "16505551234",\
                "user_id": "US.13491208655302741918"\
              }\
            ],\
            "statuses": [\
              {\
                "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=",\
                "status": "sent",\
                "timestamp": "1750030073",\
                "recipient_id": "16505551234",\
                "recipient_user_id": "US.13491208655302741918",\
                "conversation": {\
                  "id": "72b14d6bd5407799e66f64d1b338e567",\
                  "expiration_timestamp": "1750116480",\
                  "origin": {\
                    "type": "marketing"\
                  }\
                },\
                "pricing": {\
                  "billable": true,\
                  "pricing_model": "PMP",\
                  "type": "regular",\
                  "category": "marketing"\
                }\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

This example webhook describes a message that was sent to a WhatsApp user’s BSUID and delivered. The user has adopted a username and their phone number is unavailable, so `wa_id` and `recipient_id` are omitted.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "contacts": [\
              {\
                "profile": {\
                  "name": "Pablo M.",\
                  "username": "pablomorales"\
                },\
                "user_id": "US.13491208655302741918"\
              }\
            ],\
            "statuses": [\
              {\
                "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=",\
                "status": "delivered",\
                "timestamp": "1750030073",\
                "recipient_user_id": "US.13491208655302741918"\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

This example v24.0 webhook describes a marketing message that has been successfully sent from our servers (that is, “sent”). Notice that in this case, the `conversation` object is omitted because it’s a v24.0 webhook, and the `pricing` object is omitted because it happened to be displayed in an associated delivered status messages webhook (the object can only appear in one or the other).

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "statuses": [\
              {\
                "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=",\
                "status": "sent",\
                "timestamp": "1750030073",\
                "recipient_id": "16505551234"\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

This example describes a message that failed to be sent.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "statuses": [\
              {\
                "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBI0QUQ2MjA4NEYyRkExNjMyREUA",\
                "status": "failed",\
                "timestamp": "1751142888",\
                "recipient_id": "16505551234",\
                "errors": [\
                  {\
                    "code": 131049,\
                    "title": "This message was not delivered to maintain healthy ecosystem engagement.",\
                    "message": "This message was not delivered to maintain healthy ecosystem engagement.",\
                    "error_data": {\
                      "details": "In order to maintain a healthy ecosystem engagement, the message failed to be delivered."\
                    },\
                    "href": "/documentation/business-messaging/whatsapp/support/error-codes"\
                  }\
                ]\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *