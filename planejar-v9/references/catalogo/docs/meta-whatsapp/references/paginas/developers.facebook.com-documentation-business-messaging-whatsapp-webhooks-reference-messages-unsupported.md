<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported -->
WhatsApp Business Platform

Was this helpful?

# Unsupported messages webhook reference

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported.md)

This reference describes trigger events and payload contents for the Messaging account **messages** webhook for unsupported messages.

## Triggers

- A WhatsApp user sends a message type not supported by Cloud API.
- You use the API to send a message to a number already in use with the API. When the number is already in use, Cloud API sends the webhook to the owner of the recipient number.
- A WhatsApp user messages a business [onboarded with a WhatsApp Business app phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) for the first time. This is especially common when users tap one of the business’s [ads that click to WhatsApp⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fcreate-ads-that-click-to-whatsapp&h=AUDn-lVXNB-ciWIjmAl-w5XK6ioU9vp5k9fhu0wCMyTCmkeX2EiwTMxCN-a9wd-iIhMjpmj07HpItrB7G7e3l5tP0HfA67t_PL-Q-VnImKX35jJVj7mgljFGID6tc7N9a_ya2hQ1mfbKNQ) and immediately send a message.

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
            "contacts": [\
              {\
                "profile": {\
                  "name": "<WHATSAPP_USER_PROFILE_NAME>",\
                  "username": "<USERNAME>" <!-- only included if user has adopted a username -->\
                },\
                "wa_id": "<WHATSAPP_USER_ID>", <!-- omitted if user's phone number is unavailable -->\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
                "identity_key_hash": "<IDENTITY_KEY_HASH>" <!-- only included if identity change check enabled -->\
              }\
            ],\
            "messages": [\
              {\
                "from": "<WHATSAPP_USER_PHONE_NUMBER>", <!-- omitted if user's phone number is unavailable -->\
                "from_user_id": "<BSUID>",\
                "from_parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "timestamp": "<WEBHOOK_TRIGGER_TIMESTAMP>",\
                "errors": [\
                  {\
                    "code": <ERROR_CODE>,\
                    "title": "<ERROR_TITLE>",\
                    "message": "<ERROR_MESSAGE>",\
                    "error_data": {\
                      "details": "<ERROR_DETAILS>"\
                    }\
                  }\
                ],\
                "type": "unsupported",\
                "unsupported": {\
                  "type": "<UNSUPPORTED_TYPE>"\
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

Use `user_id` and `from_user_id` to identify the WhatsApp user. `wa_id` and `from` are omitted when the user has adopted a username and their phone number is unavailable, so an integration that relies only on the phone number will not be able to process those messages. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids).

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<BSUID>`<br>_String_ | WhatsApp user’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) (BSUID). Included whether or not the user has adopted a username. Use it to identify the user and to send messages to them when their phone number is unavailable. | `US.13491208655302741918` |
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | Business phone number ID. | `106540352242922` |
| `<IDENTITY_KEY_HASH>`<br>_String_ | Identity key hash. Only included if you have enabled the [identity change check](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) feature. | `DF2lS5v2W6x=` |
| `<ERROR_CODE>` | The error code. Possible values:<br>- `131051` — Cloud API does not support the message type.<br>- `131060` — The message is currently unavailable. This typically occurs when a WhatsApp user messages a business [onboarded with a WhatsApp Business app phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users), for the first time. | `131051` |
| `<ERROR_DETAILS>` | A human-readable description of the error. | `Message type is currently not supported.` |
| `<ERROR_MESSAGE>` | A human-readable error message. Same as `ERROR_TITLE`. | `Message type unknown` |
| `<ERROR_TITLE>` | A human-readable error title. Possible values:<br>- `Message type unknown` — Corresponds to error code `131051`.<br>- `This message is currently unavailable.` — Corresponds to error code `131060`. | `Message type unknown` |
| `<UNSUPPORTED_TYPE>` | Contains the type of message that is unsupported.<br>Values can be:<br>- `button`<br>- `edit`<br>- `errors`<br>- `gif`<br>- `group_invite`<br>- `hsm`<br>- `image`<br>- `interactive`<br>- `keep_in_chat`<br>- `link_preview`<br>- `list`<br>- `location`<br>- `media_placeholder`<br>- `order`<br>- `pin`<br>- `poll_creation`<br>- `poll_update`<br>- `product`<br>- `reaction` | `poll_update` |
| `<PARENT_BSUID>`<br>_String_ | WhatsApp user’s [parent business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if your business portfolio is enrolled in parent BSUIDs. | `US.ENT.11815799212886844830` |
| `<USERNAME>`<br>_String_ | WhatsApp user’s [username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#user-usernames). Only included if the user has adopted a username. | `realsheenanelson` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_String_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |
| `<WHATSAPP_MESSAGE_ID>`<br>_String_ | WhatsApp message ID. | `wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=` |
| `<WHATSAPP_USER_ID>`<br>_String_ | WhatsApp user ID. Note that a WhatsApp user’s ID and phone number may not always match. Omitted if the user has adopted a username and their phone number is unavailable. See [Phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#phone-numbers). | `16505551234` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | WhatsApp user phone number. This is the same value returned by the API as the `input` value when sending a message to a WhatsApp user. Note that a WhatsApp user’s phone number and ID may not always match. Omitted if the user has adopted a username and their phone number is unavailable. See [Phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#phone-numbers). | `+16505551234` |
| `<WHATSAPP_USER_PROFILE_NAME>`<br>_String_ | WhatsApp user’s name as it appears in their profile in the WhatsApp client. | `Sheena Nelson` |

## Example

The following example shows a webhook triggered by a WhatsApp user sending an unsupported message type (error code `131051`). For unavailable messages (error code `131060`), the payload structure is the same but the `errors` object values differ — see the [`ERROR_CODE`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported/#parameters) parameter for details.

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
                  "name": "Sheena Nelson"\
                },\
                "wa_id": "16505551234",\
                "user_id": "US.13491208655302741918"\
              }\
            ],\
            "messages": [\
              {\
                "from": "16505551234",\
                "from_user_id": "US.13491208655302741918",\
                "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=",\
                "timestamp": "1750090702",\
                "errors": [\
                  {\
                    "code": 131051,\
                    "title": "Message type unknown",\
                    "message": "Message type unknown",\
                    "error_data": {\
                      "details": "Message type is currently not supported."\
                    }\
                  }\
                ],\
                "type": "unsupported",\
                "unsupported": {\
                  "type": "edit"\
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

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *