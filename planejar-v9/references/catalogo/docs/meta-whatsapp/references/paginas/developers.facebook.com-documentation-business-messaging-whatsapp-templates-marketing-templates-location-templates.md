<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/location-templates -->
WhatsApp Business Platform

Was this helpful?

# Location templates (marketing templates) - WhatsApp

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/location-templates.md)

You can send marketing location template messages that include a map header that displays a specific location. When a WhatsApp user taps the map, their default map app opens to those coordinates. Location templates are useful for promoting store openings, event invitations, pop-up shops, and other location-based promotions.

Categorize a location template as either `MARKETING` or `UTILITY`. This page demonstrates creating and sending a location template with the `MARKETING` category. See [utility location templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/utility-templates/location-templates/) for a utility example.

WhatsApp does not support real-time locations. Specify the location at send time, not at template creation time.

![A marketing location template message in WhatsApp showing a map header with a pinned store location, body text with customer name and discount parameters, a footer, and a quick reply button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/690742846_2366596883862056_5170819522180643394_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=lSqX7yAx5fEQ7kNvwFXKj41&_nc_oc=AdqyLHJiIRBjtw3E3i93kpQrg1xP5Bs3uZBFAU6zUIg8PVVeFgVpZ8ZWtWL3VpILTh0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=sxqBNix6NYLBKcaxG2CrcA&_nc_ss=7b289&oh=00_AQRG-QcJGs0bRpF6Lz2AQoG0x-52S55FSPR5yEpRQXkTNA&oe=6B18AEE7)

## Limitations

- Only templates categorized as `UTILITY` or `MARKETING` can include a location header
- Real-time locations are not supported
- The location (latitude, longitude, name, address) is specified at send time, not at template creation time

## Create a location template

Use the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api) to [create a location template](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates).

### Supported components

Location templates support the following components:

- 1 location header ( **required**)
- 1 body ( **required**; supports named parameters)
- 1 footer (optional)
- Buttons (optional)

### Request syntax

```
curl -X POST \
  'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "<TEMPLATE_NAME>",
    "language": "<TEMPLATE_LANGUAGE>",
    "category": "MARKETING",
    "parameter_format": "named",
    "components": [\
      {\
        "type": "header",\
        "format": "location"\
      },\
      {\
        "type": "body",\
        "text": "<BODY_TEXT>",\
        "example": {\
          "body_text_named_params": [\
            {\
              "param_name": "<BODY_PARAM_NAME>",\
              "example": "<BODY_PARAM_EXAMPLE>"\
            }\
          ]\
        }\
      },\
      {\
        "type": "footer",\
        "text": "<FOOTER_TEXT>"\
      }\
    ]
}'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BODY_PARAM_EXAMPLE>`<br>_String_ | **Required if body text contains named parameters.**<br>Example value for the named parameter. You must supply one example for each parameter in your body text. | `Lisa` |
| `<BODY_PARAM_NAME>`<br>_String_ | **Required if body text contains named parameters.**<br>Name of the parameter, matching the placeholder in the body text. | `customer_name` |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Body text string. Supports named parameters in `{{parameter_name}}` format.<br>Maximum 1024 characters. | `Hi {{customer_name}}! We are opening a new store near you. Visit us on opening day for {{discount}} off your first purchase!` |
| `<FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Footer text. Maximum 60 characters. | `Reply STOP to unsubscribe.` |
| `<TEMPLATE_LANGUAGE>`<br>_Enum_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Template name.<br>Maximum 512 characters. | `store_grand_opening` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | **Required.**<br>Messaging account ID. | `106540352242922` |

### Example request

Create a marketing template with a location header, body with named parameters, footer, and a quick reply button:

```
curl -X POST \
  'https://graph.facebook.com/v27.0/106540352242922/message_templates' \
  -H 'Authorization: Bearer EAAJB...' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "store_grand_opening",
    "language": "en_US",
    "category": "MARKETING",
    "parameter_format": "named",
    "components": [\
      {\
        "type": "HEADER",\
        "format": "LOCATION"\
      },\
      {\
        "type": "BODY",\
        "text": "Hi {{customer_name}}! We are opening a new store near you. Visit us on opening day for {{discount}} off your first purchase!",\
        "example": {\
          "body_text_named_params": [\
            {\
              "param_name": "customer_name",\
              "example": "Lisa"\
            },\
            {\
              "param_name": "discount",\
              "example": "20%"\
            }\
          ]\
        }\
      },\
      {\
        "type": "FOOTER",\
        "text": "Reply STOP to unsubscribe."\
      },\
      {\
        "type": "BUTTONS",\
        "buttons": [\
          {\
            "type": "QUICK_REPLY",\
            "text": "Unsubscribe from Promos"\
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

## Send a location template

Call the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) to [send an approved location template](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) in a template message. You must specify the location coordinates at send time in the header component.

### Request syntax

```
curl -X POST \
  'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "recipient_type": "individual",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "type": "template",
    "template": {
      "name": "<TEMPLATE_NAME>",
      "language": {
        "policy": "deterministic",
        "code": "<TEMPLATE_LANGUAGE_CODE>"
      },
      "components": [\
        {\
          "type": "header",\
          "parameters": [\
            {\
              "type": "location",\
              "location": {\
                "latitude": "<LOCATION_LATITUDE>",\
                "longitude": "<LOCATION_LONGITUDE>",\
                "name": "<LOCATION_NAME>",\
                "address": "<LOCATION_ADDRESS>"\
              }\
            }\
          ]\
        },\
        {\
          "type": "body",\
          "parameters": [\
            {\
              "type": "text",\
              "parameter_name": "<BODY_PARAM_NAME>",\
              "text": "<BODY_PARAM_VALUE>"\
            }\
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
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BODY_PARAM_NAME>`<br>_String_ | **Required if the template body uses named parameters.**<br>Name of the parameter to replace in the template body. | `customer_name` |
| `<BODY_PARAM_VALUE>`<br>_String_ | **Required if the template body uses named parameters.**<br>Value to substitute for the named parameter. | `Maria` |
| `<LOCATION_ADDRESS>`<br>_String_ | **Optional.**<br>Location address. | `3250 Ocean Park Blvd, Santa Monica, CA 90405` |
| `<LOCATION_LATITUDE>`<br>_String_ | **Required.**<br>Location latitude in decimal degrees. | `34.01881798498779` |
| `<LOCATION_LONGITUDE>`<br>_String_ | **Required.**<br>Location longitude in decimal degrees. | `-118.46708679200001` |
| `<LOCATION_NAME>`<br>_String_ | **Optional.**<br>Location name. | `Lucky Shrub - Santa Monica` |
| `<TEMPLATE_LANGUAGE_CODE>`<br>_Enum_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en_US` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Name of the template to send. | `store_grand_opening` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

### Example request

Send the template [created in the example request above](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/location-templates/#example-request). You provide the location coordinates and body parameter values at send time. Note that the send-time values differ from the creation-time example values to demonstrate that they are independent.

```
curl -X POST \
  'https://graph.facebook.com/v27.0/106540352242922/messages' \
  -H 'Authorization: Bearer EAAJB...' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "recipient_type": "individual",
    "to": "+16505551234",
    "type": "template",
    "template": {
      "name": "store_grand_opening",
      "language": {
        "policy": "deterministic",
        "code": "en_US"
      },
      "components": [\
        {\
          "type": "header",\
          "parameters": [\
            {\
              "type": "location",\
              "location": {\
                "latitude": "34.01881798498779",\
                "longitude": "-118.46708679200001",\
                "name": "Lucky Shrub - Santa Monica",\
                "address": "3250 Ocean Park Blvd, Santa Monica, CA 90405"\
              }\
            }\
          ]\
        },\
        {\
          "type": "body",\
          "parameters": [\
            {\
              "type": "text",\
              "parameter_name": "customer_name",\
              "text": "Maria"\
            },\
            {\
              "type": "text",\
              "parameter_name": "discount",\
              "text": "15%"\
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
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *