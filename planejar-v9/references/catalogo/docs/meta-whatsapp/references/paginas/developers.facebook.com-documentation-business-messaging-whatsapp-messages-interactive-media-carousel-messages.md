<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-media-carousel-messages -->
WhatsApp Business Platform

Was this helpful?

# Interactive media carousel messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-media-carousel-messages.md)

Interactive media carousel messages display a set of horizontally scrollable media cards. Each card can display an image or video header, body text, and either quick-reply buttons or a URL button.

For example, this is an interactive media card carousel message showing three cards in a scrollable area (highlighted by a dotted rectangle), each with an image header, body text, and URL button:

![Annotated interactive media carousel message with three plant cards labeling body text, card header, card body text, and URL button](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/600343323_2167777830292496_5403577751834566910_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=EPlpLEQflD8Q7kNvwEwHB-J&_nc_oc=AdpQ63U2kTP3T17jiWhzwIrjHCABc5uDlkDvrtKrS4PAI3JPXjd78sM3qYmAaIwZfcM&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=w_Vu3gph65J_1KfaCX5HGg&_nc_ss=7b289&oh=00_AQQE-UxUxXo6GzNIaZty-jXNmQPRSiMR4CchVFv8BptpLg&oe=6B16DEB9)

This is the same message, but using quick-reply buttons instead of URL buttons:

![Interactive media carousel message with three plant cards, each showing two quick-reply buttons labeled Learn more and Add to favorites](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/600325826_4096765807302684_4781899173713977844_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=kGUaGYcsSm4Q7kNvwE6V6lt&_nc_oc=AdoW0BXPKQ_nUPYoKp8j49OxyQonkvXlAEvad2vYo8TwBl_bnPqJ0Jo766fFE86KtJo&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=w_Vu3gph65J_1KfaCX5HGg&_nc_ss=7b289&oh=00_AQQNwqmpUSC9QcibaQ4XoR-Ko69nt3XWNubK8TqtM6c3tQ&oe=6B16D820)

## Components

- Messages must include between 2 and 10 cards.
- Main message body text is required.
- Main message headers, footers, and interactive components are not supported.
- Cards must include either an image or video header. Other header types are not supported.
- Card body text is optional.
- Cards must include either one URL button, or one or more quick-reply buttons. Button types and numbers must match across all cards (for example, if you define a card with 2 quick-reply buttons, all cards must define exactly 2 quick-reply buttons).

## Request syntax

```
curl 'https://graph.facebook.com/<API_VERSION>/<BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<USER_PHONE_NUMBER>",
  "type": "interactive",
  "interactive": {
    "type": "carousel",
    "body": {
      "text": "<MESSAGE_BODY_TEXT>"
    },
    "action": {

      <!-- First card object -->
      "cards": [\
        {\
          "card_index": <CARD_INDEX>,\
          "type": "cta_url",\
          "header": {\
            "type": "<HEADER_TYPE>",\
            "<HEADER_TYPE>": {\
              "link": "<MEDIA_ASSET_URL>"\
            }\
          },\
\
          <!-- Card body text is optional -->\
          "body": {\
            "text": "<CARD_BODY_TEXT>"\
          },\
\
          "action": {\
            <!-- Only if using a URL button -->\
            "name": "cta_url",\
            "parameters": {\
              "display_text": "<URL_BUTTON_LABEL>",\
              "url": "<URL_BUTTON_URL>"\
            }\
            <!-- Only if using one or more quick-reply buttons -->\
            "buttons": [\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "<QUICK_REPLY_BUTTON_ID>",\
                  "title": "<QUICK_REPLY_BUTTON_LABEL>"\
                }\
              },\
              <!-- Additional quick-reply buttons would follow -->\
          }\
        },\
        <!-- Additional card objects would follow -->\
      ]\
    }\
  }\
}'\
```\
\
## Request parameters\
\
| Placeholder | Description | Example value |\
| --- | --- | --- |\
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>Access token. | `EAAJB...` |\
| `<API_VERSION>`<br>_String_ | **Optional.**<br>API version. | `v23.0` |\
| `<BUSINESS_PHONE_NUMBER_ID>`<br>_Integer_ | **Required.**<br>Business phone number ID. | `106540352242922` |\
| `<CARD_BODY_TEXT>`<br>_String_ | **Optional.**<br>Card body text. Max 160 characters, and up to 2 line breaks. | `*Blue Echeveria*\n\nA rosette-shaped succulent with powdery blue leaves, perfect for brightening up any space.` |\
| `<CARD_INDEX>`<br>_Integer_ | **Required.**<br>Zero-index card index. Cards will appear left to right in scrollable view, starting from 0. | `0` |\
| `<HEADER_TYPE>`<br>_String_ | **Required.**<br>Header type. Value can be: <br>`image` — Indicates a card image header. <br>`video` — Indicates a card video header. <br>See [Supported media types](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media). | `image` |\
| `<MEDIA_ASSET_URL>`<br>_String_ | **Required.**<br>Publicly available media asset URL. | `https://www.luckyshrub.com/assets/blue-echeveria.jpeg` |\
| `<MESSAGE_BODY_TEXT>`<br>_String_ | **Required.**<br>Main message body text. Maximum 1024 characters. | `Of course! Here are three of our latest arrivals, each under $25:` |\
| `<QUICK_REPLY_BUTTON_ID>`<br>_String_ | **Required if using a quick-reply button.**<br>Quick-reply button ID. Maximum 256 characters. | `learn-blue-echeveria` |\
| `<QUICK_REPLY_BUTTON_LABEL>`<br>_String_ | **Required if using a quick-reply button.**<br>Quick-reply button label text. Maximum 20 characters. | `Learn more` |\
| `<URL_BUTTON_LABEL>`<br>_String_ | **Required if using a URL button.**<br>URL button label text. Maximum 20 characters. | `Buy now` |\
| `<URL_BUTTON_URL>`<br>_String_ | **Required if using a URL button.**<br>URL to load in the device’s default web browser when tapped by the user. | `https://shop.luckyshrub.com/latest/blue-echeveria` |\
| `<USER_PHONE_NUMBER>`<br>_String_ | **Required unless using `recipient`.**<br>WhatsApp user phone number. | `16505551234` |\
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |\
\
## Example requests\
\
### URL buttons example\
\
This example request sends a media carousel message composed of 3 cards, each with an image header, card body text, and a URL button.\
\
```\
curl 'https://graph.facebook.com/v23.0/106540352242922/messages' \\
-H 'Content-Type: application/json' \\
-H 'Authorization: Bearer EAAJB...' \\
-d '\
{\
  "messaging_product": "whatsapp",\
  "recipient_type": "individual",\
  "to": "16505551234",\
  "type": "interactive",\
  "interactive": {\
    "type": "carousel",\
    "body": {\
      "text": "Of course! Here are three of our latest arrivals, each under $25:"\
    },\
    "action": {\
      "cards": [\
        {\
          "card_index": 0,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/blue-echeveria.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Blue Echeveria*\n\nA rosette-shaped succulent with powdery blue leaves, perfect for brightening up any space."\
          },\
          "action": {\
            "name": "cta_url",\
            "parameters": {\
              "display_text": "Buy now",\
              "url": "https://shop.luckyshrub.com/latest/blue-echeveria"\
            }\
          }\
        },\
        {\
          "card_index": 1,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/zebra-haworthia.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Zebra Haworthia*\n\nStriking white stripes on deep green leaves give this compact succulent a bold, modern look."\
          },\
          "action": {\
            "name": "cta_url",\
            "parameters": {\
              "display_text": "Buy now",\
              "url": "https://shop.luckyshrub.com/latest/zebra-haworthia"\
            }\
          }\
        },\
        {\
          "card_index": 2,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/panda-plant.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Panda Plant*\n\nSoft, fuzzy leaves with chocolate-brown edges—adorable and easy to care for."\
          },\
          "action": {\
            "name": "cta_url",\
            "parameters": {\
              "display_text": "Buy now",\
              "url": "https://shop.luckyshrub.com/latest/panda-plant"\
            }\
          }\
        }\
      ]\
    }\
  }\
}'\
```\
\
### Quick-reply buttons example\
\
This example request sends a media carousel message composed of 3 cards, each with an image header, card body text, and two quick-reply buttons.\
\
```\
curl 'https://graph.facebook.com/v23.0/106540352242922/messages' \\
-H 'Content-Type: application/json' \\
-H 'Authorization: Bearer EAAJB...' \\
-d '\
{\
  "messaging_product": "whatsapp",\
  "recipient_type": "individual",\
  "to": "16505551234",\
  "type": "interactive",\
  "interactive": {\
    "type": "carousel",\
    "body": {\
      "text": "Of course! Here are three of our latest arrivals, each under $25:"\
    },\
    "action": {\
      "cards": [\
        {\
          "card_index": 0,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/blue-echeveria.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Blue Echeveria*\n\nA rosette-shaped succulent with powdery blue leaves, perfect for brightening up any space."\
          },\
          "action": {\
            "buttons": [\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "learn-blue-echeveria",\
                  "title": "Learn more"\
                }\
              },\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "fav-blue-echeveria",\
                  "title": "Add to favorites"\
                }\
              }\
            ]\
          }\
        },\
        {\
          "card_index": 1,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/zebra-haworthia.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Zebra Haworthia*\n\nStriking white stripes on deep green leaves give this compact succulent a bold, modern look."\
          },\
          "action": {\
            "buttons": [\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "learn-zebra-haworthia",\
                  "title": "Learn more"\
                }\
              },\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "fav-zebra-haworthia",\
                  "title": "Add to favorites"\
                }\
              }\
            ]\
          }\
        },\
        {\
          "card_index": 2,\
          "type": "cta_url",\
          "header": {\
            "type": "image",\
            "image": {\
              "link": "https://www.luckyshrub.com/assets/panda-plant.jpeg"\
            }\
          },\
          "body": {\
            "text": "*Panda Plant*\n\nSoft, fuzzy leaves with chocolate-brown edges—adorable and easy to care for."\
          },\
          "action": {\
            "buttons": [\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "learn-panda-plant",\
                  "title": "Learn more"\
                }\
              },\
              {\
                "type": "quick_reply",\
                "quick_reply": {\
                  "id": "fav-panda-plant",\
                  "title": "Add to favorites"\
                }\
              }\
            ]\
          }\
        }\
      ]\
    }\
  }\
}'\
```\
\
## Example response\
\
```\
{\
  "messaging_product": "whatsapp",\
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],\
  "messages": [\
    {\
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]\
}\
```\
\
If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).\
\
Did you find this page helpful?\
\
![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)\
\
![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)\
\
* * *