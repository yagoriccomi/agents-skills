<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg -->
WhatsApp Business Platform

Was this helpful?

# Receive payments via payment gateways on WhatsApp

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg.md)

Your business can enable customers to pay for their orders through our partner payment gateways without leaving WhatsApp. Businesses can send customers order\_details messages, then get notified about payment status updates via webhook notifications.

## Overview

Currently, customers browse business catalogs, add products to cart, and send orders with our set of commerce messaging solutions, which includes [Single Product Message, Multi Product Message, and Product Detail Page](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products). Now, with the Payments API, businesses can send customers a _bill_, so the customer can complete their order by paying the business without having to leave WhatsApp.

Our payments solution is currently enabled by BillDesk, Razorpay, PayU, and Zaakpay, a third-party payments service provider. You must have a BillDesk, Razorpay, PayU, or Zaakpay account in order to receive payments on WhatsApp.

You can expect more payment providers to be added in the future.

## How it works

First, the business composes and sends an `order_details` message. An `order_details` message is a new type of `interactive` message, which always contains the same 4 main components: **header**, **body**, **footer**, and **action**. Inside the `action` component, the business includes all the information needed for the customer to complete their payment.

Each `order_details` message contains a unique `reference_id` provided by the business, and that unique ID is used throughout the flow to track the order.

Once the message is sent, the business waits for a payment status update via webhooks. Businesses get notified when the payment status changes, but they must not solely rely on these webhooks notifications due to security reasons. WhatsApp also provides a payment lookup API that can be used to retrieve the payment statuses directly anytime.

## Purchase flow in app

In the WhatsApp app, the purchase flow has the following steps:

1. Customers send an order with selected products to the business either through simple text messages or using other interactive messages such as [Single Product Message, Multi Product Message, and Product Detail.](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products)

2. Once the business receives the order, they send an `order_details` message to the user. When the user taps on **Review and Pay**, they will see details about the order and total amount to be paid.

3. When the user taps the **Continue** button, they are able to choose to pay natively on WhatsApp or any other UPI app.





Checkout with WhatsApp Pay:

![WhatsApp order details and Review and Pay screens, then completing checkout natively with WhatsApp Pay using UPI](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/571153290_847708537732068_1114245616221778284_n.gif?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=zG8OxmYATT8Q7kNvwHxCFQY&_nc_oc=AdpAa08FZWzPOFL3GH4uFyap6gGeA1XwRTfRAmKDvs2wo7rqfxSqDHtJQ2o4z_liCCA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQR_doG-yUj1ufUNuuqu6iEtPPGTiQO6ouPabBsb-sKDdw&oe=6B18D8E6)






Checkout on other UPI Apps:

![WhatsApp checkout opening the Choose payment method sheet and paying the order total on another UPI app](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/571162926_1314244496589753_2685997247719512396_n.gif?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=9ihoTGJjufEQ7kNvwHsSOVf&_nc_oc=AdqccHpxDeR_wPFg2lM9Cdwr4WB7Ddgx8R_JB78UA4iBe-O59R1NFqIZvaNGJwPnlkI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQTHPghvuT1xJfpnI0zfz_hSWGSu6UxdtdU-Crp1851Oqg&oe=6B18D134)

4. Once the payment has been confirmed by your payment gateway (PG) or payment service provider, the business can start processing the order.

5. Businesses can then send an `order_status` message to the consumer informing them about the status of the order. Each message will result in a message bubble (as shown below) that refers to the original order details message and also updates the status displayed on the order details page.


## Link your payment account

To receive payments on WhatsApp, you must add a _payment configuration_ to the corresponding Messaging account. A payment configuration allows you to link a payment gateway account to WhatsApp. Each payment configuration is associated with a _unique name_. As part of the `order_details` message, you can specify the payment configuration to use for a specific checkout. WhatsApp will then generate a checkout flow using the associated payment gateway account.

![Creating a payment configuration in WhatsApp Manager to link a payment gateway account, including Razorpay dashboard sign-in](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/571120266_771781145862776_2768065542923604342_n.gif?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=jt1oRaAWvk8Q7kNvwFY44jh&_nc_oc=AdqJgg7LHyoLPk6j2FWz42mPZphmTZzMc1IxYG_lK4E_JyMTnXRARB7Km_zM4OBa5_E&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQQw9zGc4JYtKOXV3QBlSThfcbrdECKBR5cGsM_GxIyjSQ&oe=6B18BA78)

After linking your payment partner account, you must integrate with the Payments APIs below. This will allow you to send an `order_details` message to customers with the payment configuration to receive payments.

### Steps to unlink payment configuration

![](https://scontent-lax3-1.xx.fbcdn.net/v/t15.5256-10/892298595_2316094579224681_1081210502463687507_n.avif?stp=dst-jpg_tt6&_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=b07905&_nc_ohc=nYSo9b8gVHIQ7kNvwFl7P4Q&_nc_oc=AdoVQxxgdhnL6-Pe_xJlr3lb0YtHur1XNGLBp3Uaw_iiFUVmfAoAGQ0YdQTFIeJlN74&_nc_zt=23&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQSefn8pxnHSlYNXD7z6yCP8fZCyUOYwqbIhY-eNGC_Bjw&oe=6B045EC7)

Note: Make sure no new order messages requesting payment from consumer are sent with the payment config you are trying to remove before you perform the unlink action.

## Integration steps

The steps outlined below assume that the business already knows what the user is interested in through earlier chat threads. The Payments API is a standalone API and hence can work with various messages such as [List Messages, Reply Buttons, and Single or Multi-Product Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api).

### Sequence diagram

The following sequence diagram demonstrates the typical integration flow for Payments API. The steps highlighted in green are the key integration steps.

![Sequence diagram of the Payments API flow between Buyer, WhatsApp, Business Service Provider, Seller, and payment gateway](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/571217223_783482261180609_2685234002113988131_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=N9NlbQ3G_j4Q7kNvwFklPkZ&_nc_oc=AdqsHomzFIYrNjhUEkkIb6fNQBxlWo_xov-vJRxN3FMvvQKoes2tfwCHTn07BDaw8qw&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQStXNVHquIcLsyZmvhtgABoDEEMWoRTxhjkh0VLR_JTdA&oe=6B18A853)

### Step 1: Send order details interactive message

To send an `order_details` message, businesses must assemble an interactive object of type `order_details` with the following components:

| Object | Description |
| --- | --- |
| `type`<br>object | **Required.**<br>Must be “order\_details”. |
| `header`<br>object | **Optional.**<br>Header content displayed on top of a message. If a header is not provided, the API uses an image of the first available product as the header |
| `body`<br>object | **Required.**<br>An object with the body of the message. The object contains the following field:<br>`text` string<br>- **Required** if `body` is present. The content of the message. Emojis and markdown are supported. Maximum length is 1024 characters |
| `footer`<br>object | **Optional.**<br>An object with the footer of the message. The object contains the following fields:<br>`text` string<br>- **Required** if `footer` is present. The footer content. Emojis, markdown, and links are supported. Maximum length is 60 characters |
| `action`<br>object | **Required.**<br>An action object you want the user to perform after reading the message. This action object contains the following fields:<br>`name` string<br>- **Required**. Must be “review\_and\_pay”<br>`parameters` object<br>- See [Parameters Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#paramobject) for information |

#### Parameters object

| Object | Description |
| --- | --- |
| `reference_id`<br>string | **Required.**<br>Unique identifier for the order or invoice provided by the business. It is case sensitive and cannot be an empty string and can only contain English letters, numbers, underscores, dashes, or dots, and should not exceed 35 characters.<br>The reference\_id must be unique for each order\_details message for a given business. If there is a need to send multiple order\_details messages for the same order, it is recommended to include a sequence number in the reference\_id (for example, “BM345A-12”) to ensure reference\_id uniqueness. |
| `type`<br>object | **Required.**<br>The type of goods being paid for in this order. Current supported options are `digital-goods` and `physical-goods`. |
| `beneficiaries`<br>array | **Required for shipped physical-goods.**<br>An array of beneficiaries for this order. A beneficiary is an intended recipient for shipping the physical goods in the order. It contains the following fields:<br>Note: Beneficiary information isn’t shown to users but is needed for legal and compliance reasons.<br>`name` string<br>- **Required.** Name of the individual or business receiving the physical goods. Cannot exceed 200 characters<br>`address_line1` string<br>- **Required.** Shipping address (Door/Tower Number, Street Name, and so on). Cannot exceed 100 characters<br>`address_line2` string<br>- **Optional.** Shipping address (Landmark, Area, and so on). Cannot exceed 100 characters<br>`city` string<br>- **Required.** Name of the city.<br>`state` string<br>- **Required.** Name of the state.<br>`country` string<br>- **Required.** Must be “India”.<br>`postal_code` string<br>- **Required.** 6-digit zipcode of shipping address. |
| `currency` | **Required.**<br>The currency for this order. Currently the only supported value is `INR`. |
| `total_amount`<br>object | **Required.**<br>The `total_amount` object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`.<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234.<br>`total_amount.value` must be equal to `order.subtotal.value` \+ `order.tax.value` \+ `order.shipping.value` \- `order.discount.value`.<br>UPI transactions are limited to ₹5,00,000. For higher amounts, set `enabled_payment_options` to `["web"]`. See [Restrict Available Payment Options](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#restrict-available-payment-options). |
| `payment_settings`<br>object | **Required.**<br>See [Payment Settings object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#paymentsettingsobject) for more information. |
| `order`<br>object | **Required.**<br>See [order object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#ordobject) for more information. |

#### Payment settings object

| Object | Description |
| --- | --- |
| `type`<br>string | **Required.**<br>Must be set to **“payment\_gateway”** |
| `payment_gateway`<br>object | **Required.**<br>An object that describes payment account information:<br>`type` string<br>- **Required.** Unique identifier for an item in the order. You must set this to **“billdesk”** or **“razorpay”** or **“payu”** or **zaakpay**, if you have linked your BillDesk, Razorpay, PayU, or Zaakpay payment gateway to accept payments<br>`configuration_name` string<br>- **Required.** The name of the pre-configured payment configuration to use for this order and must not exceed 60 characters. This value must match with a payment configuration set up on the Meta Business Suite.<br>When `configuration_name` is invalid, the customer will be unable to pay for their order. You should conduct extensive testing of this setup during the integration phase.<br>`billdesk/razorpay/payu/zaakpay` object<br>- **Optional.** For merchants/partners that want to use additional\_info1/7(for BillDesk), notes and receipt(for Razorpay) and UDF fields(for PayU) and extra1/2(for Zaakpay), they can now pass these values in Order Details message, and WhatsApp uses these to create transaction/order at respective PGs.<br>Please refer [Payment Gateway specific UDF object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#paymentsettingsudfobject) for more information. |

#### BillDesk, RazorPay, PayU, and Zaakpay fields

You can now pass `notes`, `receipt`, and `udf` fields in Order Details message and receive this data back in payment signals. Here you will take a look at how merchants can pass additional\_info for BillDesk, notes, and receipt fields for Razorpay, udf for PayU, and extra for Zaakpay PGs.

| Object | Description |
| --- | --- |
| `notes`<br>object | **Optional.**<br>- Only supported for Razorpay payment gateway<br>The object can be key value pairs with maximum 15 keys and each value limits to 256 characters. |
| `receipt`<br>String | **Optional.**<br>- Only supported for Razorpay payment gateway<br>Receipt number that corresponds to this order, set for your internal reference. Maximum length of 40 characters supported with minimum length greater than 0 characters. |
| `udf1-4`<br>String | **Optional.**<br>- Only supported for PayU payment gateway<br>User-defined fields (udf) are used to store any information corresponding to a particular order. Each UDF field has a maximum character limit of 255. |
| `extra1-2`<br>String | **Optional.**<br>- Only supported for Zaakpay payment gateway<br>User-defined fields (extra) are used to store any information corresponding to a particular order. Each extra field has a maximum character limit of 180. |
| `additional_info1-7`<br>String | **Optional.**<br>- Only supported for BillDesk payment gateway<br>User-defined fields (extra) are used to store any information corresponding to a particular order. Each extra field has a maximum character limit of 120. |

#### Order object

| Object | Description |
| --- | --- |
| `status`<br>string | **Required.**<br>Only supported value in the `order_details` message is `pending`.<br>In an `order_status` message, `status` can be: `pending`, `captured`, or `failed`. |
| `type`<br>string | **Optional.**<br>Only supported value is `quick_pay`. When this field is passed in, WhatsApp hides the “Review and Pay” button and only shows the “Pay Now” button in the order details bubble. |
| `items`<br>object | **Required.**<br>An object with the list of items for this order, containing the following fields:<br>`retailer_id` string<br>- **Optional.** Content ID for an item in the order from your catalog.<br>`name` string<br>- **Required.** The item’s name to be displayed to the user. Cannot exceed 60 characters<br>`image` object<br>- **Optional.** Custom image for the item to be displayed to the user. See [item image object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#item_image_object) for information<br>Using this image field will limit the items array to a maximum of 10 items and this cannot be used with `retailer_id` or `catalog_id`.<br>`amount` amount object with value and offset -- refer total amount field above<br>- **Required.** The price per item<br>`sale_amount` amount object<br>- **Optional.** The discounted price per item. This should be less than the original amount. If included, this field is used to calculate the subtotal amount.<br>`quantity` integer<br>- **Required.** The number of items in this order. This field must be an integer, not a decimal.<br>`country_of_origin` string<br>- **Required** if `catalog_id` is not present. The country of origin of the product<br>`importer_name` string<br>- **Required** if `catalog_id` is not present. Name of the importer company<br>`importer_adress` string<br>- **Required** if `catalog_id` is not present. Address of importer company |
| `subtotal`<br>object | **Required.**<br>The value **must be equal** to sum of `order.amount.value` \\* `order.amount.quantity`. Refer to `total_amount` description for explanation of `offset` and `value` fields<br>The following fields are part of the `subtotal` object:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234 |
| `tax`<br>object | **Required.**<br>The tax information for this order which contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters |
| `shipping`<br>object | **Optional.**<br>The shipping cost of the order. The object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters |
| `discount`<br>object | **Optional.**<br>The discount for the order. The object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters<br>`discount_program_name` string<br>- **Optional.** Text used for defining incentivised orders. If order is incentivised, the merchant needs to define this information. Max character limit is 60 characters |
| `catalog_id`<br>object | **Optional.**<br>Unique identifier of the Facebook catalog being used by the business.<br>If you do not provide this field, you must provide the following fields inside the items object: `country_of_origin`, `importer_name`, and `importer_address` |
| `expiration`<br>object | **Optional.**<br>Expiration for that order. Business must define the following fields inside this object:<br>`timestamp` string – UTC timestamp in seconds of time when order should expire. Minimum threshold is 300 seconds<br>`description` string – Text explanation for expiration. Max character limit is 120 characters |

#### Item image object

| Object | Description |
| --- | --- |
| `link`<br>string | **Required.**<br>A link to the image that will be shown to the user. Must be an `image/jpeg` or `image/png` and 8-bit, RGB, or RGBA. Follows same requirements as image in [media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#supported-media-types) |

The `parameters` value is a stringified JSON object.

By the end, the interactive object should look something like this for a BillDesk catalog-based integration:

```
{
  "interactive": {
    "type": "order_details",
    "header": {
      "type": "image",
      "image": {
        "link": "http(s)://the-url",
        "provider": {
          "name": "provider-name"
        }
      }
    },
    "body": {
      "text": "your-text-body-content"
    },
    "footer": {
      "text": "your-text-footer-content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "reference-id-value",
        "type": "digital-goods",
        "payment_settings": [\
          {\
            "type": "payment_gateway",\
            "payment_gateway": {\
              "type": "billdesk",\
              "configuration_name": "payment-config-id",\
              "billdesk": {\
                "additional_info1": "additional_info1-value",\
                "additional_info2": "additional_info2-value",\
                "additional_info3": "additional_info3-value",\
                "additional_info4": "additional_info4-value",\
                "additional_info5": "additional_info5-value",\
                "additional_info6": "additional_info6-value",\
                "additional_info7": "additional_info7-value"\
              }\
            }\
          }\
        ],
        "currency": "INR",
        "total_amount": {
          "value": 21000,
          "offset": 100
        },
        "order": {
          "status": "pending",
          "catalog_id": "the-catalog_id",
          "expiration": {
            "timestamp": "utc_timestamp_in_seconds",
            "description": "cancellation-explanation"
          },
          "items": [\
            {\
              "retailer_id": "1234567",\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              }\
            }\
          ],
          "subtotal": {
            "value": 20000,
            "offset": 100
          },
          "tax": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "shipping": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "discount": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text",
            "discount_program_name": "optional_text"
          }
        }
      }
    }
  }
}
```

The `parameters` value is a stringified JSON object.

By the end, the interactive object should look something like this for a RazorPay catalog-based integration:

```
{
  "interactive": {
    "type": "order_details",
    "header": {
      "type": "image",
      "image": {
        "link": "http(s)://the-url",
        "provider": {
          "name": "provider-name"
        }
      }
    },
    "body": {
      "text": "your-text-body-content"
    },
    "footer": {
      "text": "your-text-footer-content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "reference-id-value",
        "type": "digital-goods",
        "payment_settings": [\
          {\
            "type": "payment_gateway",\
            "payment_gateway": {\
              "type": "razorpay",\
              "configuration_name": "payment-config-id",\
              "razorpay": {\
                "receipt": "receipt-value",\
                "notes": {\
                  "key1": "value1"\
                }\
              }\
            }\
          }\
        ],
        "currency": "INR",
        "total_amount": {
          "value": 21000,
          "offset": 100
        },
        "order": {
          "status": "pending",
          "catalog_id": "the-catalog_id",
          "expiration": {
            "timestamp": "utc_timestamp_in_seconds",
            "description": "cancellation-explanation"
          },
          "items": [\
            {\
              "retailer_id": "1234567",\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              }\
            }\
          ],
          "subtotal": {
            "value": 20000,
            "offset": 100
          },
          "tax": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "shipping": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "discount": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text",
            "discount_program_name": "optional_text"
          }
        }
      }
    }
  }
}
```

The `parameters` value is a stringified JSON object.

For a PayU non-catalog based integration i.e. when catalog-id is not present, an example payload looks as follows:

```
{
  "interactive": {
    "type": "order_details",
    "header": {
      "type": "image",
      "image": {
        "link": "your-media-url-link"
      }
    },
    "body": {
      "text": "your-text-body-content"
    },
    "footer": {
      "text": "your-text-footer-content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "reference-id-value",
        "type": "digital-goods",
        "payment_settings": [\
          {\
            "type": "payment_gateway",\
            "payment_gateway": {\
              "type": "payu",\
              "configuration_name": "payment-config-id",\
              "payu": {\
                "udf1": "value1",\
                "udf2": "value2",\
                "udf3": "value3",\
                "udf4": "value4"\
              }\
            }\
          }\
        ],
        "currency": "INR",
        "total_amount": {
          "value": 21000,
          "offset": 100
        },
        "order": {
          "status": "pending",
          "expiration": {
            "timestamp": "utc_timestamp_in_seconds",
            "description": "cancellation-explanation"
          },
          "items": [\
            {\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              },\
              "country_of_origin": "country-of-origin",\
              "importer_name": "name-of-importer-business",\
              "importer_address": {\
                "address_line1": "B8/733 nand nagri",\
                "address_line2": "police station",\
                "city": "East Delhi",\
                "zone_code": "DL",\
                "postal_code": "110093",\
                "country_code": "IN"\
              }\
            },\
            {\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              },\
              "country_of_origin": "country-of-origin",\
              "importer_name": "name-of-importer-business",\
              "importer_address": {\
                "address_line1": "B8/733 nand nagri",\
                "address_line2": "police station",\
                "city": "East Delhi",\
                "zone_code": "DL",\
                "postal_code": "110093",\
                "country_code": "IN"\
              }\
            }\
          ],
          "subtotal": {
            "value": 20000,
            "offset": 100
          },
          "tax": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "shipping": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "discount": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text",
            "discount_program_name": "optional_text"
          }
        }
      }
    }
  }
}
```

For a Zaakpay non-catalog based integration i.e. when catalog-id is not present, an example payload looks as follows:

```
{
  "interactive": {
    "type": "order_details",
    "header": {
      "type": "image",
      "image": {
        "link": "your-media-url-link"
      }
    },
    "body": {
      "text": "your-text-body-content"
    },
    "footer": {
      "text": "your-text-footer-content"
    },
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "reference_id": "reference-id-value",
        "type": "digital-goods",
        "payment_settings": [\
          {\
            "type": "payment_gateway",\
            "payment_gateway": {\
              "type": "zaakpay",\
              "configuration_name": "payment-config-id",\
              "zaakpay": {\
                "extra1": "value1",\
                "extra2": "value2"\
              }\
            }\
          }\
        ],
        "currency": "INR",
        "total_amount": {
          "value": 21000,
          "offset": 100
        },
        "order": {
          "status": "pending",
          "expiration": {
            "timestamp": "utc_timestamp_in_seconds",
            "description": "cancellation-explanation"
          },
          "items": [\
            {\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              },\
              "country_of_origin": "country-of-origin",\
              "importer_name": "name-of-importer-business",\
              "importer_address": {\
                "address_line1": "B8/733 nand nagri",\
                "address_line2": "police station",\
                "city": "East Delhi",\
                "zone_code": "DL",\
                "postal_code": "110093",\
                "country_code": "IN"\
              }\
            },\
            {\
              "name": "Product name, for example bread",\
              "amount": {\
                "value": 10000,\
                "offset": 100\
              },\
              "quantity": 1,\
              "sale_amount": {\
                "value": 100,\
                "offset": 100\
              },\
              "country_of_origin": "country-of-origin",\
              "importer_name": "name-of-importer-business",\
              "importer_address": {\
                "address_line1": "B8/733 nand nagri",\
                "address_line2": "police station",\
                "city": "East Delhi",\
                "zone_code": "DL",\
                "postal_code": "110093",\
                "country_code": "IN"\
              }\
            }\
          ],
          "subtotal": {
            "value": 20000,
            "offset": 100
          },
          "tax": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "shipping": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text"
          },
          "discount": {
            "value": 1000,
            "offset": 100,
            "description": "optional_text",
            "discount_program_name": "optional_text"
          }
        }
      }
    }
  }
}
```

### Step 2: Add common message parameters

Once the interactive object is complete, append the other parameters that make a message: `recipient_type`, `to`, and `type`. Remember to set the `type` to `interactive`.

```
{
   "messaging_product": "whatsapp",
   "recipient_type": "individual",
   "to": "PHONE_NUMBER",
   "type": "interactive",
   "interactive": {
     // interactive object here
   }
 }
```

These are [parameters common to all message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#requests).

To send to a WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) instead of their phone number, replace `to` with `recipient`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

### Step 3: Make a POST call to messages endpoint

Make a POST call to the [`/[PHONE_NUMBER_ID]/messages`](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) endpoint with the `JSON` object you have assembled. If your message is sent successfully, you get the following response:

```
{
  "messaging_product": "whatsapp",
  "contacts": [ {\
      "input": "[PHONE_NUMBER_ID]",\
      "wa_id": "[PHONE_NUMBER_ID]"\
  } ],
  "messages": [ {\
      "id": "wamid.HBgLMTY1MDUwNzY1MjAVAgARGBI5QTNDQTVCM0Q0Q0Q2RTY3RTcA"\
  } ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

For all errors that can be returned and guidance on how to handle them, see [WhatsApp Cloud API, Error Codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes).

#### Product experience

The customer receives an `order_details` message similar to the one below (left). When they click on “Review and Pay”, it opens up the order details screen as shown below (middle). Customer can then pay for their order using “Continue” button that opens up a bottom sheet with the payment options (right).

![WhatsApp chat with Jasper's Market showing an order details bubble with total and a Review and pay button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/560571516_1339317914593526_2781071619819376161_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=o1gpKq__jw0Q7kNvwGSe465&_nc_oc=AdpFL96_4lSoIfDTYhCRIpDS2PPA5UsKPIPshC9rrTRJXnrbabQbh7EZKBl8IMuLia0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQQuDFGz307VvzfgU5HbjRAI_kXVu8bTk7lNRI5hXcSnzQ&oe=6B18A85C)

![Order details screen with pending status, item, subtotal, taxes, total, and a Continue button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/560071360_1339318024593515_5292229863238867668_n.jpg?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=GgxUIm_x934Q7kNvwFadpB1&_nc_oc=AdrvYV7LeTKUISmttI7T0-j5Lp5sNMKZEwYnX9b090txmIvJWGliRvPIz1eA-76OVVo&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQSY4zsVlUajWKhf_-BL74-PH9FJVbgC28ffz7aGCHL5-w&oe=6B18B76C)

![Choose payment method bottom sheet listing Pay on WhatsApp, Google Pay, PhonePe, Paytm, and other options](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/564832679_1339318067926844_5442920966964103492_n.jpg?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=CWyFDSvqZT8Q7kNvwGOX1Tm&_nc_oc=Adq2cnxDrlgcP31pdbWSyAeboyLaUq_CiX2sIPMTsaoQpvTESC4qCVb64kYhTTGB8Eo&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQRZl0TZdFsGkxfqlcKvJXUKXA7ex5Tg46DcaT94jDd-Sg&oe=6B18C43A)

### Step 4: Receive webhook about transaction status

Businesses receive updates via [messages webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages) when the status of the user-initiated transaction changes in a status of type “payment”. It contains the following fields:

| Object | Description |
| --- | --- |
| `id`<br>string | **Required.**<br>Webhook ID for the notification. |
| `recipient_id`<br>string | **Optional.**<br>WhatsApp ID of the customer. Omitted if the customer’s phone number is unavailable. Use `recipient_user_id` instead. |
| `recipient_user_id`<br>string | **Optional.**<br>Customer’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids). |
| `recipient_parent_user_id`<br>string | **Optional.**<br>Customer’s [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if parent BSUIDs are enabled. |
| `type`<br>string | **Required.**<br>For payment status update webhooks, type is “payment”. |
| `status`<br>string | **Required.**<br>`captured`/`pending`: `captured` \- when the payment is successfully completed, `pending` when the user attempted but yet to receive success transactions signal |
| `payment`<br>object | **Required.**<br>Contains the following field:<br>`reference_id` string<br>- Unique reference ID for the order sent in `order_details` message.<br>  <br>  <br>`amount` object<br>  <br>- Has value and offset fields corresponding to total amount that user has paid.<br>  <br>  <br>`currency` string<br>  <br>- currency is always INR.<br>  <br>  <br>`transaction` object<br>Transaction attempt for this payment. Transaction object contains the following fields:<br>  <br>- `id` string<br>**Required.** The alpha-numeric payment gateway order ID.<br>  <br>- `pg_transaction_id` string<br>**Optional.** The alpha-numeric payment gateway payment ID.<br>  <br>- `type` string<br>**Required.** The payment type for this transactions. Only, `billdesk`, `razorpay`, `payu`, or `zaakpay` are supported.<br>  <br>- `status` string<br>**Required.** The status of the transaction. Can be one of `pending` or `success` or `failed`.<br>  <br>- `created_timestamp` integer<br>**Required.** Time when transaction was created in epoch seconds.<br>  <br>- `updated_timestamp` integer<br>**Required.** Time when transaction was last updated in epoch seconds.<br>  <br>- `method` object ( **Optional.** the payment method information might not be available for failed payments)<br>- `type` string<br>**Required.** Describes the type of payment method used by consumer to pay for the order. Can be one of `upi` or `card` or `wallet` or `netbanking`.<br>  <br>- `error` object ( **Optional.** the payment error details might not be available for all payments attempts)<br>- `code` string<br>**Required.** Describes the payment failure reason that is generated by payment gateway and Meta returns this to partners.<br>- `reason` string<br>**Required.** Describes the payment failure reason in plain text that is generated by payment gateway and Meta returns this to partners.<br>  <br>  <br>`additional_info1-7` string **Optional.**<br>  <br>- Only sent for billdesk payment gateway when the value is sent in order details message. Each of the keys additional\_info1-4 has string values in them.<br>  <br>  <br>`notes` object **Optional.**<br>  <br>- Only sent for razorpay payment gateway when the value is sent in order details message. This contains key-value pair as passed in the Order Details message.<br>  <br>  <br>`receipt` string **Optional.**<br>  <br>- Only sent for razorpay payment gateway when the value is sent in order details message.<br>  <br>  <br>`udf1-4` string **Optional.**<br>  <br>- Only sent for payu payment gateway when the value is sent in order details message. Each of the keys udf1-4 has string values in them.<br>`extra1-2` string **Optional.**<br>- Only sent for zaakpay payment gateway when the value is sent in order details message. Each of the keys extra1-2 has string values in them.<br>  <br>  <br>`refunds` array **Optional.**<br>The list of refunds for this order. Each refund object contains the following fields:<br>- `id` string<br>**Required.** The alpha-numeric ID of the refund.<br>- `amount` object<br>**Required.** The total amount of the refund.<br>- `speed_processed` string<br>**Required.** Speed by which refund was processed. Can be one of `instant` or `normal`.<br>- `status` string<br>**Required.** The status of the refund. Can be one of `pending`, `success` or `failed`.<br>- `created_timestamp` integer<br>**Required.** Time when refund was created in epoch seconds.<br>- `updated_timestamp` integer<br>**Required.** Time when refund was last updated in epoch seconds. |
| `timestamp`<br>string | **Required.**<br>Timestamp for the webhook. |

Here is an example status webhook of type `payment`:

```
{
  "object": "whatsapp_business_account",
  "entry": [{\
    "id": "WHATSAPP-BUSINESS-ACCOUNT-ID",\
    "changes": [{\
      "value": {\
         "messaging_product": "whatsapp",\
         "metadata": {\
           "display_phone_number": "[PHONE_NUMBER]",\
           "phone_number_id": "[PHONE_NUMBER_ID]"\
         },\
         "contacts": [{...}],\
         "errors": [{...}],\
         "messages": [{...}],\
         "statuses": [{\
            "id": "gBGGFlB5YjhvAgnhuF1qIUvCo7A",\
            "recipient_id": "[PHONE_NUMBER]",\
            "recipient_user_id": "[BSUID]",\
            "type": "payment",\
            "status": "[TRANSACTION_STATUS]",\
            "payment": {\
               "reference_id": "[REFERENCE_ID]",\
               "amount": {\
                 "value": 21000,\
                 "offset": 100\
               },\
               "transaction": {\
                 "id": "[PG-ORDER-ID]",\
                 "pg_transaction_id": "[PG-PAYMENT-ID]",\
                 "type": "billdesk/razorpay/payu/zaakpay",\
                 "status": "success/failed",\
                 "created_timestamp": "CREATED_TIMESTAMP",\
                 "updated_timestamp": "UPDATED_TIMESTAMP",\
                 "method": {\
                   "type": "upi/card/netbanking/wallet"\
                 },\
                 "error": {\
                   "code": "pg-generated-error-code",\
                   "reason": "pg-generated-descriptive-reason"\
                 }\
               },\
               "currency": "INR",\
               "receipt": "receipt-value",\
               "notes": {\
                 "key1": "value1",\
                 "key2": "value2"\
               },\
               "udf1": "udf1-value",\
               "udf2": "udf2-value",\
               "udf3": "udf3-value",\
               "udf4": "udf4-value",\
               "additional_info1": "additional_info1-value",\
               "additional_info2": "additional_info2-value",\
               "additional_info3": "additional_info3-value",\
               "additional_info4": "additional_info4-value",\
               "additional_info5": "additional_info5-value",\
               "additional_info6": "additional_info6-value",\
               "additional_info7": "additional_info7-value",\
               "refunds": [{\
                 "id": "[REFUND-ID]",\
                 "amount": {\
                   "value": 100,\
                   "offset": 100\
                 },\
                 "speed_processed": "instant/normal",\
                 "status": "success",\
                 "created_timestamp": "CREATED_TIMESTAMP",\
                 "updated_timestamp": "UPDATED_TIMESTAMP"\
              }]\
            },\
            "timestamp": "notification_timestamp"\
         }]\
      },\
      "field": "messages"\
    }]\
  }]
}
```

For more information about other statuses, see [Messages Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages).

### Step 5: Confirm payment

After receiving the payment status webhook, or at any time, the business can look up the status of the payment for the order. To do that, businesses must make a GET call to the payments endpoint as shown here:

```
GET <PHONE_NUMBER_ID>/payments/<PAYMENT_CONFIGURATION>/<REFERENCE_ID>
```

where `payment_configuration` and `reference_id` are same as that sent in the `order_details` message.

Businesses should expect a response in the same HTTP session (not in a webhook notification) that contains the following fields:

| Field | Description |
| --- | --- |
| `reference_id`<br>string | **Required.**<br>The ID sent by the business in the `order_details` message |
| `status`<br>string | **Required.**<br>Status of the payment for the order. Can be one of `pending` or `captured`<br>Refer the table below for what these statuses mean. |
| `currency`<br>string | **Required.**<br>The currency for this payment. Currently the only supported value is `INR`. |
| `amount`<br>object | **Required.**<br>The amount for this payment. It contains the following fields:<br>`offset` integer<br>- **Required.** Must be 100.<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234. |
| `transactions`<br>array | **Optional.**<br>The list of transactions for this payment. This field is only present when at least one payment attempt has been made. If the payment status is `pending` and no payment attempt has occurred, this field will not be returned. Each transaction object contains the following fields:<br>`id` string<br>- **Required.** The alpha-numeric payment gateway order ID.<br>`pg_transaction_id` string<br>- **Required.** The alpha-numeric payment gateway payment ID.<br>`type` string<br>- **Required.** The payment type for this transactions. Only, `billdesk`, `razorpay`, `payu`, or `zaakpay` are supported.<br>`status` string<br>- **Required.** The status of the transaction. Can be one of `pending` or `success` or `failed`.<br>At most one transaction can have a `success` status.<br>`created_timestamp` integer<br>- **Required.** Time when transaction was created in epoch seconds.<br>`updated_timestamp` integer<br>- **Required.** Time when transaction was last updated in epoch seconds.<br>`method` object<br>**Optional.** the payment method information might not be available for failed payments<br>- `type` string<br>**Required.** Describes the type of payment method used by consumer to pay for the order. Can be one of `upi` or `card` or `wallet` or `netbanking`.<br>`error` object<br>**Optional.** the payment error details might not be available for all payments attempts<br>- `code` string<br>**Required.** Describes the payment failure reason that is generated by payment gateway and Meta returns this to partners.<br>- `reason` string<br>**Required.** Describes the payment failure reason in plain text that is generated by payment gateway and Meta returns this to partners.<br>`refunds` array<br>**Optional.** The list of refunds for this order. Each refund object contains the following fields:<br>- `id` string<br>**Required.** The alpha-numeric ID of the refund.<br>- `amount` object<br>**Required.** The total amount of the refund.<br>- `speed_processed` string<br>**Required.** Speed by which refund was processed. Can be one of `instant` or `normal`.<br>- `status` string<br>**Required.** The status of the refund. Can be one of `pending`, `success` or `failed`.<br>- `created_timestamp` integer<br>**Required.** Time when refund was created in epoch seconds.<br>- `updated_timestamp` integer<br>**Required.** Time when refund was last updated in epoch seconds. |
| `additional_info1-7`<br>string | **Optional.**<br>Supported for only BillDesk PG, this contains string values sent as part of Order Details message. |
| `receipt`<br>string | **Optional.**<br>Supported for only Razorpay PG, this contains the receipt-value sent as part of Order Details message. |
| `notes`<br>object | **Optional.**<br>Supported for only Razorpay PG, this contains the key-value pairs sent as part of Order Details message. |
| `udf1-4`<br>string | **Optional.**<br>Supported for only PayU PG, this contains string values sent as part of Order Details message. |
| `extra1-2`<br>string | **Optional.**<br>Supported for only Zaakpay PG, this contains string values sent as part of Order Details message. |

#### Payment status

| Status | Description |
| --- | --- |
| `pending` | The order has been created but payment has not yet been captured. This status covers two scenarios:<br>- **No payment attempt yet:** The `transactions` array will not be present in the response.<br>- **Payment attempted but failed:** The `transactions` array will contain one or more entries with `status` set to `failed`. |
| `captured` | The payment was successfully captured. The `transactions` array will contain an entry with `status` set to `success`. |

An example successful response looks like this:

```
{
  "payments": [{\
    "reference_id": "reference-id-value",\
    "status": "status-of-payment",\
    "currency": "INR",\
    "amount": {\
      "value": 21000,\
      "offset": 100\
    },\
    "transactions": [\
      {\
        "id": "[PG-ORDER-ID]",\
        "pg_transaction_id": "[PG-TXN-ID]",\
        "type": "billdesk/razorpay/payu/zaakpay",\
        "status": "success/failed",\
        "created_timestamp": "CREATED_TIMESTAMP",\
        "updated_timestamp": "UPDATED_TIMESTAMP",\
        "method": {\
           "type": "upi/card/netbanking/wallet"\
        },\
        "error": {\
           "code": "pg-generated-error-code",\
           "reason": "pg-generated-descriptive-reason"\
        },\
        "refunds": [\
          {\
            "id": "[REFUND-ID]",\
            "amount": {\
              "value": 100,\
              "offset": 100\
            },\
            "speed_processed": "instant/normal",\
            "status": "success",\
            "created_timestamp": "CREATED_TIMESTAMP",\
            "updated_timestamp": "UPDATED_TIMESATMP"\
          }\
        ]\
      }\
    ],\
    "receipt": "receipt-value",\
    "notes": {\
      "key1": "value1",\
      "key2": "value2"\
    },\
    "udf1": "udf1-value",\
    "udf2": "udf2-value",\
    "udf3": "udf3-value",\
    "udf4": "udf4-value",\
    "additional_info1": "additional_info1-value",\
    "additional_info2": "additional_info2-value",\
    "additional_info3": "additional_info3-value",\
    "additional_info4": "additional_info4-value",\
    "additional_info5": "additional_info5-value",\
    "additional_info6": "additional_info6-value",\
    "additional_info7": "additional_info7-value"\
  }]
}
```

Shown here is an example for a generic error:

```
{
  "errors": [{\
    "code": 500,\
    "title": "Generic error",\
    "details": "System error. Please try again."\
  }]
}
```

#### Response by payment stage

The response payload varies depending on the payment stage. Below are examples for each stage.

**No payment attempted** — The user has not yet attempted payment. Only order-level fields are returned; the `transactions` array is not present.

```
{
  "payments": [\
    {\
      "reference_id": "<your_reference_id>",\
      "status": "pending",\
      "amount": {\
        "offset": 100,\
        "value": 1000\
      },\
      "currency": "INR"\
    }\
  ]
}
```

**Payment successful** — The user completed payment and the payment gateway confirmed capture. The `transactions` array contains the successful transaction with payment method details.

```
{
  "payments": [\
    {\
      "reference_id": "<your_reference_id>",\
      "status": "captured",\
      "amount": {\
        "offset": 100,\
        "value": 1000\
      },\
      "currency": "INR",\
      "transactions": [\
        {\
          "id": "<order_id>",\
          "pg_transaction_id": "<payment_id>",\
          "type": "razorpay",\
          "status": "success",\
          "created_timestamp": 1772129215,\
          "updated_timestamp": 1772129215,\
          "amount": {\
            "offset": 100,\
            "value": 1000\
          },\
          "order_amount": {\
            "offset": 100,\
            "value": 1000\
          },\
          "currency": "INR",\
          "method": {\
            "type": "upi"\
          }\
        }\
      ]\
    }\
  ]
}
```

**Payment failed** — The user attempted payment but it failed. The overall payment status remains `pending` (the order is still awaiting successful payment), but the `transactions` array contains the failed attempt with error details.

```
{
  "payments": [\
    {\
      "reference_id": "<your_reference_id>",\
      "status": "pending",\
      "amount": {\
        "offset": 100,\
        "value": 1000\
      },\
      "currency": "INR",\
      "transactions": [\
        {\
          "id": "<order_id>",\
          "pg_transaction_id": "<payment_id>",\
          "type": "razorpay",\
          "status": "failed",\
          "created_timestamp": 1772129329,\
          "updated_timestamp": 1772129329,\
          "amount": {\
            "offset": 100,\
            "value": 1000\
          },\
          "order_amount": {\
            "offset": 100,\
            "value": 1000\
          },\
          "currency": "INR",\
          "method": {\
            "type": "upi"\
          },\
          "error": {\
            "code": "BAD_REQUEST_ERROR",\
            "reason": "incorrect_pin"\
          }\
        }\
      ]\
    }\
  ]
}
```

### Step 6: Update order status

Businesses _must_ send updates to their order using the `order_status` message instead of text messages since the latest status of an order displayed on the order details page is only based on `order_status` messages.

To notify the customer with updates to an order, you can send an `interactive` message of type `order_status` as shown below.

```
{
  "recipient_type": "individual",
  "to": "whatsapp-id",
  "type": "interactive",
  "interactive": {
    "type": "order_status",
    "body": {
      "text": "your-text-body-content"
    },
    "action": {
      "name": "review_order",
      "parameters": {
        "reference_id": "reference-id-value",
        "order": {
          "status": "processing | partially_shipped | shipped | completed | canceled",
          "description": "optional-text"
        }
      }
    }
  }
}
```

The following table describes the fields in the `order_status` interactive message:

| Object | Description |
| --- | --- |
| `type`<br>string | **Required.**<br>Must be “order\_status” |
| `body`<br>object | **Required.**<br>An object with the body of the message. The object contains the following field:<br>`text` string<br>- **Required** if `body` is present. The content of the message. Emojis and markdown are supported. Maximum length is 1024 characters. |
| `footer`<br>object | **Optional.**<br>An object with the footer of the message. The object contains the following field:<br>`text` string<br>- **Required** if `footer` is present. The footer content. Emojis, markdown, and links are supported. Maximum length is 60 characters. |
| `action`<br>object | **Required.**<br>An action object you want the user to perform after reading the message. This action object contains the following fields:<br>`name` string<br>- **Required**. Must be “review\_order”.<br>`parameters` object<br>- See [Parameters Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#paramobject-orderstatus) for information. |

#### Parameters object

The `parameters` object contains the following fields:

| Value | Description |
| --- | --- |
| `reference_id`<br>string | **Required.**<br>The ID sent by the business in the `order_details` message. |
| `order`<br>object | **Required.**<br>This object contains the following fields:<br>`status` string<br>- **Required.** The new order `status`. Must be one of `processing`, `partially_shipped`, `shipped`, `completed`, `canceled`.<br>`description` string<br>- **Optional.** Text for sharing status related information in `order_details`. Could be useful while sending cancellation. Max character limit is 120 characters. |

`order_status` message introduces two new errors that are summarized below.

| Error Code | Description |
| --- | --- |
| `2046` \- Invalid status transition | The order status transition is not allowed. |
| `2047` \- Cannot cancel order | Cannot cancel the order since the user has already paid for it. |

#### Product experience

Customers receive each `order_status` update as a separate message in their chat thread, that references their original `order_details` message as shown below (left). The order details page always displays the latest valid status communicated to the customer using the `order_status` message as shown below (right).

![WhatsApp chat thread showing a completed payment bubble and an Order complete status message from the business](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/562339381_1339318407926810_4795669147224444480_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=YY03wQReUg4Q7kNvwHnqtUd&_nc_oc=AdpfQGHeM1QzoN_NkJUNxqh1JQTStbRYTnjXZp5VXYs2SMm3IOSHzPi8yxlrsmZNzTA&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQScmhwO6rHngMrK5TeiXTEgx3cOl5nEHvK9BkwPd4U1Zg&oe=6B18BB49)

![Order details screen showing Order completed status with payment details and a Help row](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/560623753_1339318321260152_7892260061446227056_n.jpg?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=UBaYqr-_yuEQ7kNvwFw-NsB&_nc_oc=AdqTrSQtxLhcHMMumt4aoVHqCXL0OzEQVwHRB3e55V44vD_KZbnSMxqkNs_iNVuZ_uI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQSpy3JwMFB-esQ8s3pKrMEzx1ddv9jzHUtGdtXECI5CMA&oe=6B18B6FF)

#### Supported order status and transitions

Currently the following order status values are supported:

| Value | Description |
| --- | --- |
| `pending` | User has not successfully paid yet |
| `processing` | User payment authorized, merchant/partner is fulfilling the order, performing service, and so on. |
| `partially-shipped` | A portion of the products in the order have been shipped by the merchant |
| `shipped` | All the products in the order have been shipped by the merchant |
| `completed` | The order is completed and no further action is expected from the user or the partner/merchant |
| `canceled` | The partner/merchant would like to cancel the `order_details` message for the order/invoice. The status update will fail if there is already a `successful` or `pending` payment for this `order_details` message |

Order status transitions are restricted for consistency of consumer experience. Allowed status transitions are summarized below:

- Initial status of an order is always `pending`, which is sent in `order_details` message.
- `canceled` and `completed` are terminal status and cannot be updated to any other status.
- `pending` can transition to any of the other statuses including `processing`, `shipped`, `partially-shipped`.
- `processing`, `shipped` and `partially-shipped` are equivalent statuses and can transition between one another or to one of the terminal statuses.

![Order status transition diagram: pending to processing, shipped, or partially-shipped, then to completed or canceled](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/564186195_1339318097926841_2291536531212610046_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=DkiORHaXbjoQ7kNvwFEgrKS&_nc_oc=AdrfWpIiU0qh9UxgkUQyL1w5_CxQVQNF1DfzTBuo9OGmDbfLN_V2V9yqsRmu92A5FJU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=WEdcHvfTHhQaCko2RPQ_Jg&_nc_ss=7b289&oh=00_AQQltMQob1wpCk_r8QUGT7SWqDTfbD2_Ta7etkSCBOTZRg&oe=6B18D06D)

Upon sending an `order_status` message with an invalid transition, you will receive an error webhook with the error code `2046` and message “New order status was not correctly transitioned.”

#### Canceling an order

An order can be `canceled` by sending an `order_status` message with the status `canceled`. The customer cannot pay for an order that is canceled. The customer receives an `order_status` message and order details page is updated to show that the order is canceled and the “Continue” button removed. The _optional_ text shown below “Order canceled” on the order details page can be specified using the `description` field in the `order_status` message.

An order can be canceled only if the user has not already paid for the order. If the user has paid and you send an `order_status` message with `canceled` status, you will receive an error webhook with error code `2047` and message “Could not change order status to ‘canceled’”.

### Step 7: Reconcile payments

WhatsApp does not support payment reconciliations. Businesses should use their payment gateway account to reconcile the payments using the `reference_id` provided in the `order_details` messages and the `id` of the transactions returned as part of the payment lookup query.

### Step 8: Refunds

Business can initiate a refund for an order. To do that, businesses must make a POST call to the `/[PHONE_NUMBER_ID]/payments_refund` endpoint with the following `JSON` object:

```
{
  "reference_id": "reference-id-value",
  "speed": "normal",
  "payment_config_id": "payment-config-id",
  "amount": {
    "currency": "INR",
    "value": "100",
    "offset": "100"
  }
}
```

The following table describes the fields in the refunds endpoint request object:

| Field | Description |
| --- | --- |
| `reference_id`<br>string | **Required.**<br>Unique reference ID for the order sent in `order_details` message. |
| `speed`<br>string | **Optional.**<br>Speed by which refund should be processed. Can be one of `instant` or `normal`. |
| `payment_config_id`<br>string | **Required.**<br>Payment configuration for the order sent in `order_details` message. |
| `amount`<br>object | **Required.**<br>The `amount` object contains the following fields:<br>`offset` string<br>- **Required.** Must be `100` for `INR`.<br>`value` string<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234.<br>`currency` string<br>- **Required.** The currency for this refund. Currently the only supported value is INR. |

Businesses should expect a response in the same HTTP session (not in a webhook notification) that contains the following fields:

| Field | Description |
| --- | --- |
| `id`<br>string | **Required.**<br>A unique ID representing the initiated refund. |
| `status`<br>string | **Required.**<br>Status of the refund. Can be one of `pending`, `failed` or `completed` |
| `speed_processed`<br>string | **Required.**<br>Speed by which refund was processed. Can be one of `instant` or `normal`. PGs are the ultimate arbitrator of which speed mode refund goes through. This might NOT always match what was included in the request parameters. |

An example successful response looks like this:

```
{
  "id": "refund-id",
  "status": "pending",
  "speed_processed": "normal"
}
```

## Merchant preferred UPI payment method

Now merchants can specify up to one UPI Payment app to show up in checkout flow. Merchant preferred payment app will be shown on top of the list of available UPI apps in the “Choose payment method” screen. To enable this capability, partners must specify the external app-id in the Order Details or order-invoice message.

Note: This feature is available on consumer apps on and above version: 2.24.21.0

### Updates to order details payload

```
{
  "messaging_product": "whatsapp",
  "interactive": {
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "payment_settings": [\
           {\
             "type": "payment_gateway",\
             "payment_gateway": {\
               "preferred_payment_methods": [\
                 {\
                   "method": "Application-ID"\
                 }\
               ]\
             }\
           }\
\
        ],
      "order": ..
      }
    }
  }
}
```

### List of supported apps:

| UPI Application | Application ID to be passed in Order Details payload |
| --- | --- |
| Google Pay | gpay |
| PhonePe | phonepe |
| PayTm | paytm |
| BHIM | bhim |
| Amazon Pay | amazonpay |
| CRED | cred |
| Mobikwik | mobikwik |

## Restrict available payment options

Merchants can specify which payment options to show in checkout flow between UPI and Web options. This will allow merchants to enable only UPI or credit card(any PG available option) to accept payments for invoices.

UPI transactions are limited to ₹5,00,000. For higher amounts, set `enabled_payment_options` to `["web"]` to use your payment gateway’s web checkout. Payments with UPI enabled above this limit will fail.

Note: This feature is available on consumer apps on and above version: 2.24.22.4

### Updates to order details payload

```
{
  "messaging_product": "whatsapp",
  "interactive": {
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "payment_settings": [\
           {\
             "type": "payment_gateway",\
             "payment_gateway": {\
                "enabled_payment_options": ["upi"/"web"]\
             }\
           }\
        ],
      "order": ...
      }
    }
  }
}
```

### List of payment options

| Enabled Option | Experience in checkout flow |
| --- | --- |
| upi | Only UPI apps are shown in checkout flow. |
| web | Payment gateway webpage is loaded and merchant payment gateway account configured payment options will be shown in the checkout flow. |

Some Payment Gateways allow customization of payment options that are shown in payment link or web based checkout flow. Please contact Payment Gateway to restricting payment options in payment link or web page.

## Third party validation with Razorpay and PayU payment gateways

TPV is now supported for RazorPay and PayU merchants, allowing merchants to specify the consumer accounts from which orders needs to be paid. Since, the consumer bank account information is sensitive, please work with Payment Gateways to procure public encryption key and pass the encryption information as part of Order details message.

To use this feature which is in alpha testing, please reach out to Meta payments team - whatsappindia-bizpayments-support@meta.com

### Updates to order details payload to support TPV for Razorpay merchants

```
{
  "messaging_product": "whatsapp",
  "interactive": {
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "payment_settings": [\
          {\
            "type": "razorpay",\
            "razorpay": {\
              "encrypted_payment_gateway_data": "encrypted-data"\
            }\
          }\
        ],
        "order": {}
      }
    }
  }
}
```

The raw value before encryption should look something like the following:

```
{
  "bank_account": {
    "account_number": "account-no",
    "name": "consumer-cbs-name",
    "ifsc": "ifsc-code"
  }
}
```

### Updates to order details payload to support TPV for PayU merchants

```
{
  "messaging_product": "whatsapp",
  "interactive": {
    "action": {
      "name": "review_and_pay",
      "parameters": {
        "payment_settings": [\
          {\
            "type": "payu",\
            "payu": {\
              "encrypted_payment_gateway_data": "encrypted-data"\
            }\
          }\
        ],
        "order": {}
      }
    }
  }
}
```

The raw value before encryption should look like the following:

```
{
  "beneficiaryDetail" : {
    "beneficiaryAccountNumber" : "account_number1|account_number2",
    "ifscCode" : "ifsc1|ifsc2"
  }
}
```

Note please closely work with Meta and Payment Gateway teams(RazorPay or PayU) to unlock this feature as this is still in alpha testing phase.

## Security considerations

Businesses should comply with local security and regulatory requirements in India. They should not rely solely on the status of the transaction provided in the webhook and must use payment lookup API to retrieve the statuses directly from WhatsApp. Businesses must always sanitize/validate the data in the API responses or webhooks to protect against SSRF attacks.

## Checklist for integrated merchants

- Ensure that an `order_status` message is sent to the consumer informing them about updates to an order after receiving transaction updates for an order.

- Ensure the merchant is verified and WhatsApp account contact is marked with a verified check.

- Verify the business portfolio is mapped to appropriate merchant initiated messaging tier(1k, 10k, and 100k per day)

- Merchant should list the customer support information in the profile screen in case consumer wants to report any issues.

- Migrate to “payment\_settings” in place of “payment\_type” and “payment\_configuration”. This is the recommended way, and gives access to features likes “notes” and “udf” fields. For an example, [view the payloads above](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg/#step-1).


Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *