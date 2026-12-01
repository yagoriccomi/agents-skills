<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/utility-templates/utility-templates -->
WhatsApp Business Platform

Was this helpful?

# Utility templates

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/utility-templates/utility-templates.md)

This document describes how to create and send utility templates.

Utility templates are typically sent in response to a user action or request, such as an order confirmation or update.

![Example WhatsApp utility template rendered as a reservation confirmation message](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/555914197_770920925705616_2187359258791538369_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=JOOEP5vnAcwQ7kNvwFBXmVb&_nc_oc=AdqQjNsQTLIQBLKrpJhh7Uf3Y3zidd8gEEgdwcHUsezzXch2hls1hb4uy8-fUnlh_9k&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=zYCzVWMKGrgjYLtZEwTOIA&_nc_ss=7b289&oh=00_AQQowNequU0GWuAidBuu-iopf2xvel6J4mKFZPsME-FqrQ&oe=6B182FEF)

Utility templates have strict content requirements, particularly around marketing material. If you attempt to create or update a utility template with marketing material, the template will automatically be re-categorized as a marketing template.

See our [template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#utility-template-guidelines) documentation for content guidelines.

## Supported components

Utility templates support the following components:

- 1 header (optional; all types supported)
- 1 body
- 1 footer (optional)
- Up to 10 buttons (optional). Supported types:
  - Call request
  - Copy code
  - Phone number
  - Quick-reply
  - URL

## Create a utility template

### Request syntax

Use the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) to create a utility template.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "name": "<TEMPLATE_NAME>",
  "language": "<TEMPLATE_LANGUAGE>",
  "category": "utility",
  "parameter_format": "<PARAMETER_FORMAT>",
  "components": [\
\
    <!-- header component optional -->\
    {\
      "type": "header",\
      "format": "<HEADER_TYPE>",\
      "example": {\
        "header_handle": [\
          "<HEADER_HANDLE>"\
        ]\
      }\
    },\
\
    <!-- body component required -->\
    {\
      "type": "body",\
      "text": "<BODY_TEXT>",\
\
      <!-- example required if <BODY_TEXT> contains one or more parameters -->\
      "example": {\
        "body_text_named_params": [\
          {\
            "param_name": "<PARAMETER_NAME>",\
            "example": "<PARAMETER_EXAMPLE_VALUE>"\
          },\
\
          <!-- additional parameters would follow, if using multiple parameters -->\
        ]\
      }\
    },\
\
    <!-- footer component optional -->\
    {\
      "type": "footer",\
      "text": "<FOOTER_TEXT>"\
    },\
\
    <!-- button components optional -->\
    {\
      "type": "buttons",\
      "buttons": [\
        {\
          "type": "url",\
          "text": "<URL_BUTTON_LABEL_TEXT>",\
          "url": "<URL>"\
        },\
        {\
          "type": "phone_number",\
          "text": "<PHONE_BUTTON_LABEL_TEXT>",\
          "phone_number": "<PHONE_NUMBER>"\
        },\
        {\
          "type": "quick_reply",\
          "text": "<QUICK_REPLY_BUTTON_LABEL_TEXT>"\
        }\
      ]\
    }\
  ]
}'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Template body text. Variables are supported.<br>Maximum 1024 characters. | `You're all set! Your reservation for {{number_of_guests}} at Lucky Shrub Eatery on {{day}}, {{date}}, at {{time}}, is confirmed. See you then!` |
| `<FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Template footer text. Variables are supported.<br>Maximum 60 characters. | `Lucky Shrub Eatery: The Luckiest Eatery in Town!` |
| `<HEADER_ASSET_HANDLE>`<br>_String_ | **Required if using a header with a media asset.**<br>Asset handle of example media asset uploaded on your WhatsApp Business account.<br>Maximum 60 characters. | `4::aW1hZ2UvcG5n:ARYpf5zqqUjggwGfsZOJ2_o26Zs8ntcO2mss2vKpFb8P_IvskL043YXKpehYTD7IxqEB4t-uZcIzOTxOFRavEcN_tZLhk1WXFb3IOr4S8UKJcQ:e:1759093121:634974688087057:100089620928913:ARYyOAh63uQLhDpqOdk\n4::aW1hZ2UvcG5n:ARZW8t9-cBNjpdmxV5Z9wcRAMhfmw4ATpJcJiHT0nY62hXq4ppOeBaTWaGI0IwX-twF2IkeKo-_MyW2pEDuBAE5vyw2oHTNgPZQkntclrgWMGg:e:1759093121:634974688087057:100089620928913:ARZE4NC5MrxnZUe5GRw` |
| `<HEADER_TYPE>`<br>_String_ | **Required if using a header.**<br>Header format. Values can be:<br>- documentation<br>- image<br>- location<br>- text<br>- video | `image` |
| `<PARAMETER_EXAMPLE_VALUE>`<br>_String_ | **Required if using a body component string that includes one or more parameters.**<br>Example parameter value. You must supply an example for each parameter defined in your body component string. | `Saturday` |
| `<PARAMETER_NAME>`<br>_String_ | **Required if using named parameters.**<br>Must be a unique string, composed of lowercase characters and underscores, wrapped in double curly brackets. | `{{day}}` |
| `<PHONE_BUTTON_LABEL_TEXT>`<br>_String_ | **Required if using a phone number button.**<br>Button label text.<br>Maximum 25 characters. Alphanumeric characters only. | `Change reservation` |
| `<PHONE_NUMBER>`<br>_String_ | **Required if using a phone number button component.**<br>Business phone number to be called in the WhatsApp user’s default phone app when tapped by the user.<br>Note that some countries have special phone numbers that have leading zeros after the country calling code (for example, +55-0-955-585-95436). If you assign one of these numbers to the button, the leading zero will be stripped from the number. If your number will not work without the leading zero, assign an alternate number to the button, or add the number as message<br>Maximum 20 characters. Alphanumeric characters only. | `15550051310` |
| `<QUICK_REPLY_BUTTON_LABEL_TEXT>` | **Required if using a quick-reply button.**<br>Button label text.<br>Maximum 25 characters. Alphanumeric characters only. | `Cancel reservation` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>[Template language code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name. Must be unique, unless existing templates with the same name have a different template language.<br>Maximum 512 characters. Lowercase, alphanumeric characters and underscores only. | `reservation_confirmation` |
| `<URL>`<br>_String_ | **Required if including a URL button.**<br>URL to be loaded in WhatsApp user’s default web browser when tapped. | `https://www.luckyshrubeater.com/reservations` |
| `<URL_BUTTON_LABEL_TEXT>`<br>_String_ | **Required if using a URL button.**<br>Button label text.<br>Maximum 25 characters. Alphanumeric characters only. | `Change reservation` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>` | **Required.**<br>WhatsApp Business account ID. | `546151681022936` |

### Response syntax

Upon success:

```
{
  "id": "<TEMPLATE_ID>",
  "status": "<TEMPLATE_STATUS>",
  "category": "<TEMPLATE_CATEGORY>"
}
```

### Response parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<TEMPLATE_CATEGORY>` | [Template category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization). | `UTILITY` |
| `<TEMPLATE_ID>` | Template ID. | `546151681022936` |
| `<TEMPLATE_STATUS>` | [Template status](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-status). | `PENDING` |

### Example request

This example request creates a utility template with:

- an image header component
- a body component with a string that has 4 named parameters
- a footer component
- a URL button component
- a phone number button component
- a quick-reply button component

```
curl 'https://graph.facebook.com/v23.0/102290129340398/message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "reservation_confirmation",
  "language": "en_US",
  "category": "utility",
  "parameter_format": "named",
  "components": [\
    {\
      "type": "header",\
      "format": "image",\
      "example": {\
        "header_handle": [\
          "4::aW..."\
        ]\
      }\
    },\
    {\
      "type": "body",\
      "text": "*You're all set!*\n\nYour reservation for {{number_of_guests}} at Lucky Shrub Eatery on {{day}}, {{date}}, at {{time}}, is confirmed. See you then!",\
      "example": {\
        "body_text_named_params": [\
          {\
            "param_name": "number_of_guests",\
            "example": "4"\
          },\
          {\
            "param_name": "day",\
            "example": "Saturday"\
          },\
          {\
            "param_name": "date",\
            "example": "August 30th, 2025"\
          },\
          {\
            "param_name": "time",\
            "example": "7:30 pm"\
          }\
        ]\
      }\
    },\
    {\
      "type": "footer",\
      "text": "Lucky Shrub Eatery: The Luckiest Eatery in Town!"\
    },\
    {\
      "type": "buttons",\
      "buttons": [\
        {\
          "type": "url",\
          "text": "Change reservation",\
          "url": "https://www.luckyshrubeater.com/reservations"\
        },\
        {\
          "type": "phone_number",\
          "text": "Call us",\
          "phone_number": "+15550051310"\
        },\
        {\
          "type": "quick_reply",\
          "text": "Cancel reservation"\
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
  "category": "UTILITY"
}
```

## Send a utility template

### Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an approved utility template in template message.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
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
\
      <!-- Only required if the template uses a media header component -->\
      {\
        "type": "header",\
        "parameters": [\
          {\
            "type": "<MEDIA_HEADER_TYPE>",\
            "<MEDIA_HEADER_TYPE>": {\
              "id": "<MEDIA_HEADER_ASSET_ID>"\
            }\
          }\
        ]\
      },\
\
      <!-- Only required if the template uses body component parameters -->\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "<NAMED_PARAM_TYPE>",\
            "parameter_name": "<NAMED_PARAM_NAME>",\
            "text": "<NAMED_PARAM_VALUE>"\
          },\
\
          <!-- Additional parameters values would follow, if needed -->\
\
        ]\
      }\
    ]
  }
}'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>API version. If omitted, defaults to the newest API version available to your app. | v27.0 |
| `<MEDIA_HEADER_ASSET_ID>`<br>_String_ | **Required if template uses a media header component.** | `2871834006348767` |
| `<MEDIA_HEADER_TYPE>`<br>_String_ | **Required if template uses a media header component.**<br>Media header type. Values can be:<br>- document<br>- image<br>- video<br>Note that this placeholder appears twice in the request syntax above. | `image` |
| `<NAMED_PARAM_NAME>` | **Required if template uses body component parameters.**<br>Name of parameter as defined in the template body component text string. | `number_of_guests` |
| `<NAMED_PARAM_TYPE>` | **Required if template uses body component parameters.**<br>Parameter type. Set to text. | `text` |
| `<NAMED_PARAM_VALUE>` | **Required if template uses body component parameters.**<br>Parameter value. | `4` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | **Required.**<br>[Template language code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name. Must be unique, unless existing templates with the same name have a different template language.<br>Maximum 512 characters. Lowercase, alphanumeric characters and underscores only. | `reservation_confirmation` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>` | **Required.**<br>Messaging account ID. | `546151681022936` |
| `<WHATSAPP_USER_PHONE_NUMBER>` | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

### Response syntax

Upon success:

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "<WHATSAPP_USER_PHONE_NUMBER>",\
      "wa_id": "<WHATSAPP_USER_ID>"\
    }\
  ],
  "messages": [\
    {\
      "id": "<WHATSAPP_MESSAGE_ID>",\
      "message_status": "<PACING_STATUS>"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

### Response parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<PACING_STATUS>` | [Template pacing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-pacing) status. | `accepted` |
| `<WHATSAPP_MESSAGE_ID>` | WhatsApp Message ID.<br>This ID is included in status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks for delivery status purposes. | `wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBJBRkJENzExMTRFRjk2NTI1OTEA` |
| `<WHATSAPP_USER_ID>` | WhatsApp user’s WhatsApp ID. May not match input value. | `16505551234` |
| `<WHATSAPP_USER_PHONE_NUMBER>` | WhatsApp user’s WhatsApp phone number. May not match wa\_id value. | `16505551234` |

### Example request

This is an example request that sends the template created in the example template creation request above.

```
curl 'https://graph.facebook.com/v23.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "16505551234",
  "type": "template",
  "template": {
    "name": "reservation_confirmation",
    "language": {
      "code": "en_US"
    },
    "components": [\
      {\
        "type": "header",\
        "parameters": [\
          {\
            "type": "image",\
            "image": {\
              "id": "2871834006348767"\
            }\
          }\
        ]\
      },\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "parameter_name": "number_of_guests",\
            "text": "4"\
          },\
          {\
            "type": "text",\
            "parameter_name": "day",\
            "text": "Saturday"\
          },\
          {\
            "type": "text",\
            "parameter_name": "date",\
            "text": "August 30th, 2025"\
          },\
          {\
            "type": "text",\
            "parameter_name": "time",\
            "text": "7:30 pm"\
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
      "input": "16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBJBRkJENzExMTRFRjk2NTI1OTEA",\
      "message_status": "accepted"\
    }\
  ]
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *