<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_quality_update -->
WhatsApp Business Platform

Was this helpful?

# phone\_number\_quality\_update webhook reference

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_quality_update.md)

This reference describes trigger events and payload contents for the Messaging account **phone\_number\_quality\_update** webhook.

The **phone\_number\_quality\_update** webhook notifies you of changes to a business phone number’s [throughput level](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput).

## Triggers

- A business phone number’s throughput level changes.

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
              "old_limit": "<OLD_LIMIT>", <!-- only included for messaging limit changes -->\
              "current_limit": "<CURRENT_LIMIT>",\
              "max_daily_conversations_per_business": "<MAX_DAILY_MESSAGES_LIMIT>"\
            },\
            "field": "phone_number_quality_update"\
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
| `<CURRENT_LIMIT>`<br>_String_ | **This field will be removed in February, 2026. Use `max_daily_conversations_per_business` instead.**<br>Indicates current [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) or [throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) level.<br>Values can be:<br>`TIER_50` — Indicates a messaging limit of 50.<br>`TIER_250` — Indicates a messaging limit of 250.<br>`TIER_2K` — Indicates a messaging limit of 2,000.<br>`TIER_10K` — Indicates a messaging limit of 10,000.<br>`TIER_100K` — Indicates a messaging limit of 100,000.<br>`TIER_NOT_SET` — Indicates the business phone number has not been used to send a message yet.<br>`TIER_UNLIMITED` — Indicates the business phone number has higher throughput. | `TIER_UNLIMITED` |
| `<EVENT>`<br>_String_ | [Messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) change or [throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) change event.<br>Values can be:<br>`ONBOARDING` — Indicates the business phone number is still being registered.<br>`THROUGHPUT_UPGRADE` — Indicates the business phone number’s throughput level has increased to higher throughput. | `THROUGHPUT_UPGRADE` |
| `<MAX_DAILY_MESSAGES_LIMIT>`<br>_String_ | Indicates a change to the owning business portfolio’s [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) or [throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) change.<br>Values can be:<br>`TIER_50` — Indicates a messaging limit of 50.<br>`TIER_250` — Indicates a messaging limit of 250.<br>`TIER_2K` — Indicates a messaging limit of 2,000.<br>`TIER_10K` — Indicates a messaging limit of 10,000.<br>`TIER_100K` — Indicates a messaging limit of 100,000.<br>`TIER_NOT_SET` — Indicates the business phone number has not been used to send a message yet.<br>`TIER_UNLIMITED` — Indicates the business phone number has higher throughput. | `TIER_2K` |
| `<OLD_LIMIT>`<br>_String_ | **This parameter will be removed in February, 2026. Use `max_daily_conversations_per_business` instead.**<br>Indicates old [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits).<br>Values can be:<br>`TIER_50` — Indicates a messaging limit of 50.<br>`TIER_250` — Indicates a messaging limit of 250.<br>`TIER_2K` — Indicates a messaging limit of 2,000.<br>`TIER_10K` — Indicates a messaging limit of 10,000.<br>`TIER_100K` — Indicates a messaging limit of 100,000.<br>`TIER_NOT_SET` — Indicates the business phone number has not been used to send a message yet. | `TIER_UNLIMITED` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Example

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1748454394,\
      "changes": [\
        {\
          "value": {\
            "display_phone_number": "15550783881",\
            "event": "THROUGHPUT_UPGRADE",\
            "current_limit": "TIER_UNLIMITED"\
          },\
          "field": "phone_number_quality_update"\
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