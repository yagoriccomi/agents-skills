<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/smb_app_state_sync -->
WhatsApp Business Platform

Was this helpful?

# smb\_app\_state\_sync webhook reference

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/smb_app_state_sync.md)

This reference describes trigger events and payload contents for the Messaging account **smb\_app\_state\_sync** webhook.

The **smb\_app\_state\_sync** webhook is used for synchronizing contacts of [WhatsApp Business app users who have been onboarded](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) via a solution provider.

## Triggers

- A partner [synchronizes the WhatsApp Business app contacts](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#step-1--initiate-contacts-synchronization) of a business customer with a WhatsApp Business app phone number who the provider has [onboarded](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).
- A business customer with a WhatsApp Business app phone number who has been [onboarded](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) by a partner adds a contact to their WhatsApp Business app [contacts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F1270784217226727%2F&h=AUC0QhIzLH2tuEPPdIDFjiuV6MJDunRlNKpiN443mLzo84n2fQA4PxCZkUdJrILwj0VlvkGI8K0RVF25GL139rKYc5rBc4RU0ogM5uJUa7t3oC62vGE6yxXUu8Ew3jeKoSkPXzbJHEshLQ).
- A business customer with a WhatsApp Business app phone number who has been [onboarded](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) by a partner removes a contact from their WhatsApp Business app [contacts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F1270784217226727%2F&h=AUC0QhIzLH2tuEPPdIDFjiuV6MJDunRlNKpiN443mLzo84n2fQA4PxCZkUdJrILwj0VlvkGI8K0RVF25GL139rKYc5rBc4RU0ogM5uJUa7t3oC62vGE6yxXUu8Ew3jeKoSkPXzbJHEshLQ).
- A business customer with a WhatsApp Business app phone number who has been [onboarded](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) by a partner edits a contact in their WhatsApp Business app [contacts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F1270784217226727%2F&h=AUC0QhIzLH2tuEPPdIDFjiuV6MJDunRlNKpiN443mLzo84n2fQA4PxCZkUdJrILwj0VlvkGI8K0RVF25GL139rKYc5rBc4RU0ogM5uJUa7t3oC62vGE6yxXUu8Ew3jeKoSkPXzbJHEshLQ).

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
            "state_sync": [\
              {\
                "type": "contact",\
                "contact": {\
                  "full_name": "<CONTACT_FULL_NAME>",\
                  "first_name": "<CONTACT_FIRST_NAME>",\
                  "phone_number": "<CONTACT_PHONE_NUMBER>", <!-- omitted if user's phone number is unavailable -->\
                  "user_id": "<BSUID>",\
                  "parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
                  "username": "<USERNAME>" <!-- only included if user has adopted a username -->\
                },\
                "action": "<ACTION>",\
                "metadata": {\
                  "timestamp": "<WEBHOOK_TRIGGER_TIMESTAMP>"\
                }\
              },\
              <!-- Additional contacts would follow, if any -->\
            ]\
          },\
          "field": "smb_app_state_sync"\
        }\
      ]\
    }\
  ]
}
```

Use `user_id` to identify the contact. `phone_number` is omitted if, at the time of the sync, the user has adopted a username and their phone number is unavailable. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids).

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACTION>`<br>_String_ | Indicates if the business customer added, edited, or deleted a contact from their WhatsApp Business app phone address book.<br>Values can be:<br>`add` — Indicates the WhatsApp Business app user added or edited a contact.<br>`remove` — Indicates the WhatsApp Business app user removed a contact. | `add` |
| `<BSUID>`<br>_String_ | The contact’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) (BSUID). | `US.13491208655302741918` |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | Business phone number ID. | `106540352242922` |
| `<CONTACT_FIRST_NAME>`<br>_String_ | The contact’s first name, as it appears in the business customer’s WhatsApp Business app phone address book.<br>Not included when the business customer removes a contact from their WhatsApp Business app phone address book. | `Pablo` |
| `<CONTACT_FULL_NAME>`<br>_String_ | The contact’s full name, as it appears in the business customer’s WhatsApp Business app phone address book.<br>Not included when the business customer removes a contact from their WhatsApp Business app phone address book. | `Pablo Morales` |
| `<CONTACT_PHONE_NUMBER>` _String_ | The contact’s WhatsApp phone number. Omitted if the user has adopted a username and their phone number is unavailable. | `16505551234` |
| `<PARENT_BSUID>`<br>_String_ | The contact’s [parent business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if your business portfolio is enrolled in parent BSUIDs. | `US.ENT.11815799212886844830` |
| `<USERNAME>`<br>_String_ | The contact’s [username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#user-usernames). Only included if the user has adopted a username. | `realsheenanelson` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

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
            "state_sync": [\
              {\
                "type": "contact",\
                "contact": {\
                  "full_name": "Pablo Morales",\
                  "first_name": "Pablo",\
                  "phone_number": "16505551234",\
                  "user_id": "US.13491208655302741918"\
                },\
                "action": "add",\
                "metadata": {\
                  "timestamp": "1739321024"\
                }\
              }\
            ]\
          },\
          "field": "smb_app_state_sync"\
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