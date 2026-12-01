<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix -->
WhatsApp Business Platform

Was this helpful?

# Offsite Pix payments

Updated: Nov 11, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix.md)

The Payments API enables businesses to collect payments from their customers via WhatsApp using dynamic Pix codes.

When using this integration, WhatsApp facilitates the communication between merchants and buyers. Merchants are responsible for integrating with a bank or PSP in order to generate dynamic Pix codes and confirm their payment. For Pix with redirect, WhatsApp also marks the order as paid for the buyer once the buyer’s bank completes the payment.

The same dynamic Pix code can be presented to the buyer as a code to copy, or as a switch into their bank app. You choose per message with a single field, and the rest of the payload stays the same.

## Before you start

1. Familiarize yourself with the [Orders API](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders). Orders are the entrypoint for collecting payments in WhatsApp.
2. You need an existing integration with a bank or PSP to generate dynamic Pix codes and do automatic reconciliation when a payment is made. You must be able to update the order status as soon as a payment is made. WhatsApp automatically marks the order as paid only for payments made with Pix with redirect. Buyers can still pay with the copied code, including on orders sent with `APPSWITCH`, and those payments show as paid only after your order status update.

## Payment experiences

The optional `flow_type` field inside the `pix_dynamic_code` object selects how WhatsApp presents Pix to the buyer.

### Copy and paste

Set `flow_type` to `COPYPASTE`, or omit the field. The buyer taps **Copy Pix code**, opens their bank app, and pastes the code there.

![Full order details message with Pix payment showing itemized products and Copy Pix code button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/672383950_1482949490230367_8421252382529780742_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=faeNP5x8OjsQ7kNvwGlzaRl&_nc_oc=AdqpkKfA776gIzIj5Tydkz9cwz8qtmMEq2_uTNY4CxOSZ6tZRVFnPifGQ4WxsuF9EOg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=QLB0Mr7x59axlnBG15XCWg&_nc_ss=7b289&oh=00_AQSE2T3JjxScIe2MiggJiTa6wNiSaeuazrhtEPs_aNls7g&oe=6B17B6F1)![Simplified order details message with Pix payment showing total amount and Copy Pix code button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/672670425_1482949493563700_8054150270835736863_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=SCk1U8bGHFIQ7kNvwGlcgzu&_nc_oc=AdqzO2SxLaRAcA90b0MA6dX5Ij8T834m46tRQHO5q75_exl_VB3E-dkBkBBDnvXV7Gc&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=QLB0Mr7x59axlnBG15XCWg&_nc_ss=7b289&oh=00_AQSf3f8E-Zsr0OKg5kSJY53oJuAnlL-wTDXhML_doFs2kg&oe=6B17AD05)

The full version above includes itemized products, and the simplified version shows only the total amount.

### Pix with redirect

Set `flow_type` to `APPSWITCH`. The buyer picks their bank inside WhatsApp, and WhatsApp opens the bank app with the payment details already filled in, so the buyer authorizes the payment instead of copying a code and entering it themselves.

![A buyer taps Pay with Pix on an order details message, picks a bank inside WhatsApp, enters their CPF once, reviews the payment, confirms it in the bank app, and returns to WhatsApp with the payment completed](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/853935349_1640266297832018_6428330029799745927_n.gif?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=sYIa-C0xoPcQ7kNvwFDrjrO&_nc_oc=AdqQXz97zLkqJaEPtfR0khDbzcJ-o10ZKxqT_bNJrMqE5lHjk56AjbFlLbqNtsycoPg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=QLB0Mr7x59axlnBG15XCWg&_nc_ss=7b289&oh=00_AQRpBF7-6VZcfrI3fBWu-RobgRWLFbD8frI9C5jVESTskA&oe=6B17D538)

Step by step:

1. The buyer taps **Pay with Pix** on the order details message.
2. WhatsApp shows a searchable list of banks, and the buyer picks the one they want to pay from. The first time a buyer pays this way, they also enter their CPF once and accept the WhatsApp Payments terms.
3. WhatsApp shows a review screen with your account holder name and the total, then opens the bank app on its payment confirmation screen.
4. The buyer confirms in the bank app and returns to WhatsApp, where the result of the payment is shown.

#### When buyers use the code instead

Pix with redirect renders in the WhatsApp consumer app for Android and iOS, in one-to-one chats, for buyers who are eligible for WhatsApp payments. Every other buyer gets the copy and paste experience from the same message, so you only ever send one payload. That includes buyers on WhatsApp Web, WhatsApp Desktop, and the WhatsApp Business app.

Pix with redirect also depends on the buyer’s bank being reachable, and WhatsApp offers the Pix code whenever it isn’t:

- **Bank coverage.** Not every bank supports Pix with redirect, and a bank that is temporarily unreachable can’t be picked from the list. When a connection can’t be established, the buyer is offered the code instead, with no automatic retry.
- **One attempt per order.** Once a buyer has started the flow for an order on their device, tapping the payment button again doesn’t reopen the bank. The Pix code stays available, so the buyer can still complete the payment.

**Copy Pix code** is also available next to the bank list, for a buyer whose bank isn’t listed or who prefers to pay manually. Keep a valid dynamic Pix code on every message, whichever `flow_type` you send.

## Roll out Pix with redirect gradually

Pix with redirect and copy and paste can perform differently depending on your audience, the flows your messages sit in, and what you are charging for. Results measured by Meta or by another business don’t necessarily carry over to your base, so treat the change as an experiment rather than a migration, and let your own numbers decide how far it goes.

A phased rollout keeps the comparison honest:

1. Start with a small share of your eligible buyers, for example 10%, and keep the rest on copy and paste as a control group.
2. Assign the experience per buyer phone number and hold that assignment steady for the whole phase, so the same buyer doesn’t get a different flow on every order.
3. Each week, compare the two groups on payment conversion, time to complete a payment, and support contacts.
4. Move to a larger share only once the previous phase holds up, and return that group to copy and paste if it doesn’t.

## Integration steps

The following sequence diagram shows the typical integration with Pix. Your API calls are the same for both payment experiences, and the diagram marks where they differ: how the buyer pays and how the order is marked as paid.

![Sequence diagram of the WhatsApp Pix payment flow between PSP or bank, merchant, WhatsApp, buyer, and buyer's bank. An alternative block splits the flow after the buyer creates the order. With COPYPASTE, the buyer copies the Pix code into their bank app and authorizes the payment, the PSP or bank confirms the payment to the merchant, and the merchant's order status message marks the order as paid. With APPSWITCH, the buyer chooses a bank in WhatsApp, is taken to the bank app with the payment prefilled, authorizes it, and returns to the conversation. The buyer's bank confirms the payment to WhatsApp, which marks the order as paid, and the PSP or bank confirms the payment to the merchant.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/862045383_1650666683458646_4988565461844264029_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=l2J3y2UruyMQ7kNvwFOOOO1&_nc_oc=AdrBPz1DGEt_ueInSjq2ryZuLZCNuExBoW2OqHxwXhqjZSMeDMxuQvIc2QRtMVirxVE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=QLB0Mr7x59axlnBG15XCWg&_nc_ss=7b289&oh=00_AQT2_M-cWDGyp-UBWXvq-tBvVReFL0svV-vbhWA1XsaQnw&oe=6B17C3CF)

### 1\. Send an order details message

Follow the full integration guide in the [Orders API page](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders).

If Pix is available on this order, provide a `pix_dynamic_code` to the `payment_settings` attribute. You can optionally include an `order` object with itemized products, fees, and discounts, or send a simplified message with just the total amount and payment settings.

#### Endpoint

```
POST /<PHONE_NUMBER_ID>/messages
```

#### Payload example

```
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
        "reference_id": "unique-reference-id",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "pix_dynamic_code",\
            "pix_dynamic_code": {\
              "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com...",\
              "merchant_name": "Account holder name",\
              "key": "39580525000189",\
              "key_type": "CNPJ"\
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

You can send a simplified order details message without the `order` object. This is useful when you don’t need to send itemized product details and only need to collect the total payment amount.

```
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
        "reference_id": "unique-reference-id",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "pix_dynamic_code",\
            "pix_dynamic_code": {\
              "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com...",\
              "merchant_name": "Account holder name",\
              "key": "39580525000189",\
              "key_type": "CNPJ"\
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

#### Select the payment experience

To offer Pix with redirect on an order, add `flow_type` to the `pix_dynamic_code` object. Everything else in the payload is unchanged, and you keep sending the same dynamic Pix code.

```
"payment_settings": [\
  {\
    "type": "pix_dynamic_code",\
    "pix_dynamic_code": {\
      "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com...",\
      "merchant_name": "Account holder name",\
      "key": "39580525000189",\
      "key_type": "CNPJ",\
      "flow_type": "APPSWITCH"\
    }\
  }\
]
```

Because `flow_type` is set per message, you decide the experience order by order and can change the mix at any time without any configuration change.

#### Parameters object

| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `payment_settings` | Optional | [Payment Settings Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#paymentsettingsobject) | List of payment related configuration objects. |

#### Payment settings

| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `type` | Required | String | Must be `pix_dynamic_code`. |
| `pix_dynamic_code` | Required | [Dynamic Pix Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#dynamicpixobject) | Dynamic Pix Code object that will be used to render the option to buyers during the checkout flow. |

#### Dynamic Pix code object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `code` | Required | String | The dynamic Pix code which will be copied by the buyer. |
| `merchant_name` | Required | String | Account holder name. Displayed in-app for the buyer for informational purposes. |
| `key` | Required | String | Pix key. Displayed in-app for the buyer for informational purposes. |
| `key_type` | Required | String | Pix key type. One of `CPF`, `CNPJ`, `EMAIL`, `PHONE` or `EVP`. |
| `flow_type` | Optional | String | Selects the [payment experience](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#payment-experiences) for this order. One of `APPSWITCH` or `COPYPASTE`. When the field is absent, buyers get the copy and paste experience. |

### 2\. Send an order status update

Follow the integration guide in the [Orders API page](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders) to send order status updates.

How the order is marked as paid depends on how the buyer paid:

- **Pix with redirect.** Once the buyer’s bank completes the payment, WhatsApp marks the order as paid for the buyer, with no `order_status` message from you. If the order details message includes the `order` object, WhatsApp also moves the order to `completed`, which is a final status. WhatsApp updates the order for successful payments only.
- **Copy and paste.** Your `order_status` message is what marks a payment made with the copied code as paid for the buyer, including when the buyer uses the code from a message sent with `APPSWITCH`. Confirm the payment with your bank or PSP, reconcile it against the dynamic Pix code you issued, and then send the `order_status` message with a payment status of `captured`.

Because a buyer can pay an order sent with `APPSWITCH` either way, you can send `captured` whenever your bank or PSP confirms a payment for one of those orders. Set the order status to `completed` in that update, since WhatsApp may already have completed the order. Once an order is paid, keep its payment status at `captured`, because a later `pending` or `failed` replaces the paid label.

How long your Pix code stays valid is yours to manage too, since WhatsApp doesn’t read that window out of the code. To stop a buyer paying an offer that no longer stands, close the order: send an order status of `canceled`, or set [`expiration`](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders#expirationobject) on the `order` object up front. Either way the payment button gives way to **View details** for the buyer in both the copy and paste and Pix with redirect experiences. That withdraws the button rather than the code, so expire the code with your bank or PSP as well, since a buyer who already copied it can still pay it there. See [supported order status](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders#orderstatussupported) for what each value means.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *