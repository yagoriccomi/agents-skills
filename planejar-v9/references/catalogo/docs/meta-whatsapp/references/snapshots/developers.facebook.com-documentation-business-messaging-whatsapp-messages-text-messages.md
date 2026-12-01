WhatsApp Business Platform

Was this helpful?

# Text messages

Updated: Jul 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/text-messages.md)

Text messages are messages containing only a text body and an optional link preview.

![WhatsApp text message with labeled link preview card for Meta Quest 3 and body text containing a link](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/440742591_797870012016470_1123226266833971975_n.png?_nc_cat=106&ccb=1-7&_nc_sid=e280be&_nc_ohc=25w6mEQx_KsQ7kNvwEJNhdH&_nc_oc=AdoxEzCAruJcRXL2PCYc_0C5vXKype9v6S8Lpbgv7L9mvtzTdfVldxdkh_OZawBqqIs&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=Ol_WKQbyU_Zr4vIArbL71A&_nc_ss=7b289&oh=00_AQClQQoPrZ_Xf_koSgAhoZpEsdId_MgGFNMzo-djsfukNg&oe=6A6FCBAB)

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a text message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "text",
  "text": {
    "preview_url": <ENABLE_LINK_PREVIEW>,
    "body": "<BODY_TEXT>"
  }
}'
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `<ACCESS_TOKEN>` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v25.0 |
| `<BODY_TEXT>`<br>_String_ | **Required.**<br>Body text. The WhatsApp client automatically hyperlinks URLs in the body text.<br>Maximum 4096 characters. | `As requested, here's the link to our latest product: https://www.meta.com/quest/quest-3/` |
| `<ENABLE_LINK_PREVIEW>`<br>_Boolean_ | **Optional.**<br>Set to `true` to have the WhatsApp client attempt to render a link preview of any URL in the body text string.<br>See [Link Preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/text-messages#link-preview) below. | `true` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required.**<br>WhatsApp user phone number. | `+16505551234` |

## Link preview

You can have the WhatsApp client attempt to render a preview of the first URL in the body text string, if it contains one. URLs must begin with `http://` or `https://`. If the body text string contains multiple URLs, the WhatsApp client renders only the first URL.

The WhatsApp client renders a clickable link instead if you omit `preview_url` or if the client cannot retrieve a link preview.

## Example request

Example request to send a text message with link previews enabled and a body text string that contains a link.

```
curl 'https://graph.facebook.com/v25.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "text",
  "text": {
    "preview_url": true,
    "body": "As requested, here's the link to our latest product: https://www.meta.com/quest/quest-3/"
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

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *