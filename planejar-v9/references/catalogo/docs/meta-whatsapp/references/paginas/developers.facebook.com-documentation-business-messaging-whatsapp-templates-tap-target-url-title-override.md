<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/tap-target-url-title-override -->
WhatsApp Business Platform

Was this helpful?

# Tap target title URL override

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/tap-target-url-title-override.md)

This document explains how to send approved message templates using the `tap_target_configuration` component within a template message. Tap target override enables image-based, text-based, and header-less message templates to function as interactive Call-to-Action URL buttons. The tap target buttons display a custom title and open the destination linked to the first URL button.

Your WhatsApp account (WAAC) must be fully verified and must consistently maintain high-quality standards to ensure compliance and access to this component.

![WhatsApp template message with a plant image header and an Offer Details tap target button, annotated tap target configuration and button type](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/520579996_716872931262110_1406523760843053750_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=lhNT-5FhC6QQ7kNvwGuDspZ&_nc_oc=AdoMcFntwOgmE8wOkm5A5eed5ICZfWgeZBApvPW7urrLrsW3FqIvqdJLOfwgbG_cjbI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=r_Sa5NWaw05qBuENJlUK0Q&_nc_ss=7b289&oh=00_AQTWN-AEJJ51RrMBSdHMGVikL3YYuElXwMzcMg-u6Mm9Ow&oe=6B18B0B5)

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a text message template to a WhatsApp user.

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
      "code": "<LANGUAGE_AND_LOCALE_CODE>"
    },
    "components": [\
      {\
        "type": "tap_target_configuration",\
        "parameters": [\
          {\
            "type": "tap_target_configuration",\
            "tap_target_configuration": [\
              {\
                "url": "<URL>",\
                "title": "<TITLE>"\
              }\
            ]\
          }\
        ]\
      },\
          <!-- Add additional components -->\
    ]
  }
}
```

### Request parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<LANGUAGE_AND_LOCAL_CODE>`<br>_String_ | **Required.**<br>Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en` |
| `<TEMPLATE_NAME>`<br>_String_ | **Required.**<br>Name of template. | `august_promotion` |
| `<TITLE>`<br>_String_ | **Required.**<br>URL Title. | `Offer Details!` |
| `<URL>`<br>_String_ | **Required.**<br>URL. | `https://www.luckyshrubs.com` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

## Example request

Example request to send a template message with the `tap_target_configuration` type.

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+1233214532",
  "type": "template",
  "template": {
    "name": "august_promotion",
    "language": {
      "code": "en"
    },
    "components": [\
      {\
        "type": "header",\
        "parameters": [\
          {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrubs.com"\
            }\
          }\
        ]\
      },\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "text": "Hello Andy..."\
          }\
        ]\
      },\
      {\
        "type": "tap_target_configuration",\
        "parameters": [\
          {\
            "type": "tap_target_configuration",\
            "tap_target_configuration": [\
              {\
                "url": "https://www.luckyshrubs.com/",\
                "title": "Offer Details"\
              }\
            ]\
          }\
        ]\
      }\
    ]
  }
}'
```

## Example response

The following is an example response from the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) after sending the `tap_target_configuration` template message.

```
{
   "messaging_product": "whatsapp",
   "contacts": [\
       {\
           "input": "+1233214532",\
           "wa_id": "1233214532"\
       }\
   ],
   "messages": [\
       {\
           "id": "wamid.HBgLMTMyMzI4NjU2NzgVAgARGBJBQzRBRDBEMDEwQzVBM0M0QkIA",\
           "message_status": "accepted"\
       }\
   ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *