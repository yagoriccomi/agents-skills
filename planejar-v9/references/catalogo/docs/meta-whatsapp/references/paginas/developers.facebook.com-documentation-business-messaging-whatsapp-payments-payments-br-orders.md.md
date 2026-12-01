<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders.md -->
````
# WhatsApp orders

Payments API introduces two new types of [interactive messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#interactive-messages):  `order_details` and `order_status`. These two message types are the entrypoint to collect payment in WhatsApp.

1. Send an `order_details` message to create an order in the buyer's WhatsApp client app. This message includes the payment settings used to collect payment and can optionally include an `order` object with itemized products, fees, and discounts. Without the `order` object, you can send a simplified order details message with just the total amount and payment settings. The payment settings will vary depending on the integration type ([Pix](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix), [payment links](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-links), [Boleto](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/boleto), [One Click Payments](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/one-click-payments)).
2. Send an `order_status` message when you update the order status, either based on the WhatsApp payment status change notification or based on your internal processes. You can also send a simplified status update without the `order` object. For payments made with [Pix with redirect](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#payment-experiences), WhatsApp marks the order as paid for the buyer. If the order details message includes the `order` object, WhatsApp also moves the order to `completed`, which is a final status.

When attached to an order details message, orders start in `pending` status. When the merchant has fully fulfilled the order and the buyer should not expect any further updates, the order must be marked as `completed`.

## Sending order messages
Both message types contain the same 4 main components of an interactive message: *header*, *body*, *footer*, and *action*. The parameters in the *action* component will vary based on the message type. In addition, both `order_details` and `order_status` messages can optionally include an `order` object containing a list of items, fees, and other details about the order.

Once the interactive message object is assembled, make a POST call to the [messages endpoint](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#messages). Remember to set the type to `interactive`.

### Order details example

The following images show how the full and simplified `order_details` messages appear in WhatsApp. The full version includes itemized products, while the simplified version displays only the total amount.

#### Endpoint

```html
POST /<PHONE_NUMBER_ID>/messages
```

#### Request body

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
        "reference_id": "unique-reference-id",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "payment_link",\
            "payment_link": {\
              "uri": "https://my-payment-link-url"\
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

### Simplified order details message

You can send a simplified order details message without the `order` object. The simplified order details message is useful when you don't need to send itemized product details and only need to collect the total payment amount.

Simplified order details messages do not support an image header. Instead of the thumbnail image, the total payment amount is displayed prominently at the top of the message. If an image is a required part of your use case, consider using the [Payment Request CTA Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta) solution instead.

#### Endpoint

```html
POST /<PHONE_NUMBER_ID>/messages
```

#### Request body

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
        "reference_id": "unique-reference-id",
        "type": "digital-goods",
        "payment_type": "br",
        "payment_settings": [\
          {\
            "type": "payment_link",\
            "payment_link": {\
              "uri": "https://my-payment-link-url"\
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

### Order status example

The following images show how the `order_status` message appears in WhatsApp after the payment is confirmed, for both the full and simplified versions.

#### Endpoint

```html
POST /<PHONE_NUMBER_ID>/messages
```

#### Request body

```json
{
  "recipient_type": "individual",
  "to": "<PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "order_status",
    "body": {
      "text": "your-mandatory-text-body-content"
    },
    "footer": {
      "text": "your-optional-text-footer-content"
    },
    "action": {
      "name": "review_order",
      "parameters": {
        "reference_id": "unique-reference-id",
        "order": {
          "status": "processing"
        },
        "payment": {
          "status": "captured",
          "timestamp": 1722445231
        }
      }
    }
  }
}
```

### Simplified order status example

#### Endpoint

```html
POST /<PHONE_NUMBER_ID>/messages
```

#### Request body

```json
{
  "recipient_type": "individual",
  "to": "<PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "order_status",
    "body": {
      "text": "your-mandatory-text-body-content"
    },
    "footer": {
      "text": "your-optional-text-footer-content"
    },
    "action": {
      "name": "review_order",
      "parameters": {
        "reference_id": "unique-reference-id",
        "payment": {
          "status": "captured",
          "timestamp": 1722445231
        }
      }
    }
  }
}
```

### Message response
For either type, if your message is sent successfully, you will get the following response:

```json
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "[PHONE_NUMBER_ID]",\
      "wa_id": "[PHONE-NUMBER_ID]"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY1MDUwNzY1MjAVAgARGBI5QTNDQTVCM0Q0Q0Q2RTY3RTcA"\
    }\
  ]
}
```

For all errors that can be returned and guidance on how to handle them, see [Cloud API Errors Codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes).

## Full API reference

### Order details

To send an order_details message, businesses must assemble an interactive object of type order_details with the following components:

#### Interactive object
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| type | Required | String | Must be `order_details`. |
| header | Optional | Object | Thumbnail image for order details message. It has the following fields:<br><br>- `type`: Must be `image`.<br>- `image`: See [Image Object](#imageobject).<br><br>If the header is not present, the API finds the first product with an image and uses the product image for the thumbnail image.<br> |
| body | Required | Object | An object with the body of the message. The object contains the following field:<br><br>- `text` string: The content of the message. Emojis and markdown are supported. Maximum length is 1024 characters. |
| footer | Optional | Object | An object with the footer of the message. The object contains the following field:<br><br>- `text` string: **Required** if footer is present. The footer content. Emojis, markdown, and links are supported. Maximum length is 60 characters. |
| action | Required | Action Object | See [Action Object](#actionobject) below. |

#### Image object {#imageobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| link | Required | String | Url of the image. |

#### Action object {#actionobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| name | Required | String | Must be `review_and_pay`. |
| parameters | Required | Parameters Object | See [Parameters Object](#paramsobject). |

#### Parameters object {#paramsobject}

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| reference_id | Required | String | Unique identifier for the order or invoice provided by the business. This cannot be an empty string and can only contain English letters, numbers, underscores, dashes, or dots, and should not exceed 60 characters.<br><br>The reference_id must be unique for each order_details message for the same business. If the partner would like to send multiple order_details messages for the same order, invoice, and so on, include a sequence number in the reference_id to ensure reference_id uniqueness. |
| type | Required | String | Must be one of `digital-goods` or `physical-goods`. |
| `payment_type` | Required | String | Must be `br`. |
| `payment_settings` | Optional | [Payment Settings Object](#paymentsettingsobject) | List of payment related configuration objects. |
| currency | Required | String | ISO 4217 currency code for the order. Must be `BRL` (Brazilian Real). |
| `total_amount` | Required | Amount Object | See [Amount Object](#amountobject).<br>**Warning:** `total_amount.value` must be equal to `order.subtotal.value` + `order.tax.value` + `order.shipping.value` - `order.discount.value` |
| order | Optional | Order Object | See [Order Object](#orderobject). |

#### Payment settings {#paymentsettingsobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| `type` | Required | String | One of `pix_dynamic_code`, `payment_link`, `boleto`, or `offsite_card_pay`. |
| `pix_dynamic_code`, `payment_link`, `boleto`, or `offsite_card_pay` | Required | Object | Payment instructions that the buyer sees during checkout. Include only the object that matches the `type` value. |

#### Order object {#orderobject}

| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| status | Required | String | Status of the order. Only supported value here is `pending`. |
| catalog_id | Optional | String | Unique identifier of the Facebook catalog being used by the business. |
| expiration | Optional | Expiration Object | Expiration for that order. The CTA for payment will be disabled after expiry on the user end. See [Expiration Object](#expirationobject). |
| items | Required | List of Item Objects | List must have at least one item. See [Item Object](#itemobject). |
| subtotal | Required | Amount Object | See [Amount Object](#amountobject).<br><br>**Warning:** The value **must be equal** to sum of (`item.amount.value` or `item.sale_amount.value`) * `item.quantity`.<br><br>The following fields are part of the `subtotal` object:<br><br>`offset` string<br><br>- **Required.** Must be `100` for `BRL`.<br><br>`value` string<br><br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, S$12.34 has value 1234. |
| tax | Required | Amount With Description Object | The tax information for this order. Even though the object is required, the amount can be zero. When the amount is zero, the client does not render the tax line. See [Amount With Description Object](#amountdescriptionobject). |
| shipping | Optional | Amount With Description Object | See [Amount Object](#amountdescriptionobject). |
| discount | Optional | Discount Object | The discount for the order. See [Discount object](#discountobject). |

#### Expiration object {#expirationobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| timestamp | Required | String | UTC time in seconds. Minimum threshold is 300 seconds. |
| description | Required | String | Text explanation for when the order will expire. Max character limit is 120 characters. |

#### Item object {#itemobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| `retailer_id` | Required | String | Content ID for an item in the order from your catalog. |
| name | Required | String | The item's name to be displayed to the user. Cannot exceed 60 characters. |
| amount | Required | Amount Object | The price per item. See [Amount Object](#amountobject). |
| quantity | Required | Integer | Number of items in this order. |
| sale_amount | Optional | Amount Object | The discounted price per item. This should be less than the original amount. If included, this field is used to calculate the subtotal amount. See [Amount Object](#amountobject). |

#### Discount object {#discountobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| value | Required | Integer | Positive integer representing the amount value multiplied by offset. For example, 12.34 BRL has value 1234. |
| offset | Required | Integer | Must be `100` for `BRL`. |
| description | Optional | String | Max character limit is 60 characters. |
| `discount_program_name` | Optional | String | Text used for defining incentivized orders. If order is incentivized, the merchant needs to define this information. Max character limit is 60 characters. |

#### Amount object {#amountobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| value | Required | Integer | Positive integer representing the amount value multiplied by offset. For example, 12.34 BRL has value 1234. |
| offset | Required | Integer | Must be `100` for `BRL`. |

#### Amount object (with description) {#amountdescriptionobject}
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| value | Required | Integer | Positive integer representing the amount value multiplied by offset. For example, 12.34 BRL has value 1234. |
| offset | Required | Integer | Must be `100` for `BRL`. |
| description | Optional | String | Max character limit is 60 characters. |

### Order status
To send an order_status message, businesses must assemble an interactive object of type order_status with the following components:

#### Interactive object
| **Field Name** | **Optional?** | **Type** | **Description** |
| --- | --- | --- | --- |
| type | Required | String | Must be `order_status`. |
| header | Optional | Object | Optional object for the message's header for the message. |
| body | Required | Object | An object with the body of the message. The object contains the following field:<br><br>- `text` string: The content of the message. Emojis and markdown are supported. Maximum length is 1024 characters. |
| footer | Optional | Object | An object with the footer of the message. The object contains the following field:<br><br>- `text` string: **Required** if footer is present. The footer content. Emojis, markdown, and links are supported. Maximum length is 60 characters. |
| action | Required | Action Object | See [Action Object](#statusactionobject) below. |

#### Action object {#statusactionobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| name | Required | String | Must be `review_order`. |
| parameters | Required | Parameters Object | See [Parameters Object](#statusparamsobject). |

#### Parameters object {#statusparamsobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| reference_id | Required | String | The unique ID provided in the `order_details` message. |
| order | Optional | Order Object | See [Order Object](#statusorderobject). |
| payment | Optional | Payment Object | See [Payment Object](#statuspaymentobject). |

#### Order object {#statusorderobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| status | Required | String | The new order status. [See supported order status](#orderstatussupported). |
| description | Optional | String | Optional text for sharing status related information in order-details page. Could be useful while sending cancellation. Length should not exceed 120 characters. |

#### Payment object {#statuspaymentobject}
| Field Name | Optional? | Type | Description |
| --- | --- | --- | --- |
| status | Required | String | The new payment status. [See supported payment status](#paymentstatussupported). |
| timestamp | Optional | Integer | Optional epoch timestamp in seconds. |

#### Supported order status {#orderstatussupported}
The following order status values are supported:

| Value | Description |
| --- | --- |
| `pending` | Order is pending / not processed yet. |
| `processing` | Merchant/partner is fulfilling the order, performing service, and so on. |
| `partially_shipped` | The merchant has shipped part of the products in the order. |
| `shipped` | All the products in order have been shipped by the merchant. |
| `completed` | The order is completed and no further action is expected from the user or the partner/merchant. |
| `canceled` | The partner/merchant would like to cancel the order_details message for the order/invoice. The status update will fail if there is already a successful or pending payment for this order_details message. |

#### Supported payment status {#paymentstatussupported}
The following payment status values are supported:

| Value | Description |
| --- | --- |
| `pending` | Payment is pending. |
| `captured` | Payment was successfully captured. Receiving this payment status will update the order bubble to include the "paid" label (with green checkmark). For payments made with [Pix with redirect](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#payment-experiences), WhatsApp applies the "paid" label once the buyer's bank completes the payment, without a `captured` update from you. |
| `failed` | Payment failed. |

## Errors and statuses
These are the relevant errors for the WhatsApp Payments API:
| Error Code | Description |
| --- | --- |
| `2040 - Message is not supported` | The message you are trying to send cannot be received by this user |
| `2046 - Order status invalid transition` | The order status cannot be updated from the existing value to the new one |
| `2047 - Order cancellation failure` | The order could not be cancelled |

For a comprehensive list with detailed descriptions of error codes and HTTP status codes, please refer to our [Error Codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) document.
````