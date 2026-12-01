<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_name_update -->
WhatsApp Business Platform

Was this helpful?

# phone\_number\_name\_update webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_name_update.md)

This reference describes trigger events and payload contents for the Messaging account **phone\_number\_name\_update** webhook.

The **phone\_number\_name\_update** webhook notifies you of business phone number [display name verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names#display-name-verificationn) outcomes.

## Triggers

- A newly created business phone number’s display name is reviewed.
- A business phone number’s already approved display name is edited and reviewed.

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
            "decision": "<DECISION>",\
            "requested_verified_name": "<REQUESTED_DISPLAY_NAME>",\
            "rejection_reason": "<REJECTION_REASON>"\
          },\
          "field": "phone_number_name_update"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

## Parameters

The following parameters can appear in a **phone\_number\_name\_update** webhook notification payload.

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number. | `15550783881` |
| `<DECISION>`<br>_String_ | Indicates the outcome of the business phone number [display name verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#display-name-verification) process.<br>`APPROVED` — Indicates the display name has been approved and will now appear at the top of the business phone number’s profile in the WhatsApp client.<br>`DEFERRED` — Indicates a decision has been deferred.<br>`PENDING` — Indicates a decision is still pending further review.<br>`REJECTED` — Indicates the display name has been rejected. You can edit the name using [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/overview/). Review our [display name guidelines⁠](https://www.facebook.com/business/help/757569725593362) before editing. | `APPROVED` |
| `<REJECTION_REASON>`<br>_String_ | The reason why the business phone number display name was rejected, if it was rejected. Review our display name guidelines for common rejection reasons.<br>Values can be:<br>`NAME_EMPLOYEE_ISSUE` — Rejected because the display name included a person’s name or employee identifier.<br>`NAME_ENDCLIENT_NOTRELATED` — Rejected because the display name included an unrelated business’s name.<br>`NAME_FORMAT_UNACCEPTABLE` — Rejected because the display name used an unacceptable format.<br>`NAME_INDIVIDUAL_ISSUE` — Rejected because the display name included a person’s name or employee identifier.<br>`NAME_NOT_CONSISTENT` — Rejected because the display name was not consistent with the business’s branding.<br>`null` — Indicates name was accepted.<br>`UNKNOWN` — Rejected for an unknown reason. Contact support. | `APPROVED` |
| `<REQUESTED_DISPLAY_NAME>`<br>_String_ | The business phone number display name collected when the number was created, or name submitted when editing an already approved display name. | `Lucky Shrub` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Example

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1739321024,\
      "changes": [\
        {\
          "value": {\
            "display_phone_number": "15550783881",\
            "decision": "APPROVED",\
            "requested_verified_name": "Lucky Shrub",\
            "rejection_reason": null\
          },\
          "field": "phone_number_name_update"\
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