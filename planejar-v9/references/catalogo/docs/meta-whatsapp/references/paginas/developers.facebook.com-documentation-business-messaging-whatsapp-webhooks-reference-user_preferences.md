<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences -->
WhatsApp Business Platform

Was this helpful?

# user\_preferences webhook reference

Updated: Aug 13, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences.md)

This reference describes trigger events and payload contents for the Messaging account **user\_preferences** webhook.

The **user\_preferences** webhook notifies you of changes to a WhatsApp user’s [marketing message preferences](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates#user-preferences-for-marketing-messages).

## Triggers

- A WhatsApp user stops marketing messages.
- A WhatsApp user resumes marketing messages.

> **Note:** This webhook triggers only when a user stops or resumes marketing messages. It does not trigger when a user indicates **Interested** or **Not interested** feedback through the **Offers and announcements** setting.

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
                  "name": "<WHATSAPP_USER_NAME>"\
                },\
                "wa_id": "<WHATSAPP_USER_ID>",\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>"\
              }\
            ],\
            "user_preferences": [\
              {\
                "wa_id": "<WHATSAPP_USER_ID>",\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>",\
                "detail": "<PREFERENCE_DESCRIPTION>",\
                "category": "marketing_messages",\
                "value": "<PREFERENCE>",\
                "timestamp": <WEBHOOK_SENT_TIMESTAMP>\
              }\
            ]\
          },\
          "field": "user_preferences"\
        }\
      ]\
    }\
  ]
}
```

`wa_id` is omitted if the user has enabled the username feature and their phone number cannot be shared with you. `user_id` is omitted if business-scoped user IDs are not enabled for your business. `parent_user_id` is omitted unless you have enabled [parent BSUIDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids).

> **Note:**`parent_user_id` is included for identification only. It is not used to apply user preferences, and a preference is never applied at the parent BSUID level.

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BSUID>`<br>_String_ | The user’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids). Omitted if business-scoped user IDs are not enabled for your business. | `US.13491208655302741918` |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | Business phone number ID. | `106540352242922` |
| `<PARENT_BSUID>`<br>_String_ | The user’s [parent business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Omitted unless you have enabled parent business-scoped user IDs. | `US.ENT.506847293015824` |
| `<PREFERENCE>`<br>_String_ | [Marketing message preference](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates#user-preferences-for-marketing-messages).<br>Values can be:<br>`stop` — Indicates the WhatsApp user has opted to stop receiving marketing messages from you.<br>`resume` — Indicates the WhatsApp user has opted to resume receiving marketing messages from you. | `stop` |
| `<PREFERENCE_DESCRIPTION>`<br>_String_ | Description of [marketing message preference](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates#user-preferences-for-marketing-messages).<br>Values can be:<br>- `User requested to stop marketing messages`<br>- `User requested to resume marketing messages` | `User requested to stop marketing messages` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |
| `<WHATSAPP_USER_ID>`<br>_String_ | WhatsApp user ID. Note that a WhatsApp user’s ID and phone number may not always match. Omitted if the user has adopted a username and their phone number is unavailable. See [Phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#phone-numbers). | `16505551234` |
| `<WHATSAPP_USER_PROFILE_NAME>`<br>_String_ | WhatsApp user’s name as it appears in their profile in the WhatsApp client. | `Sheena Nelson` |

## Example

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
                "wa_id": "16505551234",\
                "user_id": "US.13491208655302741918",\
                "parent_user_id": "US.ENT.506847293015824"\
              }\
            ],\
            "user_preferences": [\
              {\
                "wa_id": "16505551234",\
                "user_id": "US.13491208655302741918",\
                "parent_user_id": "US.ENT.506847293015824",\
                "detail": "User requested to resume marketing messages",\
                "category": "marketing_messages",\
                "value": "resume",\
                "timestamp": 1731705721\
              }\
            ]\
          },\
          "field": "user_preferences"\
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