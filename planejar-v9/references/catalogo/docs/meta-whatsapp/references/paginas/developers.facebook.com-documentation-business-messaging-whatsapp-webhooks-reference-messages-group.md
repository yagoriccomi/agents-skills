<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/group -->
WhatsApp Business Platform

Was this helpful?

# Group messages webhook reference

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/group.md)

This reference describes trigger events and payload contents for the Messaging account **messages** webhook for messages that are sent to a group, or received from a group.

## Triggers

- A WhatsApp user or a business sends a message to a group.
- A WhatsApp user or a business receives a message within a group.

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
                "group_id": "<GROUP_ID>",\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "timestamp": "<WEBHOOK_TRIGGER_TIMESTAMP>",\
                "text": {\
                  "body": "<MESSAGE_TEXT_BODY>"\
                },\
                "type": "<MESSAGE_TYPE>"\
              }\
            ],\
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
| `<GROUP_ID>`<br>_String_ | The string identifier of a group made using the Groups API.<br>This field appears when a WhatsApp user or business sends, receives, or reads a message in a group.<br>[Learn more about the Groups API](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups) | `"Y2FwaV9ncm91cDoxNzA1NTU1MDEzOToxMjAzNjM0MDQ2OTQyMzM4MjAZD"` |
| `<IDENTITY_KEY_HASH>`<br>_String_ | Identity key hash. Only included if you have enabled the [identity change check](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) feature. | `DF2lS5v2W6x=` |
| `<MESSAGE_TEXT_BODY>`<br>_String_ | Text body of the message. | `What do you all think about this?` |
| `<MESSAGE_TYPE>`<br>_String_ | The type of message being sent. Will change depending on the message sent to the group.<br>Currently, the Groups API supports:<br>- Text<br>- Media<br>- Text-based templates<br>- Media-based templates | `text` |
| `<PARENT_BSUID>`<br>_String_ | WhatsApp user’s [parent business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if your business portfolio is enrolled in parent BSUIDs. | `US.ENT.11815799212886844830` |
| `<USERNAME>`<br>_String_ | WhatsApp user’s [username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#user-usernames). Only included if the user has adopted a username. | `realsheenanelson` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |
| `<WHATSAPP_MESSAGE_ID>`<br>_String_ | WhatsApp message ID. | `wamid.HBgLMTY1MDM4Nzk0MzkVAgASGBQzQUFERjg0NDEzNDdFODU3MUMxMAA=` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_String_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | WhatsApp user phone number. This is the same value returned by the API as the `input` value when sending a message to a WhatsApp user. Note that a WhatsApp user’s phone number and ID may not always match. Omitted if the user has adopted a username and their phone number is unavailable. See [Phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#phone-numbers). | `+16505551234` |
| `<WHATSAPP_USER_PROFILE_NAME>`<br>_String_ | WhatsApp user’s name as it appears in their profile in the WhatsApp client. | `Sheena Nelson` |
| `<WHATSAPP_USER_ID>`<br>_String_ | WhatsApp user ID. Note that a WhatsApp user’s ID and phone number may not always match. Omitted if the user has adopted a username and their phone number is unavailable. See [Phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#phone-numbers). | `16505551234` |

## Example

The following example shows a group messages webhook payload.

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
                  "name": "Tiago Mingo"\
                },\
                "wa_id": "16505551234",\
                "user_id": "US.13491208655302741918"\
              }\
            ],\
            "messages": [\
              {\
                "from": "16505551234",\
                "from_user_id": "US.13491208655302741918",\
                "group_id": "HBgLMTY1MDM4Nzk0MzkVAgASGBQzQTRBNjU5OUFFRTAzODEwMTQ0RgA",\
                "id": "wamid.HASDI128HJOPUERIH82ahdasd09ASDHi5>",\
                "timestamp": "1744344496",\
                "text": {\
                  "body": "What does everyone think about this?"\
                },\
                "type": "text"\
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