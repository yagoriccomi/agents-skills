WhatsApp Business Platform

Was this helpful?

# Interactive list messages

Updated: Jul 2, 2026

Interactive list messages allow you to present WhatsApp users with a list of options to choose from (options are defined as rows in the request payload):

![WhatsApp interactive list message with callouts labeling the header, body, footer, and button text](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/439906651_815131396632137_2393939757123941379_n.png?_nc_cat=106&ccb=1-7&_nc_sid=e280be&_nc_ohc=DX8RR4REuDEQ7kNvwGB_6N9&_nc_oc=Adp-PqHKHm94eCjwIL6EIbSNt8q3cJGJqJHWFSuYnaipqXuRJSJ9h7BSxShjHEPFPTo&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=HYI5TEIOfIQLfixoznHpIw&_nc_ss=7b289&oh=00_AQArTw39AzghR82TaoMgwLRVM3X4tETEO5BrjYb4zf8dUg&oe=6A6FC211)

When a user taps the button in the message, WhatsApp displays a modal that lists the available options:

![Interactive list message modal of shipping options with callouts labeling the section title, row title, and row description](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/440772174_1215031642793437_4263879536705453309_n.png?_nc_cat=109&ccb=1-7&_nc_sid=e280be&_nc_ohc=2W8PTRsz7-kQ7kNvwGkJ-P4&_nc_oc=Adq5oEbTeWJq5RwRqY_wPr0fe-lA5tGVqG7qtV4dBjWzfDqNZMyfBu-g1vnTJepG9c4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=HYI5TEIOfIQLfixoznHpIw&_nc_ss=7b289&oh=00_AQBlsHE_dMF9b70b7lwrGNtRCpu_i0onUC2VCHNYtJfSXQ&oe=6A6FE383)

Users can then choose one option, and WhatsApp sends their selection as a reply:

![WhatsApp chat showing the interactive list message followed by the user reply with their selected option](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/440751989_956441365805448_2344471884869029846_n.png?_nc_cat=106&ccb=1-7&_nc_sid=e280be&_nc_ohc=hG96VU4GXRAQ7kNvwE_B4AK&_nc_oc=Adoi7WH8E2nqOSrRQu_ekbWiu6G_N72f2tlBmwMKy2LZnXSsTO9ffWrc_kRJdz6u5IM&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=HYI5TEIOfIQLfixoznHpIw&_nc_ss=7b289&oh=00_AQDpVwjsM0gfiAlJg67ZUrOcR25XD89TqdMEBrM4ejwaIw&oe=6A6FC413)

Selecting an option triggers a messages webhook that identifies the option the user selected.

Interactive list messages support up to 10 sections, with up to 10 rows for all sections combined, and can include an optional header and footer.

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an interactive list message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "list",
    "header": {
      "type": "text",
      "text": "<MESSAGE_HEADER_TEXT>"
    },
    "body": {
      "text": "<MESSAGE_BODY_TEXT>"
    },
    "footer": {
      "text": "<MESSAGE_FOOTER_TEXT>"
    },
    "action": {
      "button": "<BUTTON_TEXT>",
      "sections": [\
        {\
          "title": "<SECTION_TITLE_TEXT>",\
          "rows": [\
            {\
              "id": "<ROW_ID>",\
              "title": "<ROW_TITLE_TEXT>",\
              "description": "<ROW_DESCRIPTION_TEXT>"\
            }\
            <!-- Additional rows would go here -->\
          ]\
        }\
        <!-- Additional sections would go here -->\
      ]
    }
  }
}'
```

## Request parameters

| Placeholder | Description | Sample value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `<ACCESS_TOKEN>` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v25.0 |
| `<BUTTON_TEXT>`<br>_String_ | **Required.**<br>Button label text. When tapped, the button reveals rows that the WhatsApp user can select. Supports a single button.<br>Maximum 20 characters. | `Shipping Options` |
| `<MESSAGE_BODY_TEXT>`<br>_String_ | **Required.**<br>Message body text. Supports URLs.<br>Maximum 4096 characters. | `Which shipping option do you prefer?` |
| `<MESSAGE_FOOTER_TEXT>`<br>_String_ | **Optional.**<br>Message footer text.<br>Maximum 60 characters. | `Lucky Shrub: Your gateway to succulents™` |
| `<MESSAGE_HEADER_TEXT>`<br>_String_ | **Optional.**<br>The `header` object is optional. Supports `text` header type only.<br>Maximum 60 characters. | `Choose Shipping Option` |
| `<ROW_DESCRIPTION_TEXT>`<br>_String_ | **Optional.**<br>Row description.<br>Maximum 72 characters. | `Next Day to 2 Days` |
| `<ROW_ID>`<br>_String_ | **Required.**<br>Arbitrary string identifying the row. WhatsApp includes this row ID in the webhook payload when the user submits a selection.<br>At least one row is required. Supports up to 10 rows.<br>Maximum 200 characters. | `priority_express` |
| `<ROW_TITLE_TEXT>`<br>_String_ | **Required.**<br>Row title. At least 1 row is required. Supports up to 10 rows.<br>Maximum 24 characters. | `Priority Mail Express` |
| `<SECTION_TITLE_TEXT>`<br>_String_ | **Required.**<br>Section title text. At least 1 section is required. Supports up to 10 sections.<br>Maximum 24 characters. | `I want it ASAP!` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required.**<br>WhatsApp user phone number. | `+16505551234` |

## Example request

Example request to send an interactive list message with a header, body, footer, and two sections containing two rows each.

```
curl 'https://graph.facebook.com/v25.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "interactive",
  "interactive": {
    "type": "list",
    "header": {
      "type": "text",
      "text": "Choose Shipping Option"
    },
    "body": {
      "text": "Which shipping option do you prefer?"
    },
    "footer": {
      "text": "Lucky Shrub: Your gateway to succulents™"
    },
    "action": {
      "button": "Shipping Options",
      "sections": [\
        {\
          "title": "I want it ASAP!",\
          "rows": [\
            {\
              "id": "priority_express",\
              "title": "Priority Mail Express",\
              "description": "Next Day to 2 Days"\
            },\
            {\
              "id": "priority_mail",\
              "title": "Priority Mail",\
              "description": "1–3 Days"\
            }\
          ]\
        },\
        {\
          "title": "I can wait a bit",\
          "rows": [\
            {\
              "id": "usps_ground_advantage",\
              "title": "USPS Ground Advantage",\
              "description": "2–5 Days"\
            },\
            {\
              "id": "media_mail",\
              "title": "Media Mail",\
              "description": "2–8 Days"\
            }\
          ]\
        }\
      ]
    }
  }
}'
```

## Example response

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

## Webhooks

When a WhatsApp user selects an option and sends their message, WhatsApp triggers a **messages** webhook identifying the ID (`id`) of the option they chose.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "contacts": [\
              {\
                "profile": {\
                  "name": "Pablo Morales"\
                },\
                "wa_id": "16505551234"\
              }\
            ],\
            "messages": [\
              {\
                "context": {\
                  "from": "15550783881",\
                  "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBIwMjg0RkMxOEMyMkNEQUFFRDgA"\
                },\
                "from": "16505551234",\
                "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgASGBQzQTZDMzFGRUFBQjlDMzIzMzlEQwA=",\
                "timestamp": "1712595443",\
                "type": "interactive",\
                "interactive": {\
                  "type": "list_reply",\
                  "list_reply": {\
                    "id": "priority_express",\
                    "title": "Priority Mail Express",\
                    "description": "Next Day to 2 Days"\
                  }\
                }\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *