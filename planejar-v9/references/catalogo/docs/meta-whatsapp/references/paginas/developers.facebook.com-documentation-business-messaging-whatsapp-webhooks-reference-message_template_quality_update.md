<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/message_template_quality_update -->
WhatsApp Business Platform

Was this helpful?

# message\_template\_quality\_update webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/message_template_quality_update.md)

This reference describes trigger events and payload contents for the Messaging account `message_template_quality_update` webhook.

The **message\_template\_quality\_update** webhook notifies you of changes to a template’s [quality score](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-quality).

## Triggers

- A template’s quality score changes.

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
            "previous_quality_score": "<PREVIOUS_QUALITY_SCORE>",\
            "new_quality_score": "<NEW_QUALITY_SCORE>",\
            "message_template_id": <TEMPLATE_ID>,\
            "message_template_name": "<TEMPLATE_NAME>",\
            "message_template_language": "<TEMPLATE_LANGUAGE_AND_LOCALE_CODE>"\
          },\
          "field": "message_template_quality_update"\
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
| `<NEW_QUALITY_SCORE>`<br>_String_ | New template [quality score](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-quality).<br>Values can be:<br>`GREEN` — Indicates high quality.<br>`RED` — Indicates low quality.<br>`YELLOW` — Indicates medium quality.<br>`UNKNOWN` — Indicates quality pending. | `GREEN` |
| `<PREVIOUS_QUALITY_SCORE>`<br>_String_ | Previous template [quality score](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-quality).<br>Values can be:<br>`GREEN` — Indicates high quality.<br>`RED` — Indicates low quality.<br>`YELLOW` — Indicates medium quality.<br>`UNKNOWN` — Indicates quality pending. | `YELLOW` |
| `<TEMPLATE_ID>`<br>_Integer_ | Template ID. | `806312974732579` |
| `<TEMPLATE_NAME>`<br>_String_ | Template name. | `welcome_template` |
| `<TEMPLATE_LANGUAGE_AND_LOCALE_CODE>`<br>_String_ | Template [language and locale](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages) code. | `en-US` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Example

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1674864290,\
      "changes": [\
        {\
          "value": {\
            "previous_quality_score": "GREEN",\
            "new_quality_score": "YELLOW",\
            "message_template_id": 806312974732579,\
            "message_template_name": "welcome_template",\
            "message_template_language": "en-US"\
          },\
          "field": "message_template_quality_update"\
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