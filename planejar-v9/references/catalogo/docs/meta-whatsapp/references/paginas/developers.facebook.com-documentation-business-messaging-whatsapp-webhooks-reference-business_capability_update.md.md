<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/business_capability_update.md -->
````
# business_capability_update webhook reference

This reference describes trigger events and payload contents for the Messaging account **business_capability_update** webhook.

The **business_capability_update** webhook notifies you of WhatsApp account hierarchy or business portfolio capability changes ([messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits#increasing-your-limit), [phone number limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#registered-number-cap), etc.). You receive these notifications through the associated Messaging account, which holds the webhook subscription.

## Triggers

- A Messaging account is created.
- A WhatsApp account hierarchy or business portfolio business capability (for example, [messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits#increasing-your-limit), [phone number limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#registered-number-limits)) is increased or decreased.

## Syntax

```html
{
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "changes": [\
        {\
          "value": {\
            "max_daily_conversation_per_phone": <MAX_DAILY_CONVERSATIONS_PER_PHONE>,\
            "max_daily_conversations_per_business": <MAX_DAILY_CONVERSATIONS_PER_BUSINESS>,\
            "max_phone_numbers_per_business": <MAX_PHONES_PER_BUSINESS_PORTFOLIO>,\
            "max_phone_numbers_per_waba": <MAX_PHONES_PER_WHATSAPP_BUSINESS_ACCOUNT>\
          },\
          "field": "business_capability_update"\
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
| `<MAX_DAILY_CONVERSATIONS_PER_PHONE>`<br><br>_Integer_ | **This parameter will be removed in February, 2026. Use `max_daily_conversations_per_business` instead.**<br><br>Business portfolio's [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits). Values can be:<br><br>- `250`<br>- `2000`<br>- `10000`<br>- `100000`<br>- `-1`<br><br>A value of `-1` indicates unlimited messaging. | `2000` |
| `<MAX_DAILY_CONVERSATIONS_PER_BUSINESS>`<br><br>_Integer_ | Business portfolio's [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits).<br><br>Value can be:<br><br>- `TIER_250`<br>- `TIER_2K`<br>- `TIER_10K`<br>- `TIER_100K`<br>- `TIER_UNLIMITED` | `TIER_UNLIMITED` |
| `<MAX_PHONES_PER_BUSINESS_PORTFOLIO>`<br><br>_Integer_ | Maximum number of business phone numbers the business portfolio can have.<br><br>This property is only included if `max_daily_conversation_per_phone` is set to `250`. | `2` |
| `<MAX_PHONES_PER_WHATSAPP_BUSINESS_ACCOUNT>`<br><br>_Integer_ | Maximum number of business phone numbers allowed per WhatsApp account hierarchy.<br><br>This property is only included if `max_daily_conversation_per_phone` is **not** set to `250`. | `25` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br><br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br><br>_String_ | Messaging account ID. | `102290129340398` |

## Payload example

```json
{
  "entry": [\
    {\
      "id": "524126980791429",\
      "time": 1739321024,\
      "changes": [\
        {\
          "value": {\
            "max_daily_conversations_per_business": 2000,\
            "max_phone_numbers_per_waba": 25\
          },\
          "field": "business_capability_update"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```
````