<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/payment_configuration_update -->
WhatsApp Business Platform

Was this helpful?

# payment\_configuration\_update webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/payment_configuration_update.md)

This reference describes trigger events and payload contents for the Messaging account **payment\_configuration\_update** webhook.

The **payment\_configuration\_update** webhook notifies you of changes to payment configurations for [Payments API India](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/overview) and [Payments API Brazil](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/overview).

## Triggers

- The payment configuration associated with a Messaging account has been connected to a payment gateway account.
- The payment configuration associated with a Messaging account has been disconnected from a payment gateway account.
- The payment configuration associated with a Messaging account is now active.

## Syntax

```
{
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "changes": [\
        {\
          "field": "payment_configuration_update",\
          "value": {\
            "configuration_name": "<PAYMENT_CONFIGURATION_NAME>",\
            "provider_name": "<PAYMENT_GATEWAY_PROVIDER_NAME>",\
            "provider_mid": "<PAYMENT_GATEWAY_MERCHANT_ACCOUNT_ID>",\
            "status": "<PAYMENT_CONFIGURATION_STATUS>",\
            "created_timestamp": <PAYMENT_CONFIGURATION_CREATION_TIMESTAMP>,\
            "updated_timestamp": <PAYMENT_CONFIGURATION_UPDATE_TIMESTAMP>\
          }\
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
| `<PAYMENT_CONFIGURATION_CREATION_TIMESTAMP>`<br>_Integer_ | UNIX timestamp indicated when the payment configuration was created. | `1748827100` |
| `<PAYMENT_CONFIGURATION_NAME>`<br>_String_ | Payment configuration name to be used in the Order Details messages. | `razorpay-prod` |
| `<PAYMENT_CONFIGURATION_STATUS>`<br>_String_ | Payment configuration status.<br>Values can be:<br>`Active` — Indicates the payment configuration has been tested in WhatsApp Manager and can now be used with Payments API.<br>`Needs Connecting` — Indicates the payment configuration has been disconnected from the payment gateway and needs to be connected again.<br>`Needs Testing` — Indicates the payment configuration has been connected to the payment gateway but still needs testing in WhatsApp Manager. | `Needs Connecting` |
| `<PAYMENT_CONFIGURATION_UPDATE_TIMESTAMP>`<br>_Integer_ | UNIX timestamp indicated when the payment configuration was updated. | `1749320300` |
| `<PAYMENT_GATEWAY_MERCHANT_ACCOUNT_ID>`<br>_String_ | Payment gateway merchant account ID. | `acc_GP4lfNA0iIMn5B` |
| `<PAYMENT_GATEWAY_PROVIDER_NAME>`<br>_String_ | Name of the payment gateway provider associated with the payment configuration. Values can be:<br>- `billdesk`<br>- `payu`<br>- `razorpay`<br>- `zaakpay` | `razorpay` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Example payload

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1739321024,\
      "changes": [\
        {\
          "field": "payment_configuration_update",\
          "value": {\
            "configuration_name": "razorpay-prod",\
            "provider_name": "razorpay",\
            "provider_mid": "acc_GP4lfNA0iIMn5B",\
            "status": "Needs Testing",\
            "created_timestamp": 1748827100,\
            "updated_timestamp": 1749320300\
          }\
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