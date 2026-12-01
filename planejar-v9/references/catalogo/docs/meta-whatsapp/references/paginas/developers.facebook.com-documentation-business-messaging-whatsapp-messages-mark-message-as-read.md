<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/mark-message-as-read -->
WhatsApp Business Platform

Was this helpful?

# Mark messages as read

Updated: Oct 15, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/mark-message-as-read.md)

When you receive a **message** webhook indicating an [incoming message](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages#incoming-messages), you can use the `message.id` value to mark the message as read.

Marking a message as read applies to both individual and group messages.

![WhatsApp conversation showing blue double checkmarks indicating the message has been read](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/491643461_603380552708521_8284248965365504291_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=U0WyVEKctnkQ7kNvwGX5ltR&_nc_oc=Adr_PxPhmb2P9rQalT_V-1Ng8fFbA5I-NS_rueH_jI1CNMlQexGlc0I09gf636my8-c&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=zwhX8jzl1vPlkWkZakdLdQ&_nc_ss=7b289&oh=00_AQSRdlxBZK42OaBXwYZk5J9oyzh7j4-nMsl-ikawzGi5eA&oe=6B189DB0)

Mark incoming messages as read within 30 days of receipt. When you mark a message as read, the API also marks earlier messages in the conversation as read.

**Note:** For group messages, mark each message as read individually. Marking one message does not mark earlier messages in the group as read.

If you mark a message as read with an invalid message ID, the API returns error code `131009` (“Parameter value is not valid”). Provide a valid `wamid` from a received message as the `message_id`.

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to mark a message as read.

```
curl -X POST \
'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages'
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-H 'Content-Type: application/json' \
-d '
{
  "messaging_product": "whatsapp",
  "status": "read",
  "message_id": "<WHATSAPP_MESSAGE_ID>"
}'
```

## Request parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_MESSAGE_ID>`<br>_String_ | **Required.**<br>WhatsApp message ID. This ID is assigned to the `messages.id` property in **received message** [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages) webhooks. | `wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBJDQjZCMzlEQUE4OTJBMTE4RTUA` |

## Response

A successful mark-as-read request returns the following response:

```
{
  "success": true
}
```

## Example request

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "status": "read",
  "message_id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBJDQjZCMzlEQUE4OTJBMTE4RTUA"
}'
```

## Example response

A successful mark-as-read request returns:

```
{
  "success": true
}
```

## Mark a group message as read

To mark a group message as read, use the same request syntax as individual messages. Use the `message.id` from the messages webhook as the `message_id` value.

Unlike individual messages, marking a group message as read does not mark earlier messages in the group as read. You must mark each group message as read individually.

### Example request

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "status": "read",
  "message_id": "wamid.HBgLMTY1MDM4Nzk0MzkVAgARGBJEQTRCMzlEQUE4OTJBMTE4RTUA"
}'
```

### Example response

```
{
  "success": true
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *