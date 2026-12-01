<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent -->
WhatsApp Business Platform

Was this helpful?

# Receive UPI Payments Through WhatsApp

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent.md)

This is NOT the recommended UPI Intent integration. [Migrate to dynamic VPA](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent/dynamic-vpa). With dynamic VPA, you can rotate VPAs on UPI intents without requiring any configuration changes on your end - simplifying integration and ongoing maintenance.

Your business can enable customers to pay for their orders using all the UPI Apps installed on their devices via WhatsApp. Businesses can send customers invoice(`order_details`) messages, then get notified about payment status updates via webhook notifications from payment gateway.

## Overview

Currently, customers browse business catalogs, add products to cart, and send orders in with the set of commerce messaging solutions, which includes [Single Product Message, Multi Product Message, and Product Detail Page](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products).

With the WhatsApp Payments API, businesses can send customers a bill so the customer can complete their order with all the UPI Apps.

## How it works

The business must send an `order_details` message for the consumer to initiate payment. This type of message is a new type of interactive message, which always contains the same 4 main components: **header**, **body**, **footer**, and **action**. Inside the **action** component, the business includes all the information needed for the customer to complete their payment.

Each `order_details` message contains a unique `reference_id` provided by the business, and that unique number is used throughout the flow to track the order. This `reference_id` is fetched from UPI intent link( **tr** value from the UPI payment intent) generated for a business order from payment gateway.

Once the message is sent, the business waits for payment or transaction status updates directly from payment gateway. Upon receiving payment signal for an order, Business should relay this payment signal to consumer through interactive order status(`order_status`) message.

Updating user about the payment signal is important as this message updates the order details message and order details view for the consumer reflecting the order confirmation from merchant. This is shown with an example in subsequent sections.

## Purchase flow in app

In the WhatsApp customer app, the purchase flow has the following steps:

1. Customer sends an order with selected products to the business or Business identifies the products that the customer has shown interest to purchase.

2. After receiving the order/identifying the product, if a merchant accepts payment methods other than UPI, such as credit cards and payment wallets, then merchant will send a message to the user to get their preferred payment method for the order.



![WhatsApp chat with 'Pay with UPI' and 'Other Payment Option' reply buttons at checkout](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/560448024_1339318301260154_7696319174732839335_n.jpg?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=GOd0Dh-JIAYQ7kNvwHI5_cp&_nc_oc=Adp_pA7hJGJmOfFIZfMD2Uuo40k9Ddmld6pFQGX-XdMnB0_Pt7B4wRW1EvvHrb2ud2A&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQQwLXDrMIS6pB40TUQv6Oex6OazW6f2s4G-_KhjaZespg&oe=6B18D768)

3. When consumers want to pay using UPI payment method, then merchants should retrieve the UPI payment intent by calling payment gateway. Merchant needs to use UPI intent to construct order details messages and send it to the consumer.



![WhatsApp order details bubble for an electricity bill with Review and pay and Pay now buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561656044_1339317951260189_5557721601792790508_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=nY9CvWET-0QQ7kNvwHEqK3R&_nc_oc=Adob4OUbmdAKoVcVda4KqtvkCjy67tI2AgqGt9xM0f9YPh6ilruy1b17KHIh7_oM6jw&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQS3Kq5yxyz6F7S1tx31XdsxcJNX0cagM-VOwY4XS7nPag&oe=6B18BA01)![Order details screen showing pending electricity bill with discount and Continue button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/560512409_1339317934593524_639475970323241623_n.jpg?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=v_i4wBrUcgsQ7kNvwErFMcC&_nc_oc=Adq3DAwHWzuRKl4uIq19rooegqM2rwcbnd1rgTjcyEEvelN9IFizMNcG1fz4x5y-W8c&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQQZJnfpt2Pb2RWOqYgjfrp4Z0caMANqj0glJ5H7PvdXog&oe=6B18AC8D)

4. When the consumer taps the Pay now/continue button, they will be given the option to choose UPI payment Apps - WhatsApp or any other UPI payments apps. Consumers may choose any UPI option to pay for the order.



![Confirm payment sheet showing payee VPA, bank account and Send payment button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/565098139_1339318224593495_6825114181877692125_n.jpg?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=2cIUSCIXN_kQ7kNvwFmmdPD&_nc_oc=AdoOTejtGk_lNSMLAltqosDc5UMmmdMOMaJVpNT_RlCEZhuW4WyMLBuWPnmVUKKajqU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQQiQBic2iGeLBnQsJZOIZGr3iP7N3DVm4ZfJfTup1hZIQ&oe=6B18AAED)![Choose payment method screen listing bank account plus Google Pay, PhonePe, and other UPI apps](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/561624481_1339317921260192_2024095528920144172_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Km5oPRrC5sIQ7kNvwFjWGOw&_nc_oc=AdoSehz3CoDmvFWHtUHvx7B2VqUziM7cyoh4MwQu4NmCPCra8PGD3DYmEDz8iSYe8LU&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQRAWecW0kvkqn8qI8NnM_Pt559VlLtIDUvmqSHIdsQFcg&oe=6B18D0EA)

5. Consumer pays for the order and the payment method is saved for the future and automatically selected for the next payment transaction. Also, one quick note is the order details screen order-status will continue to show “Order pending” until merchant sends order status interactive message.



![Order details screen with a Payment details row added below the pending order items](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/566231819_1339318157926835_1506879346444592490_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=eLtv7vEaDLMQ7kNvwF7VZrU&_nc_oc=AdrrRpHHEFgJe1NhHzWe1edeCNwJBRAAs7RdF3WyndxFy00LTdU4nmIblhyOkeYbXKM&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQT4fPjqk4t-weR-dScKCVvOLFgiZbQZaS7kssFnny4xhw&oe=6B18B301)![WhatsApp chat showing a completed UPI payment receipt of 10 rupees sent to the business](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561256871_1339318141260170_8139516040489296125_n.jpg?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=6del-G-YOBAQ7kNvwGahM5w&_nc_oc=Ado3YM3zLzPZE_klr9y-MgGRe89ESjThSEVXt0GMWhFRpfDRw-eFHfJam-tr__UKUME&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQT2Vt1WKOuf5xALd8LBZ6NfGsaB6tNtrhXY8w7WXqhMjQ&oe=6B18A4E5)

6. Once the payment is complete, the business receives a notification from payment gateway and the merchant needs to send order status updates to the consumer client notifying consumers about the progress to the order, this will update the order details message CTAs and order details screen - order status description.



![Chat showing order status message confirming the bill was paid with receipt number GOR1234](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561598657_1339318297926821_8076170086676362480_n.jpg?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=z_kgKxXYzpYQ7kNvwHr0p5f&_nc_oc=AdoT8xLpj2tJ93JWtWXALvU2X0BndI5ShZeU_NUuk02CoSEVJjNjRV2IBUjJ7KL0GF8&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQSiS1OfqSTpoYufF5iNR9NGazH2mf3JdcXuZoQGeRowLQ&oe=6B18D8A0)![Chat showing order bubble, completed payment receipt and a follow-up order status update](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561240350_1339318304593487_8250251904722624137_n.jpg?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Fx4GlkuhHacQ7kNvwG1JJdS&_nc_oc=AdqRQQf9iUFLW1az5-0ihkIg3kUqwI4w1gY8P0GT_PKho5vYKeeAoaOQ5s13rDFMvDo&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQT6WKRr-6_4Whrt5m0dFqdHC7V4CAJy4Tpdw-c8rDW7vQ&oe=6B18B3B3)![Order summary screen with 'Order completed' status badge and payment details](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561088360_1339318144593503_6410973170221153078_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=gFnAD87xAkMQ7kNvwFl3MGW&_nc_oc=AdqiLRb8lWfPsEYh9Ui0HcMCElNpRYoC-jDm-gaHbASrQJO30b-dDPncEcvKtb78roc&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQRhsGR5u3K9yaMhIzBm-IPhEpoaa-hLao1fLE-dJyNIvg&oe=6B18B9E2)


## Before you start

To receive UPI payments on WhatsApp merchants have to set up their VPA on Meta Business Suite using the direct payment methods option.

Each configuration must have a unique name, merchant categorization code (mcc), purpose code, and VPA handles as shown below. A business can have multiple payment configurations, but for each order merchant must specify a specific configuration to be used for payment. See `payment_configuration` field in `order_details` message.

```
[\
  {\
    "name": "unique name 1",\
    "merchantVpa": "handle_1@paytm",\
    "merchantMcc": "merchant categorization code",\
    "merchantPurposeCode": "purpose code"\
  },\
  {\
    "name": "unique name 2",\
    "merchantVpa": "handle_2@paytm",\
    "merchantMcc": "merchant categorization code",\
    "merchantPurposeCode": "purpose code"\
  }\
]
```

`name` for each payment type must be unique. `name` will be used to reference the specific configurations for each payment type. If WA is unable to find a payment configuration name, the user will not be able to make the payment upon receiving the `order_details` message. `mcc` refers to a [merchant categorization code⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fen.wikipedia.org%2Fwiki%2FMerchant_category_code&h=AUA3hJcbYL7Vb05eKZc4ByYaahk2qBQraQ-5IbM05SZDe37qF0ek6DCJowBZYpWkCC7GEz5s3Eh9-Hm6MZUtQcRV_Ag2kNdEZkQ-8n5UMbOMpfHrZRpbWn5DnfnU8OiQ4Wvv1GlVz4kCpw) for the items in the order. `upi_pc` refers to the purpose of the transaction. Some sample codes are below:

| Code | Title |
| --- | --- |
| 00 | Default |
| 01 | SEMI |
| 02 | AMC |
| 03 | Travel |
| 04 | Hospitality |
| 05 | Hospital |
| 06 | Telecom |
| 07 | Insurance |
| 08 | Education |
| 09 | Gifting |
| 10 | Others |

If merchant/partner is not sure of the MCC and purpose code, then they may contact payment gateway to get this information as payment gateway sets up these values based on the type of business while generating business VPAs.

## Manage your payment methods (beta feature)

Self-service Payment Configuration allows you to add multiple payment configurations to your WhatsApp Manager profile. Each payment configuration will have its own UPI handle(VPA), MCC, and purpose code (for physical goods) so that merchants can accept payments for different categories with different UPI accounts. After setup, merchant can send invoice(`order_details`) messages to users with the corresponding payment configuration to collect payments.

### Pre-requisites

Manage Payment Methods feature is in Beta, so please contact Business Engineering team to allow merchants/partners access the page in Meta Business Suite portal.

### Steps to link payment configuration for a business service provider

You can create a payment configuration for a Messaging account using the ‘Payment configurations’ page and under ‘India’ in [WhatsApp Business Manager⁠](https://business.facebook.com/wa/manage/home).

![](https://scontent-lax7-1.xx.fbcdn.net/v/t15.5256-10/628450700_1598198151520937_6383566018524563962_n.jpg?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=b07905&_nc_ohc=YzWD5-CpFr8Q7kNvwEHUAn4&_nc_oc=AdrHG7UhUePtsAyCjPSZKDCZIO8CYiNanrRc7saFYz45hVgeU9m6WI-dC1e1aNWSbuM&_nc_zt=23&_nc_ht=scontent-lax7-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQQb-2pw4kBpzJ6jEtr7CDPiGQUEZe1SJlO4f_Q-ToyQ6Q&oe=6B0435C5)

After linking your payment configuration, you must integrate with the Payments APIs below. This will allow you to send an `order_details` message to customers with the payment configuration to receive payments.

### Steps to unlink payment configuration

![](https://scontent-lax3-2.xx.fbcdn.net/v/t15.5256-10/892960824_1149807590723272_2265134343331746766_n.avif?stp=dst-jpg_tt6&_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=b07905&_nc_ohc=GKP95E4hJMUQ7kNvwHs9i89&_nc_oc=Adqh6q4wgr7F-14deXv2n-SC0kzbHnknJJXaff9Lc6FiiQUT-XBHSiEpnQwcDdNsxYw&_nc_zt=23&_nc_ht=scontent-lax3-2.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQR9eMnAoiowsz0TO_wvJYx54TSE2wNDymDY60G6ud7lrQ&oe=6B044353)

Note: Make sure no new order messages requesting payment from consumer are sent with the payment config you are trying to remove before you perform the unlink action.

## Integration steps

The steps outlined below assume that the business is about to send order details message to consumer client.

The following sequence diagram demonstrates the typical integration flow for WA Payments API:
![Sequence diagram of WhatsApp Payments API flow between User, WhatsApp, Business, and payment gateway](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/565726178_1339318457926805_1081112689465053218_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=biMLF6i2QTcQ7kNvwHueEaC&_nc_oc=AdpUIJGXob5rrGi-gZsvwu5zr-GTjWTf_NJnHRtA_jPkt8tH6SN2AxIg5_yo_YXOKa4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQSE6BQb2ACp21ZQjcYdw2rEXF8WIn_OBr6RZJWUvgoaGQ&oe=6B18AFBF)

### Step 1: Get UPI intent from payment gateway

Once the consumer has expressed their interest to purchase an item using UPI payment method. Merchant needs to call payment gateway to create a UPI intent, the following is the sample UPI intent link:

```
upi://pay?pa=cfsukoonaa@yesbank&pn=Sukoon&tr=877376394&
  am=10.00&cu=INR&mode=00&purpose=00&mc=5399&tn=877376394
```

Merchant needs to parse the `tr` value from the above URI and use this as the reference id in invoice(`order_details`) interactive message.

### Step 2: Assemble the interactive object

To send an `order_details` message, businesses must assemble an [interactive object](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) of type `order_details` with the following components:

| Object | Description |
| --- | --- |
| `type`<br>object | **Required.**<br>Must be “order\_details”. |
| `header`<br>object | **Optional.**<br>Header content displayed on top of a message. If a header is not provided, the API uses an image of the first available product as the header |
| `body`<br>object | **Required.**<br>An object with the body of the message. The object contains the following field:<br>`text` string<br>- **Required** if `body` is present. The content of the message. Emojis and markdown are supported. Maximum length is 1024 characters |
| `footer`<br>object | **Optional.**<br>An object with the footer of the message. The object contains the following fields:<br>`text` string<br>- **Required** if `footer` is present. The footer content. Emojis, markdown, and links are supported. Maximum length is 60 characters |
| `action`<br>object | **Required.**<br>An action object you want the user to perform after reading the message. This action object contains the following fields:<br>`name` string<br>- **Required**. Must be “review\_and\_pay”<br>`parameters` object<br>- See [Parameters Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent/#paramobject) for information |

#### Parameters object

| Object | Description |
| --- | --- |
| `reference_id`<br>string | **Required.**<br>Unique identifier for the order or invoice provided by the business. This cannot be an empty string and can only contain English letters, numbers, underscores, dashes, or dots, and should not exceed 35 characters.<br>The `reference_id` must be unique for each `order_details` message for the same business. If the partner would like to send multiple order\_details messages for the same order, invoice, and so on, it is recommended to include a sequence number in the `reference_id` (for example, <order-or-invoice-id>-<sequence-number>) to ensure `reference_id` uniqueness. |
| `type`<br>object | **Required.**<br>The type of goods being paid for in this order. Current supported options are `digital-goods` and `physical-goods` |
| `beneficiaries`<br>array | **Required for shipped physical-goods.**<br>An array of beneficiaries for this order. A beneficiary is an intended recipient for shipping the physical goods in the order. It contains the following fields:<br>Beneficiary information isn’t shown to users but is needed for legal and compliance reasons.<br>`name` string<br>- **Required.** Name of the individual or business receiving the physical goods. Cannot exceed 200 characters<br>`address_line1` string<br>- **Required.** Shipping address (Door/Tower Number, Street Name, and so on). Cannot exceed 100 characters<br>`address_line2` string<br>- **Optional.** Shipping address (Landmark, Area, and so on). Cannot exceed 100 characters<br>`city` string<br>- **Required.** Name of the city.<br>`state` string<br>- **Required.** Name of the state.<br>`country` string<br>- **Required.** Must be “India”.<br>`postal_code` string<br>- **Required.** 6-digit zipcode of shipping address. |
| `payment_type` | **Required.**<br>Must be “upi”. |
| `payment_configuration` | **Required.**<br>The name of the pre-configured payment configuration to use for this order and must not exceed 60 characters. |
| `currency` | **Required.**<br>The currency for this order. Currently the only supported value is `INR`. |
| `total_amount`<br>object | **Required.**<br>The `total_amount` object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`.<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234.<br>`total_amount.value` must be equal to `order.subtotal.value` \+ `order.tax.value` \+ `order.shipping.value` \- `order.discount.value`. |
| `order`<br>object | **Required.**<br>See [order object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent/#ordobject) for more information. |

#### Order object

| Object | Description |
| --- | --- |
| `status`<br>string | **Required.**<br>Only supported value in the `order_details` message is `pending`.<br>In an `order_status` message, `status` can be: `pending`, `captured`, or `failed`. |
| `type`<br>string | **Optional.**<br>Only supported value is `quick_pay`. When this field is passed in, the “Review and Pay” button is hidden and only the “Pay Now” button is shown in the order details bubble. |
| `items`<br>object | **Required.**<br>An object with the list of items for this order, containing the following fields:<br>`retailer_id` string<br>- **Optional.** Content ID for an item in the order from your catalog.<br>`name` string<br>- **Required.** The item’s name to be displayed to the user. Cannot exceed 60 characters<br>`image` object<br>- **Optional.** Custom image for the item to be displayed to the user. See [item image object](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent/#item_image_object) for information<br>Using this image field will limit the items array to a maximum of 10 items and this cannot be used with `retailer_id` or `catalog_id`.<br>`amount` amount object with value and offset -- refer total amount field above<br>- **Required.** The price per item<br>`sale_amount` amount object<br>- **Optional.** The discounted price per item. This should be less than the original amount. If included, this field is used to calculate the subtotal amount<br>`quantity` integer<br>- **Required.** The number of items in this order, this field must be an integer, not a decimal.<br>`country_of_origin` string<br>- **Optional** if `catalog_id` is not present. The country of origin of the product<br>`importer_name` string<br>- **Optional** if `catalog_id` is not present. Name of the importer company<br>`importer_adress` string<br>- **Optional** if `catalog_id` is not present. Address of importer company |
| `subtotal`<br>object | **Required.**<br>The value **must be equal** to `order.amount.value` multiplied by `order.amount.quantity`.<br>Refer to `total_amount` description for explanation of `offset` and `value` fields<br>The following fields are part of the `subtotal` object:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234 |
| `tax`<br>object | **Required.**<br>The tax information for this order which contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters |
| `shipping`<br>object | **Optional.**<br>The shipping cost of the order. The object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters |
| `discount`<br>object | **Optional.**<br>The discount for the order. The object contains the following fields:<br>`offset` integer<br>- **Required.** Must be `100` for `INR`<br>`value` integer<br>- **Required.** Positive integer representing the amount value multiplied by offset. For example, ₹12.34 has value 1234<br>`description` string<br>- **Optional.** Max character limit is 60 characters<br>`discount_program_name` string<br>- **Optional.** Text used for defining incentivized orders. If order is incentivized, the merchant needs to define this information. Max character limit is 60 characters |
| `catalog_id`<br>object | **Optional.**<br>Unique identifier of the Facebook catalog being used by the business. |
| `expiration`<br>object | **Optional.**<br>Expiration for that order. Business must define the following fields inside this object:<br>`timestamp` string – UTC timestamp in seconds of time when order should expire. Minimum threshold is 300 seconds<br>`description` string – Text explanation for expiration. Max character limit is 120 characters |

#### Item image object

| Object | Description |
| --- | --- |
| `link`<br>string | **Required.**<br>A link to the image that will be shown to the user. Must be an `image/jpeg` or `image/png` and 8-bit, RGB, or RGBA. Follows same requirements as image in [media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#supported-media-types) |

By the end, the interactive object should look something like this for a catalog-based integration:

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
        "payment_type": "upi",
        "payment_configuration": "unique-payment-config-id",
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

For a non-catalog based integration that is when catalog-id is not present, an example payload looks as follows:

```
{
  "interactive": {
    "type": "order_details",
    "header": {
      "type": "image",
      "image": {
        "id": "your-media-id"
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
        "payment_type": "upi",
        "payment_configuration": "unique-payment-config-id",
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

### Step 3: Add common message parameters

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

### Step 4: Make a POST call to messages endpoint

Make a POST call to the [`/[PHONE_NUMBER_ID]/messages`](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) endpoint with the `JSON` object you have assembled. If your message is sent successfully, you get the following response:

```
{
  "messaging_product": "whatsapp",
  "contacts": [ {\
      "input": "[PHONE_NUMBER_ID]",\
      "wa_id": "[PHONE-NUMBER_ID]"\
  } ],
  "messages": [ {\
      "id": "wamid.HBgLMTY1MDUwNzY1MjAVAgARGBI5QTNDQTVCM0Q0Q0Q2RTY3RTcA"\
  } ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

For all errors that can be returned and guidance on how to handle them, see [WhatsApp Cloud API, Error Codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes).

### Step 5: Consumer pays for the order

Consumers can pay using WhatsApp payment method or using any UPI supported app that is installed on the device.

### Step 6: Get notified about transaction status updates from payment gateway

Businesses receive updates to the invoice via payment gateway webhooks, when the status of the user-initiated transaction changes. The unique identifier tr(reference-id passed in `order_details` message) can be used to map the transaction to the consumer invoice or interactive order details message.

Please refer to your PG’s documentation for the exact payment signals. If you are not receiving webhooks from your PG, then work with them to enable it.

### Step 7: Update order status

Upon receiving transaction signals from payment gateway through webhook, the business must update the order status to keep the user up to date. The following order status values are supported:

![Order status flow diagram: pending to shipped, partially shipped or processing, then completed or canceled](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/565718019_1339318281260156_7557207642198018127_n.jpg?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=tT14aS8tX-0Q7kNvwECOk1i&_nc_oc=AdrRzi5p5PGYYcHbOkyqIRwVw3y0eGm5sAo2IHHEfc4nFTtR9VEjlN-YHCykXX25GLI&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=GPP6EewOkDSfp5H2O7LFWg&_nc_ss=7b289&oh=00_AQS5QRXGZj_G68A_ioPkdpBzRw9JOW295-BgorrUDQNF4g&oe=6B18C8F5)

| Value | Description |
| --- | --- |
| `pending` | User has not successfully paid yet |
| `processing` | User payment authorized, merchant/partner is fulfilling the order, performing service, and so on |
| `partially-shipped` | A portion of the products in the order have been shipped by the merchant |
| `shipped` | All the products in the order have been shipped by the merchant |
| `completed` | The order is completed and no further action is expected from the user or the partner/merchant |
| `canceled` | The partner/merchant would like to cancel the `order_details` message for the order/invoice. The status update will fail if there is already a `successful` or `pending` payment for this `order_details` message |

Typically businesses update the `order_status` using either the WhatsApp payment status change notifications or their own internal processes. To update `order_status`, the partner sends an `order_status` message to the user.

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

The following table describes the returned values:

| Value | Description |
| --- | --- |
| `reference_id` | The ID provided by the partner in the `order_details` message |
| `status` | The new order `status` |
| `description` | Optional text for sharing status related information in `order_details`. Could be useful while sending cancellation. Max character limit is 120 characters |

Merchant should always post this order-status message to consumer after receiving transaction updates for an order. As the order\_details message and order details screen experience is tied to the order status updates.

### Step 8: Reconcile payments

Businesses should use their bank statements to reconcile the payments using the `reference_id` provided in the `order_details` messages.

## Merchant preferred UPI payment method

Now merchants can specify up to `one` UPI Payment app to show up in checkout flow. Merchant preferred payment app will be shown on top of the list of available UPI apps in - “Choose payment method” screen. To enable this capability, partners must specify the external app-id in the Order Details or order-invoice message.

Note: This feature is available on consumer apps on and above version: 2.24.21.0

### Updates to order details payload

```
{
  "messaging_product": "whatsapp",
  "interactive": {
    "action": {
      "name": "review_and_pay",
      "parameters": {
         "preferred_payment_methods": [\
             {\
                "method": "Application-ID"\
             }\
          ]
          ....
      },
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
| Amazon Pay | amazonpay |
| CRED | cred |
| Mobikwik | mobikwik |

## Checklist for integrated merchants

- Ensure that `order_status` message is sent to consumer informing them about updates to an order after receiving transaction updates for an order.

- Ensure the merchant is verified and the WhatsApp account contact is marked with a verified check.

- Verify the Messaging account is mapped to appropriate merchant initiated messaging tier (1k, 10k, and 100k per day)

- Merchant should list the customer support information in the profile screen in case consumer wants to report any issues.


Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *