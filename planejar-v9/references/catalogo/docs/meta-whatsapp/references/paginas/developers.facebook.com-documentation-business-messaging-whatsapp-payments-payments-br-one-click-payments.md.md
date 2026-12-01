<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/one-click-payments.md -->
````
# One-click payments

**Warning:** This feature is not publicly available yet and is only available for businesses based in Brazil and their Brazilian customers. To enable payments for your businesses, please contact your Solution Partner.

Payments API also enables businesses to collect payments from their customers via WhatsApp using One-click payments.

When using this integration, WhatsApp facilitates communication between merchants and buyers. Merchants are responsible for storing payment credentials and integrating with a payment service provider (PSP) to submit these credentials, then complete and confirm the payments.

## Before you start

1. Familiarize yourself with the [Orders API](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders). Orders are the entrypoint for collecting payments in WhatsApp.
1. You will need an existing integration with a PSP and perform automatic reconciliation when a payment is made.
1. You must update the order status as soon as a payment is made.

## Integration steps
The following sequence diagram shows the typical integration with One-click payments.

### 1. Send an order details message
Follow the full integration guide in the [Orders API page](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders).

If One-click payments is available on this order, you will need to provide an `offsite_card_pay` object in the `payment_settings` attribute. You can optionally include an `order` object with itemized products, fees, and discounts, or send a simplified message with just the total amount and payment settings.

The following images show how the order details message with One-click payments appears in WhatsApp, in both full and simplified versions.

#### Endpoint

```html
POST /<PHONE_NUMBER_ID>/messages
```

#### Payload example

```json
{
  "recipient_type": "individual",
  "to": "<PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "order_details",
    "body": {
      "text": "Your message content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "<UNIQUE_REFERENCE_ID>",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "offsite_card_pay",\
            "offsite_card_pay": {\
              "last_four_digits": "5235",\
              "credential_id": "1234567"\
            }\
          }\
        ],
        "currency": "BRL",
        "total_amount": {
          "value": 50000,
          "offset": 100
        },
        "order": {
          "status": "pending",
          "tax": {
            "value": 0,
            "offset": 100,
            "description": "optional text"
          },
          "items": [\
            {\
              "retailer_id": "1234567",\
              "name": "Cake",\
              "amount": {\
                "value": 50000,\
                "offset": 100\
              },\
              "quantity": 1\
            }\
          ],
          "subtotal": {
            "value": 50000,
            "offset": 100
          }
        }
      }
    }
  }
}
```

#### Simplified payload example

You can send a simplified order details message without the `order` object. The simplified payload is useful when you don't need to send itemized product details and only need to collect the total payment amount.

```json
{
  "recipient_type": "individual",
  "to": "<PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "order_details",
    "body": {
      "text": "Your message content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "<UNIQUE_REFERENCE_ID>",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "offsite_card_pay",\
            "offsite_card_pay": {\
              "last_four_digits": "5235",\
              "credential_id": "1234567"\
            }\
          }\
        ],
        "currency": "BRL",
        "total_amount": {
          "value": 50000,
          "offset": 100
        }
      }
    }
  }
}
```

#### Parameters object
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `payment_settings` | Optional | [Payment Settings Object](#paymentsettingsobject) | List of payment related configuration objects. |

#### Payment settings {#paymentsettingsobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `type` | Required | String | Must be `offsite_card_pay`. |
| `offsite_card_pay` | Required | [Offsite Card Pay Object](#offsitecardpayobject) | Offsite Card Pay object that will be used to render the option to buyers during the checkout flow. |

#### Offsite card pay object {#offsitecardpayobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `last_four_digits` | Required | String | The last four digits of the card, which will be displayed to the user for confirmation before they accept the payment (by tapping the "Send payment" CTA button). |
| `credential_id` | Required | String | The ID of the credential associated with the card. After the user taps the "Send payment" CTA button, the merchant will receive a webhook from Meta notifying that confirmation from the user. The payload of that webhook will contain this `credential_id`, which the merchant will use to determine the card or credential for payments. |

### 2. Receive the webhook notification

After the WhatsApp user taps "Review payment", they see the payment confirmation screen shown below.

This webhook confirms the buyer's intention to make a payment and includes the ID of the credential to use.

#### Webhook notification payload example

```json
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
                "wa_id": "<WHATSAPP_USER_ID>"\
              }\
            ],\
            "messages": [\
              {\
                "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "timestamp": "<WEBHOOK_SENT_TIMESTAMP>",\
                "from_logical_id": "64244926160970",\
                "type": "interactive",\
                "interactive": {\
                  "type": "payment_method",\
                  "payment_method": {\
                    "payment_method": "offsite_card_pay",\
                    "payment_timestamp": 1726170122,\
                    "reference_id": "pix_test_webhook",\
                    "last_four_digits": "5235",\
                    "credential_id": "1234567"\
                  }\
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

### 3. Send an order status update

After the buyer confirms the payment, you must send an order status update. Follow the integration guide in the [Orders API page](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders).
````