<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contextual-replies -->
WhatsApp Business Platform

Was this helpful?

# Contextual replies

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contextual-replies.md)

Contextual replies are a special way of responding to a WhatsApp user message. Sending a message as a contextual reply makes it clearer to the user which message you are replying to by quoting the previous message in a contextual bubble:

![Annotated WhatsApp chat showing a contextual reply, labeling the previous message, contextual bubble, and text message reply](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441349069_1363509007609494_6528221959622289637_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=kZJZa2zW8G0Q7kNvwHvRN9s&_nc_oc=Adr8hbf86xnw36dH6Er9FKdHA7aJGhLReWNKQD56UAmyw3Nr1dgtDIWuy7_tcLFBSzk&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=hgXq8puBNwW9m1vj6xzdeQ&_nc_ss=7b289&oh=00_AQQ6GqMcli-P3zisnyKxsNfBMxevyCxOUWygrcBzYeU3wQ&oe=6B18A1AB)

## Limitations

- You cannot send a [reaction message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/reaction-messages) as a contextual reply.

The contextual bubble does not appear at the top of the delivered message if:

- The previous message has been deleted or moved to long term storage (messages are typically moved to long term storage after 30 days, unless you have enabled [local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage)).
- You reply with an [audio](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages), [image](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/image-messages), or [video message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/video-messages) and the WhatsApp user is running KaiOS.
- You use the WhatsApp client to reply with a [push-to-talk⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F657157755756612%2F%3Fcms_platform%3Dweb&h=AUAuXoewT5XqRgPYqXY5b72UWXctHdDmXGXwcfSNhA9TqBDML2AImoqqPtSkb3kk-_9Q1U7lRpAQ6MaEQ9cCtYYo1bVvfX9JQAWmu0HcRvyJZzHyayIseP9xPjRLfJ1c-aCfsSMoaqgdwQ) message and the WhatsApp user is running KaiOS.
- You reply with a [template message](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview).

## Request syntax

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages
```

### Post body

```
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "context": {
    "message_id": "WAMID_TO_REPLY_TO"
  },

  /* Message type and type contents go here */

}
```

### Post body parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<WAMID_TO_REPLY_TO>`<br>_String_ | **Required.**<br>WhatsApp message ID (wamid) of the previous message you want to reply to. | `wamid.HBgLMTY0NjcwNDM1OTUVAgASGBQzQTdCNTg5RjY1MEMyRjlGMjRGNgA=` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

## Example request

Example of a text message sent as a reply to a previous message.

```
curl 'https://graph.facebook.com/v19.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "context": {
    "message_id": "wamid.HBgLMTY0NjcwNDM1OTUVAgASGBQzQTdCNTg5RjY1MEMyRjlGMjRGNgA="
  },
  "type": "text",
  "text": {
    "body": "You're welcome, Pablo!"
  }
}'
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *