<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/multi-product-messages -->
WhatsApp Business Platform

Was this helpful?

# Multi-product messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/multi-product-messages.md)

Multi-product messages are interactive messages that display up to 30 products from your catalog, organized into sections. Within WhatsApp, customers can browse products, view details, add items to a cart, and send an order.

_Multi-Product message example:_

_Menu triggered when user clicks on Start Shopping:_

![Multi-Product message example](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561539953_1339318271260157_5511864003041128459_n.jpg?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=nc73oYDeOWcQ7kNvwE1W7_m&_nc_oc=AdrCTwh_IUojJSnHd-_dyj58wCJ3C6N4g7newrAWCSD0np6jPJtCiMIxcpBSLd02L5U&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=WJUjsEyKNIMKjV_36_TeCw&_nc_ss=7b289&oh=00_AQSr9LfcHkZu8dVwBsAOXZ_pDEB7M-oAGKnZEhx5VHT0yA&oe=6B18BC09)

![Shopping menu triggered by Start Shopping button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/560927761_1339318294593488_1812605316660293832_n.jpg?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TsSKO7hGJccQ7kNvwFKrhOl&_nc_oc=AdonxtwqTJao78zHP0nt647pznmlk2k2ukla4dKdWII8DiXpqrPH5hy0BgiUlz_TlYs&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=WJUjsEyKNIMKjV_36_TeCw&_nc_ss=7b289&oh=00_AQSonxCPWtvi5Z3KLZt4mthkHMxolkd1lTJEwHriXyQ8WA&oe=6B18AC57)

## Overview

Customers who receive multi-product messages can perform three main actions:

1. View products: Customers can see a list of products. Whenever a customer clicks on a specific item, the product’s latest info is fetched and the product displays in a Product Detail Page (PDP) format. Currently, PDPs only support product images — any videos or GIFs added to the product won’t be displayed in the PDP.
2. Add products to a cart: Whenever a user adds a product to the shopping cart, the item’s latest info is fetched. If there has been a state change on any of the items, a dialog saying “One or more items in your cart have been updated” is displayed. See [Product updates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products#product-updates) for more information. A cart persists in a chat thread between you and your customer until the cart is sent to you — see [Shopping cart experience](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products#shopping-cart-experience) for details.
3. Send a shopping cart to you: After adding all needed items, customers can send their cart to you. After that, you can define the next steps, such as requesting delivery info or giving payment options.

If your customer has multiple devices linked to their account, WhatsApp syncs multi-product messages between devices. However, the shopping cart is local to each specific device. See [Shopping cart experience](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products#shopping-cart-experience) for details.

Currently, the following platforms support multi-product messages:

- iOS: 2.21.100
- Android: 2.21.9.15
- Web: The web client supports this feature.

If the customer’s app version does not support multi-product messages, the customer instead receives a message explaining that delivery failed because they are using an outdated version of WhatsApp. You also receive a webhook notification indicating that WhatsApp could not deliver the message because the customer is using an outdated version of WhatsApp.

## Expected behavior

Multi-Product Messages can be:

- Forwarded by one user to another.
- Reopened by a user within the same chat thread.

Multi-Product Messages cannot be:

- Sent as notifications. They can only be sent as part of existing chat threads.

## Use cases

Multi-Product Messages are best for guiding customers to a specific subset of your inventory, such as:

- Letting customers shop within a conversation. For example, use search functionality to let customers type a shopping list and send back a multi-product message in response.
- Navigating to a specific category. For example, fitness apparel.
- Personalized offers or recommendations.
- Re-ordering previously ordered items. For example, a user can re-order their regular take-out order of less than 30 items.

Multi-Product Messages can also be used as part of a human agent flow. However, you need to build the tooling to allow the human agent to generate a Multi-Product Message in thread.

### Why you should use multi-product messages

Multi-product messages let you present a customer with a selected subset of items instead of your full inventory, so you can personalize the products each customer sees.

#### Simple and efficient

Combining the features with navigation tools like Natural Language Processing (NLP), text search or List Messages and Reply Buttons to get to what the customer is looking for fast.

#### Personal

Populated dynamically so can be personalized to the customer or situation. For example, you can show a Multi-Product Message of a customer’s most frequently ordered items.

#### Business outcomes

Lets customers add items to a cart and send an order directly from the message. During testing, businesses had an average 7% conversion of multi-product messages sent to carts received.

#### No templates

Interactive messages do not require templates or pre-approvals. Interactive messages are generated in real-time and reflect the latest item details, pricing, and stock levels from your inventory.

## Send a multi-product message

Before sending product messages, follow the get started best suited for your needs:

- [Direct developers](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started)
- [Partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview)

All API calls mentioned in this guide must be authenticated with an access token. You can authenticate your API calls with the access token generated in the **App Dashboard** \> **WhatsApp** \> **API Setup** panel. If you are a partner, you must authenticate with an access token with the [whatsapp\_business\_messaging](https://developers.facebook.com/docs/permissions/reference/whatsapp_business_messaging) permission.

### Step 1: Assemble the interactive object

To send a Multi-Product Message, assemble an `interactive` object of type `product_list` with the following components:

| Required Components | Optional Components |
| --- | --- |
| - Header Object — Header’s type must be set to text. Remember to add a text object with the desired content.<br>- Body Object<br>- Action Object — Must include catalog\_id and sections.<br>  - Sections must be an array of objects describing each section using title and product\_items.<br>    - Each section’s product\_items value must be an array describing each product in the section using product\_retailer\_id and the product’s stock keeping unit (SKU) number. | - Footer Object |

See [Messages, Interactive Object](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) for full information. By the end of the process, the interactive object looks like this:

```
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "PHONE_NUMBER",
  "type": "interactive",
  "interactive": {
    "type": "product_list",
    "header":{
      "type": "text",
      "text": "HEADER_CONTENT"
    },
    "body": {
      "text": "BODY_CONTENT"
    },
    "footer": {
      "text": "FOOTER_CONTENT"
    },
    "action": {
      "catalog_id": "CATALOG_ID",
      "sections": [\
        {\
          "title": "SECTION_TITLE",\
          "product_items": [\
            { "product_retailer_id": "PRODUCT-SKU" },\
            { "product_retailer_id": "PRODUCT-SKU" }\
            ...\
          ]\
\
        },\
        {\
          "title": "SECTION_TITLE",\
          "product_items": [\
            { "product_retailer_id": "PRODUCT-SKU" },\
            { "product_retailer_id": "PRODUCT-SKU" }\
            ...\
          ]\
        }\
      ]
    }
  }
}
```

#### Missing items

If none of the items provided in the API call matches a product from your product catalog, the API returns an error message and does not send the Multi-Product Message to the user.

At least one item from the products list must match an item from your product catalog. In this case:

- The API sends the message successfully
- The API drops items without a match
- You receive an error message asking for a catalog update

### Step 2: Add common message parameters

Once the interactive object is complete, append the other parameters that make a message: `recipient_type`, `to`, `messaging_product`, and `type`. Remember to set the `type` to `interactive`.

To send to a WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) instead of their phone number, replace `to` with `recipient`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

```
curl -X  POST https://graph.facebook.com/v27.0/FROM_PHONE_NUMBER/messages \
 -H 'Authorization: Bearer ACCESS_TOKEN' \
 - d '{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "PHONE_NUMBER",
  "type": "interactive",
  "interactive": {
  // INTERACTIVE OBJECT GOES HERE
}'
```

For all available parameters, see [Reference, Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api).

### Step 3: Send the message

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send the JSON object you have assembled in steps 1 and 2. If your message is sent successfully, you get the following response:

```
{
  "messaging_product": "whatsapp",
  "contacts": [{\
      "input": "PHONE_NUMBER",\
      "wa_id": "WHATSAPP_ID"\
    }],
  "messages": [{\
      "id": "wamid.ID"\
    }]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *