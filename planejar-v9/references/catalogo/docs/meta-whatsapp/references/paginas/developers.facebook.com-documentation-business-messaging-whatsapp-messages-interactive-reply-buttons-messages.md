<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-reply-buttons-messages -->
WhatsApp Business Platform

Was this helpful?

# Interactive reply buttons messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-reply-buttons-messages.md)

Interactive reply buttons messages allow you to send up to three predefined replies for users to choose from.

![WhatsApp interactive reply buttons message labeled with header image, body text, footer text, and two reply buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/440749535_402938502645501_9105062754221017983_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=xqVFX7iN6_UQ7kNvwHL3EeA&_nc_oc=AdpBfa1QVhsR_MFChaoZOpKewBVgzeKftRq6-pD0s1OFnQ-FMIi3xWTqjgcMsbOOCyE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=0OvNqAouopj1D8N6E9JkFA&_nc_ss=7b289&oh=00_AQSkazFwfxX2hpfGnT5UQzXyCNNhwBR5IE6U_YecftmwuA&oe=6B1920F1)

Users can respond to a message by selecting one of the predefined buttons, which triggers a messages webhook describing their selection.

![WhatsApp interactive reply buttons message with Change and Cancel buttons, and the user tapping Change as a reply](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/440803070_1108181003739406_7014741695346688945_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=cfcHDMkrzm4Q7kNvwGwtz6K&_nc_oc=Adok9qNw5bEGp1BvIOI4UoAiQDd0uvFEsjuxEQopsdTrDQjrKS-yIr-SqaCtiuMRNIE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=0OvNqAouopj1D8N6E9JkFA&_nc_ss=7b289&oh=00_AQRqU0F8vr6beR0L18HcsCXAf9q9SfoOrx8UH-M6ZHkASw&oe=6B192A86)

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an interactive reply buttons message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "button",
    "header": {<MESSAGE_HEADER>},
    "body": {
      "text": "<BODY_TEXT>"
    },
    "footer": {
      "text": "<FOOTER_TEXT>"
    },
    "action": {
      "buttons": [\
        {\
          "type": "reply",\
          "reply": {\
            "id": "<BUTTON_ID>",\
            "title": "<BUTTON_LABEL_TEXT>"\
          }\
        }\
        <!-- Additional buttons would go here (maximum 3) -->\
      ]
    }
  }
}'
```

## Request parameters

| Placeholder | Description | Sample value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Body text. URLs are automatically hyperlinked.<br>Maximum 1024 characters. | `Hi Pablo! Your gardening workshop is scheduled for 9am tomorrow. Use the buttons if you need to reschedule. Thank you!` |
| `<BUTTON_ID>`<br>_String_ | **Required.**<br>A unique identifier for each button. Supports up to 3 buttons.<br>Maximum 256 characters. | `change-button` |
| `<BUTTON_LABEL_TEXT>`<br>_String_ | **Required.**<br>Button label text. Must be unique if using multiple buttons.<br>Maximum 20 characters. | `Change` |
| `<FOOTER_TEXT>`<br>_String_ | **Required if using a footer.**<br>Footer text. URLs are automatically hyperlinked.<br>Maximum 60 characters. | `Lucky Shrub: Your gateway to succulents!™` |
| `<MESSAGE_HEADER>`<br>_JSON Object_ | **Optional.**<br>Header content. Supports the following types:<br>- `document`<br>- `image`<br>- `text`<br>- `video`<br>Media assets can be sent using their [uploaded media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media)`id` or URL `link` (not recommended). | Image header example using uploaded media ID (same basic structure for all media types):<br>```<br>{<br>"type": "image",<br>"image": {<br>"id": "2762702990552401"<br>}<br>```<br>Image header example using hosted media:<br>```<br>{<br>"type": "image",<br>"image": {<br>"link": "https://www.luckyshrub.com/media/workshop-banner.png"<br>}<br>```<br>Text header example:<br>```<br>{<br>"type":"text",<br>"text": "Workshop Details"<br>}<br>``` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

## Example request

Example request to send an interactive reply buttons message with an image header, body text, footer text, and two reply buttons.

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "interactive",
  "interactive": {
    "type": "button",
    "header": {
      "type": "image",
      "image": {
        "id": "2762702990552401"
      }
    },
    "body": {
      "text": "Hi Pablo! Your gardening workshop is scheduled for 9am tomorrow. Use the buttons if you need to reschedule. Thank you!"
    },
    "footer": {
      "text": "Lucky Shrub: Your gateway to succulents!™"
    },
    "action": {
      "buttons": [\
        {\
          "type": "reply",\
          "reply": {\
            "id": "change-button",\
            "title": "Change"\
          }\
        },\
        {\
          "type": "reply",\
          "reply": {\
            "id": "cancel-button",\
            "title": "Cancel"\
          }\
        }\
      ]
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
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

## Webhooks

When a WhatsApp user taps on a reply button, WhatsApp triggers a **messages** webhook that describes their selection in a `button_reply` object:

```
"button_reply": {
  "id": "<BUTTON_ID>",
  "title": "<BUTTON_LABEL_TEXT>"
}
```

- `<BUTTON_ID>` — The button ID of the button tapped by the user.
- `<BUTTON_LABEL_TEXT>` — The button label text of the button tapped by the user.

### Example webhook

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "contacts": [\
              {\
                "profile": {\
                  "name": "Pablo Morales"\
                },\
                "wa_id": "16505551234"\
              }\
            ],\
            "messages": [\
              {\
                "context": {\
                  "from": "15550783881",\
                  "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBJBM0Y4RUU0RUNFQkFDMjYzQUMA"\
                },\
                "from": "16505551234",\
                "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgASGBQzQThBREYwNzc2RDc2QjA1QTIwMgA=",\
                "timestamp": "1714510003",\
                "type": "interactive",\
                "interactive": {\
                  "type": "button_reply",\
                  "button_reply": {\
                    "id": "change-button",\
                    "title": "Change"\
                  }\
                }\
              }\
            ]\
          },\
          "field": "messages"\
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