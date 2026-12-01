<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-template-messages -->
WhatsApp Business Platform

Was this helpful?

# Catalog templates

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-template-messages.md)

This document explains how to create catalog templates. See [Sell Products and Services](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalogs-overview) to learn more about product catalogs and ways to showcase your products.

Catalog templates are marketing templates that allow you to showcase your product catalog entirely within WhatsApp. Catalog templates display a product thumbnail header image of your choice and custom body text, along with a fixed text header and fixed text sub-header.

![WhatsApp catalog template message annotated with its product thumbnail header, body text, and View catalog button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/354047426_125269187252102_7173148343631613735_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=QviKBqsAVY4Q7kNvwH4H5vB&_nc_oc=AdoV4kOLQIyEPyBif3Tnf1rQ7Cv08KHluMOfSOx21bw8JhiQIh7Mhi6XLpQCVP4J824&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=LA7_Edc4gUjKqzsd_7htyA&_nc_ss=7b289&oh=00_AQQIeT8SZ6d0mEDlSCPxCEfsf3M2m1rxB_24s4s4oVbmxg&oe=6B18C3A6)

When a customer taps the **View catalog** button in a catalog template message, your product catalog appears within WhatsApp.

![Product catalog open within WhatsApp listing grocery items with prices and a View cart button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/353808079_9331603410246288_3629219693038191737_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=wU6zNVzxmloQ7kNvwGX95hW&_nc_oc=AdqaikUAGNaZgUhSik683pfd-TWJrBQHOkyUiSBIfOKo_sdic4R7Uft5dUxoHTicvh4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=LA7_Edc4gUjKqzsd_7htyA&_nc_ss=7b289&oh=00_AQT8pv97H4mYlBBLzN8I-4TkH82o9amZS4fsgTwt-SpbDg&oe=6B18C968)

## Creating catalog templates

### Requirements

You must have [inventory uploaded to Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/upload-inventory) in an e-commerce catalog [connected to your WhatsApp account hierarchy⁠](https://www.facebook.com/business/help/158662536425974).

### Request syntax

Use the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) to create a catalog template. Once your template is approved, you can use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send it in a template message.

```
curl -X POST "https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '
{
    "name": "<NAME>",
    "language": "<LANGUAGE>",
    "category": "MARKETING",
    "components": [\
      {\
        "type": "BODY",\
        "text": "<BODY_TEXT>",\
        "example": {\
          "body_text": [\
            [\
              "<EXAMPLE_BODY_TEXT>"\
            ]\
          ]\
        }\
      },\
      {\
        "type": "FOOTER",\
        "text": "<FOOTER_TEXT>"\
      },\
      {\
        "type": "BUTTONS",\
        "buttons": [\
          {\
            "type": "CATALOG",\
            "text": "View catalog"\
          }\
        ]\
      }\
    ]
  }'
```

### Request parameters

| Placeholder | Description | Sample value |
| --- | --- | --- |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Template body text. Variables are supported.<br>Maximum 1024 characters. | `Now shop for your favorite products right here on WhatsApp! Get Rs {{1}} off on all orders above {{2}}Rs! Valid for your first {{3}} orders placed on WhatsApp!` |
| `<EXAMPLE_BODY_TEXT>`<br>_String (of an array of strings)_ | **Required if body text uses variables.**<br>Sample strings to replace variable placeholders in `<BODY_TEXT>` string.<br>Maximum 1024 characters. | `100` |
| `<FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Template footer text. Variables are supported.<br>Maximum 60 characters. | `Best grocery deals on WhatsApp!` |
| `<LANGUAGE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `intro_catalog_offer` |

### Example request

```
curl 'https://graph.facebook.com/v17.0/102290129340398/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "intro_catalog_offer",
  "language": "en_US",
  "category": "MARKETING",
  "components": [\
    {\
      "type": "BODY",\
      "text": "Now shop for your favorite products right here on WhatsApp! Get Rs {{1}} off on all orders above {{2}}Rs! Valid for your first {{3}} orders placed on WhatsApp!",\
      "example": {\
        "body_text": [\
          [\
            "100",\
            "400",\
            "3"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Best grocery deals on WhatsApp!"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "CATALOG",\
          "text": "View catalog"\
        }\
      ]\
    }\
  ]
}'
```

### Example response

```
{
  "id": "546151681022936",
  "status": "PENDING",
  "category": "MARKETING"
}
```

## Sending catalog template messages

You can send approved [catalog templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-template-messages) in a template message. See [Sell Products and Services](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalogs-overview) to learn more about product catalogs and ways to showcase your products.

### Requirements

You must have [inventory uploaded to Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/upload-inventory) in an e-commerce catalog [connected to your WhatsApp account hierarchy⁠](https://www.facebook.com/business/help/158662536425974).

### Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a catalog template message using a catalog template with an `APPROVED` status.

```
curl -X POST "https://graph.facebook.com/v19.0/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '
{
    "messaging_product": "whatsapp",
    "recipient_type": "individual",
    "to": "<TO>",
    "type": "template",
    "template": {
      "name": "<NAME>",
      "language": {
        "code": "<CODE>"
      },
      "components": [\
        {\
          "type": "body",\
          "parameters": [\
            {\
              "type": "<TYPE>",\
              "text": "<TEXT>"\
            }\
          ]\
        },\
        {\
          "type": "button",\
          "sub_type": "CATALOG",\
          "index": 0,\
          "parameters": [\
            {\
              "type": "action",\
              "action": {\
                "thumbnail_product_retailer_id": "<THUMBNAIL_PRODUCT_RETAILER_ID>"\
              }\
            }\
          ]\
        }\
      ]
    }
  }'
```

### Request parameters

| Placeholder | Description | Sample value |
| --- | --- | --- |
| `<CODE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<NAME>`<br>_String_ | **Required.**<br>Template name. | `intro_catalog_offer` |
| `<THUMBNAIL_PRODUCT_RETAILER_ID>`<br>_String_ | **Optional.**<br>Item SKU number. Labeled as Content ID in the Commerce Manager.<br>The thumbnail of this item will be used as the message’s header image.<br>If the `parameters` object is omitted, the product image of the first item in your catalog will be used. | `2lc20305pt` |
| `<TEXT>`<br>_String_ | **Required if template uses variables.**<br>Template variable. | `100` |
| `<TO>`<br>_String_ | **Required unless you use `recipient`.**<br>Customer phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |
| `<TYPE>`<br>_String_ | **Required if template uses variables.**<br>Template variable type. | `text` |

### Example request

```
curl 'https://graph.facebook.com/v17.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "template",
  "template": {
    "name": "intro_catalog_offer",
    "language": {
      "code": "en_US"
    },
    "components": [\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "text": "100"\
          },\
          {\
            "type": "text",\
            "text": "400"\
          },\
          {\
            "type": "text",\
            "text": "3"\
          }\
        ]\
      },\
      {\
        "type": "button",\
        "sub_type": "CATALOG",\
        "index": 0,\
        "parameters": [\
          {\
            "type": "action",\
            "action": {\
              "thumbnail_product_retailer_id": "2lc20305pt"\
            }\
          }\
        ]\
      }\
    ]
  }
}'
```

### Example response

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
      "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBI5RkEwM0EyODFEQzQ2NDYzQTMA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

## See also

- [Sell Products and Services](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalogs-overview)
- [Catalog Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products#catalog-messages)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *