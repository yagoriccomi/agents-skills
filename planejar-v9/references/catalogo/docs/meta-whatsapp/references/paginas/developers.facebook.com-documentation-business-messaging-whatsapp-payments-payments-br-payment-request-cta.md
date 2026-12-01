<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta -->
WhatsApp Business Platform

Was this helpful?

# Payment request CTA templates (Brazil)

Updated: Nov 11, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta.md)

## Overview

**Payment request CTA buttons** enable merchants in Brazil to request payments from customers through template messages on WhatsApp, without requiring order details API integration. Merchants simply embed Pix, Boleto, Payment Link, or one-click payment information in their message templates, allowing customers to pay directly from the conversation.

* * *

## Key benefits

- **Direct payment embedding**
Payment codes (Pix, Boleto, Payment Link) and one-click card payment details can be embedded directly in templates without order details API integration.
- **Flexible payment requests**
Choose any supported payment method and customize payment details.
- **Flexible button combinations**
Payment request buttons can be combined with other button types within a message template, allowing businesses to offer a variety of actions—not limited to payments—in a single message.
- **Multiple payment options**
Businesses can include up to three payment request buttons in a message, each supporting a different payment method. This enables customers to choose their preferred payment option directly from the conversation.

* * *

## Supported payment methods

- **Pix Dynamic Code**
- **Boleto**
- **Payment Link**
- **One-click payment**

* * *

## Creating a payment request template on WhatsApp Manager

To create a template with a payment request CTA, you need a business portfolio with a Messaging account.

In **WhatsApp Manager** \> **Account tools**:

1. Click on `create template`
2. Select `Utility` or `Marketing` category to see the `Default` template format option.
3. Select `Default` template format, and click **Next**
4. Enter the desired `template name` and supported `locale`
   - Depending on the number of `locales` selected there will be an equal number of template variants. Fill in the template details for each locale.
5. Fill in template components such as `Header`, `Body`, and optional `footer` text.

   - For the `Header`, you can choose one of three media types: `Text`, `Image` or `Document`. Choose `Document` if you want to send **PDF files** in the header of this template.
6. Add a button of type ‘Request Payment’ from the Buttons menu.
7. Select **Pix**, **Boleto**, **Payment Link**, or **One-Click Payment** from the **Payment Type** dropdown menu.
For Pix, Boleto, and Payment Link, enter a sample value in the provided field. One-Click Payment has no sample value.


> Note: The value entered is for demonstration purposes only. The actual code or URI will be unique to each customer interaction and will be included in the send payload.


![WhatsApp Manager button editor with Type of Action set to 'Request payment' and Payment Type set to 'Payment link'](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/643964605_1446106083914708_4271285282642761996_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=BWu4om2clnIQ7kNvwHGDbrF&_nc_oc=AdreNhUCQl8XET9RdXRa39G6X9dZrbQ5FQ6TyhtUcEFpU9yQxnXmA2W5_Mi9QkPvgwc&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=93Jnn4etfGRmfLBohHgOZA&_nc_ss=7b289&oh=00_AQTg68m6lS-wgHJrahyY9YEM2fU9QPeh7yjDfMxqIuo1ZA&oe=6B18AFA1)

1. Click submit.
2. Once submitted, templates will be [categorized as per the guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#template-category-guidelines) and undergo the [approval process](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review#approval-process).
3. The template will be approved or rejected after the template components are verified by the system.
   - If you believe the determined category is not consistent with our template category guidelines, please confirm there are no [common issues](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review) that leads to rejections and if you are looking for further clarification you may [request a review](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#requesting-review) of the template via [Business Support⁠](https://business.facebook.com/business-support-home/). Once approved, the template [status](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-status) will be changed to `ACTIVE`.
   - The template status can change automatically from `ACTIVE` to `PAUSED` or `DISABLED` based on customer feedback and engagement. [Monitor status changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-review#common-rejection-reasons) and take appropriate actions whenever such change occurs.

* * *

## Creating a payment request template using APIs

#### Endpoint

```
POST /<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates
```

#### Request body

```
{
  "name": "<TEMPLATE_NAME>",
  "language": "<TEMPLATE_LANGUAGE_CODE>",
  "category": "UTILITY",
  "components": [\
    {\
      "type": "HEADER",\
      "format": "text",\
      "text": "Header Text"\
    },\
    {\
      "type": "BODY",\
      "text": "Body Text"\
    },\
    {\
      "type": "FOOTER",\
      "text": "Footer text"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "PAYMENT_REQUEST",\
          "text": "Copy Boleto code",\
          "payment_setting": {\
            "type": "boleto",\
            "boleto": {\
              "digitable_line": "03399026944140000002628346101018898510000008848"\
            }\
          }\
        },\
        {\
          "type": "PAYMENT_REQUEST",\
          "text": "Copy Pix code",\
          "payment_setting": {\
            "type": "pix_dynamic_code",\
            "pix_dynamic_code": {\
              "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com..."\
            }\
          }\
        },\
        {\
          "type": "PAYMENT_REQUEST",\
          "text": "Open payment link",\
          "payment_setting": {\
            "type": "payment_link",\
            "payment_link": {\
              "uri": "https://my-payment-link-url"\
            }\
          }\
        }\
      ]\
    }\
  ]
}
```

#### One-click payment request button

One-click payment is the only payment type that has no sample value at template creation. Set `type` and omit the payment object. A template that includes a payment request button supports three buttons in total, so replace one of the buttons in the request body example rather than adding a fourth.

```
{
  "type": "PAYMENT_REQUEST",
  "text": "Review payment",
  "payment_setting": {
    "type": "offsite_card_pay"
  }
}
```

#### Example response

```
{
  "id": "123455683495832",
  "status": "Approved",
  "category": "UTILITY"
}
```

* * *

## Sending payment request messages

The following image shows examples of payment request template messages rendered in WhatsApp, with Pix, Boleto, and Payment Link buttons respectively.

![Three examples of payment request CTA template messages in WhatsApp showing Pix, Boleto, and Payment Link buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/671726563_1482845433574106_2190347823547508578_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ukInrcySDXUQ7kNvwHw_7M_&_nc_oc=AdofB3AjmA5aStdVrng4dSEnx41vYLAifqD1r4az9n3gDA8vvz2zQWmeG4tp_R2sTr0&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=93Jnn4etfGRmfLBohHgOZA&_nc_ss=7b289&oh=00_AQTRWXCPjS6CGHGHNfwxBKZ04y2emtgqz-Ao4LzLTUakPA&oe=6B18AACC)

#### Endpoint

```
POST /<PHONE_NUMBER_ID>/messages
```

#### Request body

```
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<PHONE_NUMBER>",
  "type": "template",
  "template": {
    "name": "<TEMPLATE_NAME>",
    "language": {
      "code": "<LANGUAGE>"
    },
    "components": [\
      {\
        "type": "button",\
        "sub_type": "payment_request",\
        "index": "0",\
        "parameters": [\
          {\
            "type": "action",\
            "action": {\
              "payment_request": {\
                "payment_setting": {\
                  "type": "boleto",\
                  "boleto": {\
                    "digitable_line": "03399026944140000002628346101018898510000008848"\
                  }\
                }\
              }\
            }\
          }\
        ]\
      },\
      {\
        "type": "button",\
        "sub_type": "payment_request",\
        "index": "1",\
        "parameters": [\
          {\
            "type": "action",\
            "action": {\
              "payment_request": {\
                "payment_setting": {\
                  "type": "pix_dynamic_code",\
                  "pix_dynamic_code": {\
                    "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com..."\
                  }\
                }\
              }\
            }\
          }\
        ]\
      },\
      {\
        "type": "button",\
        "sub_type": "payment_request",\
        "index": "2",\
        "parameters": [\
          {\
            "type": "action",\
            "action": {\
              "payment_request": {\
                "payment_setting": {\
                  "type": "payment_link",\
                  "payment_link": {\
                    "uri": "https://my-payment-link-url"\
                  }\
                }\
              }\
            }\
          }\
        ]\
      }\
    ]
  }
}
```

#### One-click payment request button

For one-click payment, `currency` and `total_amount` are siblings of `payment_setting` inside `payment_request`, not fields of `payment_setting`. Replace one of the button components in the request body example with this component.

```
{
  "type": "button",
  "sub_type": "payment_request",
  "index": "0",
  "parameters": [\
    {\
      "type": "action",\
      "action": {\
        "payment_request": {\
          "currency": "BRL",\
          "total_amount": {\
            "value": 1000,\
            "offset": 100\
          },\
          "payment_setting": {\
            "type": "offsite_card_pay",\
            "offsite_card_pay": {\
              "last_four_digits": "4242",\
              "credential_id": "cred_abc123"\
            }\
          }\
        }\
      }\
    }\
  ]
}
```

#### Pix with redirect payment request button

To use Pix with redirect, set `flow_type` to `APPSWITCH` in the `pix_dynamic_code` object. WhatsApp users seeing the payment request are then directed to open their bank app, authorize the Pix payment, then return to WhatsApp. If you omit `flow_type`, it defaults to `COPYPASTE`. For how each experience works and when buyers get the Pix code instead, see [Payment experiences](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#payment-experiences).

Replace the Pix button component in the request body example with this component.

```
{
  "type": "button",
  "sub_type": "payment_request",
  "index": "1",
  "parameters": [\
    {\
      "type": "action",\
      "action": {\
        "payment_request": {\
          "payment_setting": {\
            "type": "pix_dynamic_code",\
            "pix_dynamic_code": {\
              "code": "00020101021226700014br.gov.bcb.pix2548pix.example.com...",\
              "flow_type": "APPSWITCH"\
            }\
          }\
        }\
      }\
    }\
  ]
}
```

#### Example response

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "<PHONE_NUMBER>",\
      "wa_id": "<PHONE_NUMBER>"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgNNTUxMTk4Nzg2NjI5NRUCABEYEjUxOTBGNEU0RDA2MjdCMUVBOQA=",\
      "message_status": "accepted"\
    }\
  ]
}
```

* * *

## Combining with limited-time offer templates

Payment request CTA buttons can be combined with limited-time offer templates to send time-sensitive payment requests that display a countdown timer alongside payment options. To add the `limited_time_offer` component to your template, include it in the `components` array of your [template creation payload](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta/#creating-a-payment-request-template-using-apis). For the full component schema, supported header formats, and button ordering requirements, see [Limited-time offer templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/limited-time-offer-templates).

The following images show examples of limited-time offer templates combined with payment request CTA buttons rendered in WhatsApp.

![Limited-time offer template with a payment link button and a URL button in WhatsApp](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/670598387_1482845463574103_1631971666174253422_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Q9SBf8OswSkQ7kNvwH4QP04&_nc_oc=Adqca6U_2jgwM-yTfcsxhp996ZisInOD8AfY0XcUpKsqLC8CypxuHevyDJ5P5lJo-_E&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=93Jnn4etfGRmfLBohHgOZA&_nc_ss=7b289&oh=00_AQT4mGyySxECfsI84XvnFP7aN1qWK9QvuW7LghpF_WDEiw&oe=6B18AFE6)![Limited-time offer template with Pix code and payment link buttons in WhatsApp](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/670446224_1482845466907436_5665108244682362561_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=9wtoaeSLZcIQ7kNvwEUcCjb&_nc_oc=AdpkQKmel45v_XIlc8T-wzt_QrggNbpEdrNkcYR9KRBggBd6UIZGtdG38G7BJv0eoGc&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=93Jnn4etfGRmfLBohHgOZA&_nc_ss=7b289&oh=00_AQRiUhzQFkB-yXkAifh3Eeb4MXwvT_jINDkNG-JIlr5tFA&oe=6B18BF5F)

### Managing payment code and link expiration

The payment request CTA button remains active in the conversation even after the limited-time offer is displayed as expired. WhatsApp does not automatically disable the payment button when the Pix code, Boleto, or Payment Link is no longer valid. You are responsible for managing the expiration of the underlying payment code or link to match your offer’s validity — whether the offer is time-bound, inventory-limited, or invalidated for any other reason.

* * *

## Parameters

#### Buttons object

| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `type` | Required | String | Must be `PAYMENT_REQUEST` for payment messages. |
| `text` | Required | String | The button label. Must be `Copy Pix code` for `pix_dynamic_code`, `Copy Boleto code` for `boleto`, `Open payment link` for `payment_link`, or `Review payment` for `offsite_card_pay`. |
| `payment_setting` | Required | [Payment Setting Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta/#paymentsettingsobject) | Payment configuration object. |

#### Payment request object

The `payment_request` object is nested under `action` when you send a payment request message.

| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `payment_setting` | Required | [Payment Setting Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta/#paymentsettingsobject) | Payment configuration object. |
| `currency` | Conditionally required | String | ISO 4217 currency code for the payment. Must be `BRL` (Brazilian Real). Required when using one-click payment (`offsite_card_pay`). Optional for `pix_dynamic_code`, where it is used with `total_amount` to display the payment amount. Not used for `boleto` or `payment_link`. |
| `total_amount` | Conditionally required | Amount Object | See [Amount Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta/#amountobject). Required when using one-click payment (`offsite_card_pay`). Optional for `pix_dynamic_code`, where the amount is shown to the user. Not used for `boleto` or `payment_link`. |

#### Payment setting

| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `type` | Required | String | One of `pix_dynamic_code`, `payment_link`, `boleto`, or `offsite_card_pay`. |
| `pix_dynamic_code`, `payment_link`, or `boleto` | Conditionally required | Object | Required when `type` is `pix_dynamic_code`, `payment_link`, or `boleto`. Payment instructions displayed to WhatsApp users during checkout. Include only the object that matches the `type` value. |
| `offsite_card_pay` | Conditionally required | [One-click payment object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta/#oneclickpaymentobject) | When creating a template, set `type` to `offsite_card_pay` and omit this object. When sending a payment request message, include this object. |

#### Amount object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `value` | Required | Integer | Positive integer representing the amount value multiplied by offset. For example, 12.34 BRL has value 1234. |
| `offset` | Required | Integer | Must be `100` for `BRL`. |

#### Dynamic Pix code object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `pix_dynamic_code` | Required | String | The dynamic Pix code which will be copied by the buyer. |
| `flow_type` | Optional | String | Controls the Pix payment experience. One of:<br>- `APPSWITCH` — WhatsApp users open their bank app, authorize the Pix payment, and return to WhatsApp.<br>- `COPYPASTE` — WhatsApp users copy the Pix code and paste it into their bank app.<br>Defaults to `COPYPASTE` if omitted. |

#### Payment link object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `uri` | Required | String | The Payment Link’s URI which will be opened in the web browser, when the user taps on the Payment Link CTA button. |

#### Boleto object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `digitable_line` | Required | String | The Boleto digital line / code which will be copied to the clipboard, when the user taps on the Boleto CTA button. |

#### One-click payment object

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `last_four_digits` | Required | String | Last four digits of the card. We display these digits to the user for confirmation before payment. Only include this field when sending a payment request message. |
| `credential_id` | Optional | String | Identifier for the payment credential associated with the card. If provided, the payment confirmation webhook includes this value so you can identify the card or credential used for the payment. Only include this field when sending a payment request message. |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *