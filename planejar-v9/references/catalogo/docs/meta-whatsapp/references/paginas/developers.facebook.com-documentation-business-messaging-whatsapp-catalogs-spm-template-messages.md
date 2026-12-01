<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/spm-template-messages -->
WhatsApp Business Platform

Was this helpful?

# Single-product message templates

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/spm-template-messages.md)

Single-product message (SPM) templates let you present a single product from your catalog. This guide describes their uses and how to use them.

SPM templates are marketing templates that allow you to present a single product from your ecommerce catalog, accompanied by a product image, product title, and product price (all pulled from your product within your catalog), along with customizable body text, optional footer text, and an interactive **View** button.

![Single-product message annotated with product image, product title, price, card body text, footer, and View button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/456611074_369667709517740_8197750041061962345_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=idXHcPQvNwkQ7kNvwHuX5Oy&_nc_oc=Adr4FyQnUTrjCMZ2-XeZujTiRPdQyYiwgG1NJApdEcFZgDOqt-ksxf7frYxmpyDFElI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=8wCGWNPU9x1VjO7A-xi4Gg&_nc_ss=7b289&oh=00_AQRAcFy4MswyhhN9ZzpXzEUMpEV3cxmjO9_Q63aCgzaFZA&oe=6B18BD0A)

WhatsApp users can tap the button to see details about the product, and can add or remove the product from the WhatsApp shopping cart:

![WhatsApp product Details screen for the Echeveria product with Message business and Add to order request buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/455731119_491422670275236_7231575948344280249_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=0bgpPOMVMHUQ7kNvwHuj4Q8&_nc_oc=Ado35ajBPHAjAJvxfNO8WaM6QX9siLt4YCuCr6k1yqrSspTw2JoAl5zOxZQgpxTLCtU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=8wCGWNPU9x1VjO7A-xi4Gg&_nc_ss=7b289&oh=00_AQTsYmLsXFTJn4Vz6qB2gXL3A1VV5f5QThboI9scAv-law&oe=6B18D8BF)

If the WhatsApp user adds the product to the cart and submits an order, you will be notified via webhook and the user will see that an order has been placed:

![WhatsApp Order via catalog message showing 1 item at 25.00 dollars estimated total with a View details link](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/455346606_8499522813412387_6714135406583255031_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=EC56ePyYxQIQ7kNvwEW41P_&_nc_oc=AdoQHvBqQvxfqiIiK440Pto_pRJ44ro99eOFopqunwmR2cuPmeooR9WDrr6nxJSmzb8&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=8wCGWNPU9x1VjO7A-xi4Gg&_nc_ss=7b289&oh=00_AQRfIcZSPqLgycSXBHP4sbcTxgflfZB5LqWmgLP6-5ErCQ&oe=6B18C805)

Users who place an order are also able to use the View details button to see information about the order:

![WhatsApp Your sent cart order details for Echeveria, Quantity 1, with a 25.00 dollars estimated total](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/455798578_1140213730376391_4808743486596066303_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=weO3byEbgroQ7kNvwEad5h4&_nc_oc=Adp9OgA1oi_ANrFJGSeUgqUR_fuVt-tykUMoBFwHPIdNnWJlsU16lgWNsaqICIJGrS0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=8wCGWNPU9x1VjO7A-xi4Gg&_nc_ss=7b289&oh=00_AQTZPInjikaHMq9DnVXcPK4mHQK_E5Ln4lc6KNx0KYJ7PA&oe=6B18B67F)

## Limitations

- WhatsApp users must be using WhatsApp v2.22.24 or later.
- Message forwarding is disabled for SPM templates.

## Catalogs

You must have an ecommerce product catalog, with inventory, connected to your WhatsApp Business account. See the Cloud API [Commerce](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalogs-overview) guide to learn more about connecting a catalog to your account.

## Webhooks

When a WhatsApp user adds one or more products to their cart and submits an order, an [order messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/order) webhook is triggered, describing the order.

## Creating SPM templates

Use the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) to create an SPM template.

### Request syntax

```
curl 'https://graph.facebook.com/v27.0/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "name": "<TEMPLATE_NAME>",
  "language": "<TEMPLATE_LANGUAGE>",
  "category": "marketing",
  "parameter_format": "<PARAMETER_FORMAT>",
  "components": [\
    {\
      "type": "header",\
      "format": "product"\
    },\
    {\
      "type": "body",\
      "text": "<CARD_BODY_TEXT>",\
\
      <!-- Example parameter values required, if body text contains parameters -->\
      "example": {\
        "body_text_named_params": [\
          {\
            "param_name": "<PARAMETER_NAME>",\
            "example": "<PARAMETER_EXAMPLE>"\
          },\
          <!-- Additional parameters would follow -->\
        ]\
      }\
\
    },\
    {\
      "type": "footer",\
      "text": "<CARD_FOOTER_TEXT>"\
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
  ]
}'
```

### Request parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>Access token. | `EAAAN...` |
| `<CARD_BODY_TEXT>`<br>_String_ | **Required.**<br>Card body text. Supports variables.<br>Maximum 160 characters. | `Use code {{1}} to get {{2}} off our newest succulent!` |
| `<CARD_FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Footer text.<br>Maximum 60 characters. | `September 30, 2024` |
| `<PARAMETER_NAME>`<br>_String_ | **Required if body text uses parameters.**<br>Example parameter value string(s). You must include a parameter example for each parameter in your body text. | `25OFF` |
| `<PARAMETER_FORMAT>`<br>_String_ | **Optional.**<br>[Parameter format](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#parameter-formats). Value can be:<br>- `named`<br>- `positional`<br>If the `parameter_format` property is omitted, the template will use positional formatting. | `Lucky Shrub: Your gateway to succulents!` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `abandoned_cart_offer` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | **Required.**<br>Messaging account ID. | `546151681022936` |

### Example request

```
curl 'https://graph.facebook.com/v27.0/161311403722088/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "spm_template_named_params",
  "language": "en_US",
  "category": "marketing",
  "parameter_format": "named",
  "components": [\
    {\
      "type": "header",\
      "format": "product"\
    },\
    {\
      "type": "body",\
      "text": "Use code {{code}} to get {{percent}} off our newest succulent!",\
      "example": {\
        "body_text_named_params": [\
          {\
            "param_name": "code",\
            "example": "15OFF"\
          },\
          {\
            "param_name": "percent",\
            "example": "15%"\
          }\
        ]\
      }\
    },\
    {\
      "type": "footer",\
      "text": "Offer ends September 22, 2024"\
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
  ]
}'
```

## Sending single-product template messages

### Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an SPM template message.

```
curl 'https://graph.facebook.com/v27.0/<BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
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
        "type": "header",\
        "parameters": [\
          {\
            "type": "product",\
            "product": {\
              "product_retailer_id": "<PRODUCT_ID>",\
              "catalog_id": "<CATALOG_ID>"\
            }\
          }\
        ]\
      },\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "parameter_name": "<PARAMETER_NAME>",\
            "text": "<PARAMETER_VALUE>"\
          },\
          <!-- Additional parameter values would follow, if required by template -->\
        ]\
      }\
    ]
  }
}'
```

### Request parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>Access token | `EAAAN...` |
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp Business phone number ID. | `106540352242922` |
| `<CATALOG_ID>`<br>_String_ | **Required.**<br>ID of [connected ecommerce catalog⁠](https://www.facebook.com/business/help/158662536425974) containing the product. | `194836987003835` |
| `<PARAMETER_NAME>`<br>_String_ | **Required if template uses one or more named parameters.**<br>Name of [named parameter](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#named-parameters). | `code` |
| `<PARAMETER_VALUE>`<br>_String_ | **Required if template uses one or more named parameters.**<br>[Named parameter](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#named-parameters) value. | `10OFF` |
| `<PRODUCT_ID>`<br>_String_ | **Required.**<br>Product ID. | `nqryix03ez` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `spm_template_named_params` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

### Example request

This example sends an approved template named `spm_template_named_params` which injects parameters (a discount code and the percentage discounted) into the template body, and which includes a footer. The product image is pulled from the catalog and displayed in the message header.

```
curl 'https://graph.facebook.com/v27.0/179776755229976/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "16505551234",
  "type": "template",
  "template": {
    "name": "spm_template_named_params",
    "language": {
      "code": "en_US"
    },
    "components": [\
      {\
        "type": "header",\
        "parameters": [\
          {\
            "type": "product",\
            "product": {\
              "product_retailer_id": "nqryix03ez",\
              "catalog_id": "194836987003835"\
            }\
          }\
        ]\
      },\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "parameter_name": "code",\
            "text": "25OFF"\
          },\
          {\
            "type": "text",\
            "parameter_name": "percent",\
            "text": "25%"\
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