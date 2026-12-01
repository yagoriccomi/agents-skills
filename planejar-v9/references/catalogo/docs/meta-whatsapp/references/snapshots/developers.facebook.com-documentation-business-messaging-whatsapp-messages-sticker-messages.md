WhatsApp Business Platform

Was this helpful?

# Sticker messages

Updated: Jun 24, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/sticker-messages.md)

Sticker messages display animated or static sticker images in a WhatsApp message.

![WhatsApp message showing an animated sticker delivered to a user](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441292863_1203428507688350_9164958282076997505_n.png?_nc_cat=103&ccb=1-7&_nc_sid=e280be&_nc_ohc=Ksapu7JYSyQQ7kNvwF8q_2y&_nc_oc=AdrU7v2txhpm_fRRkUMvwukp9niVEynVYijGJWQT9ZDLW1YICj5JE_g1dTZ4jf-5Jis&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=IE7TXiXqGTMreXnE_UFmDQ&_nc_ss=7b289&oh=00_AQAFxfhMFCd9IJRlbZisZBeGHFZ4UCNw25saqFcEYBlFQg&oe=6A6FC6BC)

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a sticker message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "sticker",
  "sticker": {
    "id": "<MEDIA_ID>", <!-- Only if using uploaded media -->
    "link": "<MEDIA_URL>", <!-- Only if using hosted media (not recommended) -->
  }
}'
```

### Post body parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `<ACCESS_TOKEN>` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v25.0 |
| `<MEDIA_ID>`<br>_String_ | **Required if using uploaded media, otherwise omit.**<br>ID of the [uploaded media asset](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media). | `1013859600285441` |
| `<MEDIA_URL>`<br>_String_ | **Required if using hosted media, otherwise omit.**<br>URL of the media asset hosted on your public server. For better performance, we recommend using `id` and an [uploaded media asset ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media) instead. | `https://www.luckyshrub.com/assets/animated-smiling-plant.webp` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required.**<br>WhatsApp user phone number. | `+16505551234` |

## Supported sticker formats

WhatsApp supports the following sticker file formats and size limits for sticker messages.

| Sticker Type | Extension | MIME Type | Max Size |
| --- | --- | --- | --- |
| Animated sticker | .webp | image/webp | 500 KB |
| Static sticker | .webp | image/webp | 100 KB |

## Example request

Example request to send an animated sticker image to a WhatsApp user.

```
curl 'https://graph.facebook.com/v25.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "sticker",
  "sticker": {
    "id" : "798882015472548"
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

## Error handling

A request fails if the `<MEDIA_ID>` is invalid or has expired, if the sticker isn’t a supported WebP type, or if the file exceeds the maximum size listed in [Supported sticker formats](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/sticker-messages#supported-sticker-formats). When a request fails, the API returns an error response instead of a message ID.

For the full list of error codes and recommended handling, see [WhatsApp Cloud API error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *