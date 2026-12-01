<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages -->
WhatsApp Business Platform

Was this helpful?

# Product card carousel templates

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages.md)

Product card carousel templates allow you to send a single text message accompanied by a set of up to 10 product cards in a horizontally scrollable view:

![WhatsApp Product Card Carousel message with body text and a scrollable product card showing Black Prince Echeveria, $9.99, and a View button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/456451243_832660229062364_6760679807399209749_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=IXyJSIyHMEgQ7kNvwEo8Pf6&_nc_oc=AdrTXczdm504-6WyaMAzj364SLjk48FhLvD7rDNc5aT6ArlYBMqmZNIYkZB_P-fifDU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQSU-jP2itfMJwvpXAanNZIobEHH2xxG33NIDPX0I0tMAg&oe=6B18CBA3)

When a WhatsApp user taps the **View** button, they can view more information about the product, add the product to a shopping cart, and place an order, all without leaving the WhatsApp client experience. If instead you prefer to send the user to your website when they click the button, see [Media Card Carousel Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/media-card-carousel-templates).

## Product cards

Carousel templates support up to 10 product cards, composed of message body text, a product image, product title, product price, and a single View button or URL button. All cards defined on a template must have the same components.

![Product card carousel diagram labeling message body text, product image, product title, product price, and View button across three succulent product cards](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/456183425_819329683713319_8287896812760303277_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=oaLXrVNHkksQ7kNvwH85I3i&_nc_oc=Adpbk5UeotfS80LkM8Fnm8Ui5sTu7Iynj_zgHviGZOWoXStoxAr4tp7r4p5M3r2JPGk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQT_z6GVXSw-z6e-8JKFq_evcxXpFgZqK1WkQi8ihimpqw&oe=6B18D5FA)

## View buttons

When a WhatsApp user taps the button, the product details view appears, displaying product information pulled from your product catalog.

![Product details view for Black Prince Echeveria, $9.99, with description, Message business, and Add to order request buttons](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/456536571_1403706086934453_4366317090049712342_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ry6N7RNHGUQQ7kNvwHvR6GW&_nc_oc=AdpXhTAKdV977RTyyF7Ch5x6IRzVUiYZ-aMFpnbmhkdUbbXFHzSXaiCCGYC3Qd--1t8&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQTIKCwTmcGBm5PhD1e7HBKeVyA_PYtOQroXwQnr7cPojw&oe=6B18A43A)

Users can then add the product to a cart and place an order.

![Your cart view with 1 item, Black Prince Echeveria at $9.99, an estimated total of $9.99, and a Place order button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/456294794_1915042982315160_3191620650033958999_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=q-yUP2vhmx8Q7kNvwEdTW7P&_nc_oc=AdrZjDD1imeZS_nbrqbzusHFGurLdt5DDxLkODW3fTrzG68LnCJlAvA1HCPXRAtqt8A&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQQ_jx4SsF0pDZ0deWHPOCX-DLo_4Uxl1_2wRiCiq9UXiQ&oe=6B18D4AE)

When a user submits the cart, a [webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages/#webhooks) will be triggered describing the order, and an order confirmation message will appear in the message thread.

![WhatsApp message thread order confirmation reading Order via catalog, 1 item, $9.99 estimated total, with a View details button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/456482022_473045605708419_6165153125141611284_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=NyoomHClK0wQ7kNvwFt1FS5&_nc_oc=Adpv7xaLkHhtwUhUiU4ZCsWE3YL6wxkosTh8yG6wxQdVhecqlcTwLdX1Glz-XtvX6Z4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQT6zxY85ZYCpLQeUfE5x6l5FWfEJNKsk4KaJE15SAcBpA&oe=6B18B261)

Users who have placed an order can see the contents of the order by tapping the **View details** button.

![Your sent cart view with 1 item, Black Prince Echeveria, $9.99, Quantity 1, and an estimated total of $9.99](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/456576172_505851605146576_6951890413402171834_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=_NFJO5prFpsQ7kNvwEUCxPl&_nc_oc=AdpgDkfIRE_z9D9ACW2jBUaxvI_w5ADEW6HErtxgwiuasLqJ-nT23t9-xnXxJo7d_1c&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=F9Q8ENMhfniWAChbl9KU4g&_nc_ss=7b289&oh=00_AQT0QBCIKdNulBMKExiLWfgT2mkMQWwK4A_jqipRTg1OdA&oe=6B18BF81)

## URL buttons

To send users to your website, use **URL** buttons instead of **View** buttons. When a WhatsApp user taps a URL button to buy a product, the URL mapped to the button is loaded in the device’s default web browser, which takes the user out of the WhatsApp client experience. URL button flows can be useful when you want to load the product in your mobile checkout page where users can add promo codes and find related products.

With URL button flows, order placement happens outside of the WhatsApp client, so WhatsApp does not trigger order webhooks for URL-button flows.

## Catalogs

To use product card carousel templates, you must have an e-commerce product catalog, with inventory, connected to your Messaging account. See the Cloud API [Commerce](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalogs-overview) guide to learn more about connecting a catalog to your account.

## Webhooks

If you send a carousel template composed of product cards that use a **View** button, when a customer adds one or more products to their cart and submits an order, an [order messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/order) webhook is triggered, describing the order.

## Creating product card carousel templates

Use the [**Message Templates API**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) to create a product card carousel template.

### Request syntax

Define only two product cards when you create the template. An approved template with two product cards can be used to send up to 10 cards in a template message.

```
curl -X POST "https://graph.facebook.com/v23.0/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '
{
    "name": "<TEMPLATE_NAME>",
    "language": "<TEMPLATE_LANGUAGE>",
    "category": "marketing",
    "components": [\
      {\
        "type": "body",\
        "text": "<MESSAGE_BODY_TEXT>",\
        "example": {\
          "body_text": [\
            [\
              "<MESSAGE_BODY_TEXT_VARIABLE_EXAMPLE_1>",\
              "<MESSAGE_BODY_TEXT_VARIABLE_EXAMPLE_2>"\
            ]\
          ]\
        }\
      },\
      {\
        "type": "carousel",\
        "cards": [\
          {\
            "components": [\
              {\
                "type": "header",\
                "format": "product"\
              },\
              {\
                "type": "buttons",\
                "buttons": [\
                  {\
                    "type": "spm",\
                    "text": "View"\
                  }\
                  // OR, for a URL button, use the following instead:\
                  // {\
                  //   "type": "url",\
                  //   "text": "<URL_BUTTON_LABEL_TEXT>",\
                  //   "url": "<URL_BUTTON_URL>",\
                  //   "example": [\
                  //     "<URL_BUTTON_URL_VARIABLE_EXAMPLE>"\
                  //   ]\
                  // }\
                ]\
              }\
            ]\
          }\
          // Add a second product card here, following the same structure as above\
        ]\
      }\
    ]
  }'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<MESSAGE_BODY_TEXT>`<br>_String_ | **Required.**<br>Message body text. Supports variables.<br>Maximum 1024 characters. | `Rare succulents for sale! {{1}}, add these unique plants to your collection.` |
| `<MESSAGE_BODY_TEXT_VARIABLE_EXAMPLE>`<br>_String_ | **Required if message body text string uses variables.**<br>Message body text example variable string(s). Number of strings must match the number of variable placeholders in the message body text string.<br>If message body text uses a single variable, `body_text` value can be a string, otherwise it must be an array containing an array of strings. | `Pablo` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `carousel_template_product_cards_v1` |
| `<URL_BUTTON_LABEL_TEXT>`<br>_String_ | **Required if using a URL button.**<br>URL button label text.<br>25 characters maximum. | `Buy now` |
| `<URL_BUTTON_URL>`<br>_String_ | **Required if using a URL button.**<br>URL to be loaded in the device’s default web browser when the WhatsApp user taps the button.<br>Supports 1 variable. Variable placeholder must be appended to the end of the URL string.<br>Maximum 2000 characters. | `https://www.luckyshrub.com/rare-succulents/{{1}}` |
| `<URL_BUTTON_URL_VARIABLE_EXAMPLE>`<br>_String_ | **Required if URL button URL uses a variable.**<br>URL button URL example variable string.<br>Maximum 2000 characters. | `BUDDHA` |

### Example request

This example request creates a product card carousel template with a message body that uses a single variable and two product cards. Once approved, it can be used to send up to 10 product cards in a template message.

```
curl 'https://graph.facebook.com/v27.0/161311403722088/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "carousel_template_product_cards_v1",
  "language": "en_US",
  "category": "marketing",
  "components": [\
    {\
      "type": "body",\
      "text": "Rare succulents for sale! {{1}}, add these unique plants to your collection. All three of these rare succulents are available for purchase on our website, and they come with a 100% satisfaction guarantee. Whether you're a seasoned succulent enthusiast or just starting your plant collection, these rare succulents are sure to impress. Shop now and add some unique and beautiful plants to your collection!",\
      "example": {\
        "body_text": "Pablo"\
      }\
    },\
    {\
      "type": "carousel",\
      "cards": [\
        {\
          "components": [\
            {\
              "type": "header",\
              "format": "product"\
            },\
            {\
              "type": "buttons",\
              "buttons": [\
                {\
                  "type": "spm",\
                  "text": "View"\
                }\
              ]\
            }\
          ]\
        },\
        {\
          "components": [\
            {\
              "type": "header",\
              "format": "product"\
            },\
            {\
              "type": "buttons",\
              "buttons": [\
                {\
                  "type": "spm",\
                  "text": "View"\
                }\
              ]\
            }\
          ]\
        }\
      ]\
    }\
  ]
}'
```

## Sending product card carousel templates

### Request syntax

Use the [**Messages API**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an approved product card carousel template to a WhatsApp user.

```
curl -X POST "https://graph.facebook.com/v23.0/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '
{
    "messaging_product": "whatsapp",
    "recipient_type": "individual",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "type": "template",
    "template": {
      "name": "<TEMPLATE_NAME>",
      "language": {
        "code": "<TEMPLATE_LANGUAGE>"
      },
      "components": [\
        {\
          "type": "body",\
          "parameters": [\
            { "type": "text", "text": "<MESSAGE_BODY_TEXT_VARIABLE_1>" },\
            { "type": "text", "text": "<MESSAGE_BODY_TEXT_VARIABLE_2>" }\
          ]\
        },\
        {\
          "type": "carousel",\
          "cards": [\
            {\
              "card_index": 0,\
              "components": [\
                {\
                  "type": "header",\
                  "parameters": [\
                    {\
                      "type": "product",\
                      "product": {\
                        "product_retailer_id": "<PRODUCT_ID_1>",\
                        "catalog_id": "<CATALOG_ID>"\
                      }\
                    }\
                  ]\
                }\
                // Add additional components (e.g., buttons) here if your template defines them\
              ]\
            }\
            // Add additional cards here, incrementing card_index for each\
          ]\
        }\
      ]
    }
  }'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<CARD_INDEX>`<br>_Integer_ | **Required.**<br>Zero-indexed order in which card should appear within the card carousel. `0` indicates first card, `1` indicates second card, etc. | `0` |
| `<CATALOG_ID>`<br>_String_ | **Required.**<br>ID of [connected ecommerce catalog⁠](https://www.facebook.com/business/help/158662536425974) containing the product. | `194836987003835` |
| `<MESSAGE_BODY_TEXT_VARIABLE>`<br>_Object_ | **Required if template message body text uses variables, otherwise omit.**<br>Object describing a message variable. If the template uses multiple variables, you must define an object for each variable.<br>Supports `text`, `currency`, and `date_time` types. See [Messages Parameters](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#parameter-object).<br>There is no maximum character limit on this value, but it does count against the message body text limit of 1024 characters. | ```<br>{<br>"type":"text",<br>"text": "Pablo"<br>}<br>``` |
| `<PRODUCT_ID>`<br>_String_ | **Required.**<br>Product ID. | `vrpj01fvwp` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `carousel_template_media_cards_v1` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

### Example request

This example request sends an approved template named `carousel_template_product_cards_v1`. It supplies a single body text variable value (which the template requires) and three product cards. Each card identifies where it should appear in the carousel (card\_index), as well as the product ID and catalog ID where the card’s product details (such as title, description, and price) can be found.

```
curl 'https://graph.facebook.com/v27.0/179776755229976/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "template",
  "template": {
    "name": "carousel_template_product_cards_v1",
    "language": {
      "code": "en_US"
    },
    "components": [\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "text": "Pablo"\
          }\
        ]\
      },\
      {\
        "type": "carousel",\
        "cards": [\
          {\
            "card_index": 0,\
            "components": [\
              {\
                "type": "header",\
                "parameters": [\
                  {\
                    "type": "product",\
                    "product": {\
                      "product_retailer_id": "vrpj01fvwp",\
                      "catalog_id": "194836987003835"\
                    }\
                  }\
                ]\
              }\
            ]\
          },\
          {\
            "card_index": 1,\
            "components": [\
              {\
                "type": "header",\
                "parameters": [\
                  {\
                    "type": "product",\
                    "product": {\
                      "product_retailer_id": "va2l5ioeat",\
                      "catalog_id": "194836987003835"\
                    }\
                  }\
                ]\
              }\
            ]\
          },\
          {\
            "card_index": 2,\
            "components": [\
              {\
                "type": "header",\
                "parameters": [\
                  {\
                    "type": "product",\
                    "product": {\
                      "product_retailer_id": "sqpjv0mgde",\
                      "catalog_id": "194836987003835"\
                    }\
                  }\
                ]\
              }\
            ]\
          }\
        ]\
      }\
    ]
  }
}'
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *