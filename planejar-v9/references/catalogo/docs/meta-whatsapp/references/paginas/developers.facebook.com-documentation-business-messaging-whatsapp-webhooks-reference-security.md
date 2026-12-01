<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/security -->
WhatsApp Business Platform

Was this helpful?

# Security webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/security.md)

This reference describes trigger events and payload contents for the Messaging account **security** webhook.

The **security** webhook notifies you of changes to a business phone number’s security settings.

## Triggers

- A Meta Business Suite user clicks the **Turn off two-step verification** button in [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/).
- A Meta Business Suite user completes the instructions in the **WhatsApp Two-Step Verification Reset** email to turn off two-step verification.
- A Meta Business Suite user changes or enables the business phone number PIN using [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/).

## Syntax

```
{
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "changes": [\
        {\
          "value": {\
            "display_phone_number": "<BUSINESS_DISPLAY_PHONE_NUMBER>",\
            "event": "<EVENT>",\
            "requester": "<META_BUSINESS_SUITE_USER_ID>"\
          },\
          "field": "security"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<EVENT>`<br>String | The security event that triggered the webhook.<br>Values can be:<br>`PIN_CHANGED` — indicates that a Meta Business Suite user changed or enabled the business phone number’s PIN using [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/).<br>`PIN_RESET_REQUEST` — indicates that a Meta Business Suite user clicked the Turn off two-step verification button in [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/).<br>`PIN_REQUEST_SUCCESS` — indicates that a Meta Business Suite user completed the instructions in the WhatsApp Two-Step Verification Reset email to turn off two-step verification. | `PIN_RESET_REQUEST` |
| `<META_BUSINESS_SUITE_USER_ID>`<br>String | The Meta Business Suite user ID of the user who requested to turn off two-step verification using [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/).<br>This parameter is only included for PIN reset requests. | `61555822107539` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Example

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1748811473,\
      "changes": [\
        {\
          "value": {\
            "display_phone_number": "15550783881",\
            "event": "PIN_RESET_REQUEST",\
            "requester": "61555822107539"\
          },\
          "field": "security"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *