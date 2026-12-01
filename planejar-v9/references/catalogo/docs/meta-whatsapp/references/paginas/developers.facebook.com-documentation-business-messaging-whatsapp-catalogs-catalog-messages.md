<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-messages -->
WhatsApp Business Platform

Was this helpful?

# Catalog messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-messages.md)

Catalog messages let you showcase your product catalog entirely within WhatsApp.

Catalog messages display a product thumbnail header image of your choice, custom body text, a fixed text header, a fixed text sub-header, and a **View catalog** button.

![Catalog message example showing View catalog button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/353831413_931793014769642_1489938023342123500_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=owUjBdC9uisQ7kNvwEIdirv&_nc_oc=Adr_f-3VjCNk0ejslNi36uH-8jkJCiPGX8sv8_8UROilhWWzU3jTG-HXA7KnzI3kHg8&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=jhP7BwaEEHmLk-dTiKRZTg&_nc_ss=7b289&oh=00_AQT3_0dwkK938uo2Dk8ZVhPgJZagupkdCdMVpArWNjEk9g&oe=6B18D455)

When a customer taps the **View catalog** button, your product catalog appears within WhatsApp.

![Product catalog displayed within WhatsApp](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/353808079_9331603410246288_3629219693038191737_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=wU6zNVzxmloQ7kNvwENkLhg&_nc_oc=AdolrLR3A0IGJ2DpKmX2Eq8iykXEwAry7_Il-g7uFMoNIDc-Ovvu07kPhKHWcFe-Uq8&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=jhP7BwaEEHmLk-dTiKRZTg&_nc_ss=7b289&oh=00_AQT-1wqszxbfseB8U9v2uY5SQrs_GN5QT75L7BXYm6foPg&oe=6B18C968)

## Requirements

You must have [inventory uploaded to Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/upload-inventory) in an ecommerce catalog [connected to your WhatsApp account hierarchy⁠](https://www.facebook.com/business/help/158662536425974).

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a catalog message.

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages
```

## Post body

```
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<TO>",
  "type": "interactive",
  "interactive" : {
    "type" : "catalog_message",
    "body" : {
      "text": "<BODY_TEXT>"
    },
    "action": {
      "name": "catalog_message",

      /* Parameters object is optional */
      "parameters": {
        "thumbnail_product_retailer_id": "<THUMBNAIL_PRODUCT_RETAILER_ID>"
      }
    },

    /* Footer object is optional */
    "footer": {
      "text": "<FOOTER_TEXT>"
  }
}
```

## Properties

| Placeholder | Description | Sample Value |
| --- | --- | --- |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Text to appear in the message body.<br>Maximum 1024 characters. | `Hello! Thanks for your interest. Ordering is easy. Just visit our catalog and add items to purchase.` |
| `<FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Text to appear in the message footer.<br>Maximum 60 characters. | `Best grocery deals on WhatsApp!` |
| `<THUMBNAIL_PRODUCT_RETAILER_ID>`<br>_String_ | **Optional.**<br>Item SKU number. Labeled as **Content ID** in the Commerce Manager.<br>WhatsApp uses the thumbnail of this item as the message’s header image.<br>If you omit the `parameters` object, WhatsApp uses the product image of the first item in your catalog. | `2lc20305pt` |
| `<TO>`<br>_String_ | Customer phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

## Example request

```
curl 'https://graph.facebook.com/v17.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "interactive",
  "interactive": {
    "type": "catalog_message",
    "body": {
      "text": "Hello! Thanks for your interest. Ordering is easy. Just visit our catalog and add items to purchase."
    },
    "action": {
      "name": "catalog_message",
      "parameters": {
        "thumbnail_product_retailer_id": "2lc20305pt"
      }
    },
    "footer": {
      "text": "Best grocery deals on WhatsApp!"
    }
  }
}'
```

## Example response

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBI0ODVEREUwQzEzQkVBRjQ1RUUA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *