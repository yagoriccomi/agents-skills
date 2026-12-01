<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-button-messages-deep-links -->
WhatsApp Business Platform

Was this helpful?

# Send WhatsApp Call Button Messages and Deep Links

Updated: Jun 26, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-button-messages-deep-links.md)

## Overview

After you adopt Cloud API Calling features, you can raise awareness with your customers in two core ways:

- Send them a message with a WhatsApp call button
- Embed a calling deep link into your brand surfaces (website, application, and so on)

## Send interactive message with a WhatsApp call button

Use this endpoint to send a free-form interactive message with a WhatsApp call button during a [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) or an [open conversation window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#opening-conversations).

When a WhatsApp user clicks the call button, the click initiates a WhatsApp call to the business number that sent the message.

WhatsApp sends a standard [message status webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) in response to this message send.

![Screenshot showing WhatsApp call button message on mobile device](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561384673_1339318434593474_5721045063886655968_n.jpg?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=M7fttDYYptMQ7kNvwH5oy4i&_nc_oc=AdqUkIxfjuu1FKaFlt7G_gCnfKasEt3GkmF3M1PSXT0PA99UDdlayl7aubmTJQ6DNvg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=XHFlBcT-E_fegNzD8gRSBw&_nc_ss=7b289&oh=00_AQRXAIp-BG8BqrPDoxqOTgiiRx2zvLvOfRS7KITW2F_A5g&oe=6B170939)

#### Request syntax

```
POST <PHONE_NUMBER_ID>/messages
```

| Placeholder | Description | Sample value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br>_Integer_ | **Required**<br>The business phone number from which you are sending messages.<br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) | `+12784358810` |

#### Request body

```
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "14085551234",
  "recipient": "US.13491208655302741918",
  "type": "interactive",
  "interactive" : {
    "type" : "voice_call",
    "body" : {
      "text": "You can call us on WhatsApp now for faster service!"
    },
    "action": {
      "name": "voice_call",
      "parameters": {
        "display_text": "Call on WhatsApp",
        "ttl_minutes": 100,
        "payload": "payload data"
      }
    }
  }
}
```

#### Body parameters

[Learn more about sending interactive free form messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

| Parameter | Description | Sample value |
| --- | --- | --- |
| `to`<br>_Integer_ | **Required** (unless `recipient` is provided)<br>The phone number of the WhatsApp user you are messaging.<br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `"17863476655"` |
| `recipient`<br>_String_ | **Optional**<br>The WhatsApp user’s business-scoped user ID (BSUID) or parent BSUID. Use this instead of, or in addition to, `to`. If you include both, `to` takes precedence.<br>[Learn more about business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) | `"US.13491208655302741918"` |
| `type`<br>_String_ | **Required**<br>The type of interactive message you are sending.<br>In this case, you are sending a `voice_call`.<br>[Learn more about interactive messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) | `"voice_call"` |
| `action`<br>_String_ | **Required**<br>The action of your interactive message.<br>Must be `voice_call`. | `"voice_call"` |
| `parameters`<br>_JSON Object_ | **Optional**<br>Optional parameters for the WhatsApp calling button sent to the user.<br>Contains three values: `display_text`, `ttl_minutes`, and `payload`.<br>`display_text` — ( _String_) **Optional**<br>The display text on the WhatsApp calling button sent to the user.<br>Default is `Call Now`.<br>Max length: 20 characters.<br>`ttl_minutes` — ( _Integer_) **Optional**<br>Time to live for the call-to-action (CTA) button in minutes.<br>Must be between 1 and 43200 (30 days).<br>Default value is 10080 (7 days).<br>`payload` — ( _String_) **Optional**<br>An arbitrary string, useful for tracking.<br>Any app subscribed to the `calls` webhook field on the Messaging account can get this string. The string is included in the `connect` and `terminate` webhook payloads under the `cta_payload` field.<br>Cloud API does not process the `cta_payload` field; it returns the value in webhook payloads.<br>Maximum 512 characters.<br>Payload is only available to WhatsApp clients starting on version 2.25.27. | ```<br>"parameters": {<br>"display_text": "Call on WhatsApp",<br>"ttl_minutes": 100,<br>"payload": "payload data"<br>}<br>``` |

**Usernames and business-scoped user IDs:** The `recipient` field lets you identify the WhatsApp user by their BSUID instead of, or in addition to, their phone number in `to`. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

#### Success response

[Learn more about messaging success responses](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

#### Error response

Possible errors:

If you send this message to users on older app versions, Cloud API returns an error webhook with error code `131026`.

[View general Cloud API error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

## Create and send WhatsApp call button template message

Use these endpoints to create and send a WhatsApp call button template message.

Once your call button template message is created, you can send a message to a WhatsApp user, inviting them to call your business.

[Learn more about creating and managing message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

### Create call button message template

Use this endpoint to create a call button message template.

#### Request syntax

```
POST /<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates
```

| Parameter | Description | Sample value |
| --- | --- | --- |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | **Required**<br>Your Messaging account ID.<br>[Learn how to find your Messaging account ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts) | `"waba-90172398162498126"` |

#### Request body

```
{
  "name": "<NAME>",
  "category": "<CATEGORY>",
  "language": "<LANGUAGE>",
  "components": [\
    {\
      "type": "BODY",\
      "text": "You can call us on WhatsApp now for faster service!"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "voice_call",\
          "text": "Call Now",\
          "ttl_minutes": 1440\
        },\
        {\
          "type": "URL",\
          "text": "Contact Support",\
          "url": "https://www.luckyshrub.com/support"\
        }\
      ]\
    }\
  ]
}
```

#### Body parameters

You can create and manage template messages through both Cloud API and the Meta Business Suite interface.

When creating your call button template, ensure you configure `type` as `voice_call`.

[Learn more about creating and managing message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

| Parameter | Description | Sample value |
| --- | --- | --- |
| `type`<br>_String_ | **Required**<br>The type of template message you are creating.<br>In this case, you are creating a `voice_call`. | `"voice_call"` |
| `text`<br>_String_ | **Optional**<br>The display text on the WhatsApp calling button sent to the user.<br>Default is `Call Now`.<br>Max length: 20 characters. | `"Call Now"` |
| `ttl_minutes`<br>_Integer_ | **Optional**<br>Time to live for the CTA button in minutes.<br>Must be between 1440 (1 day) and 43200 (30 days).<br>You can override this value when sending the message. | `1440` |

#### Success response

```
{
  "id": "<ID>",
  "status": "<STATUS>",
  "category": "<CATEGORY>"
}
```

[_Learn more about messaging success responses_](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

#### Error response

Possible errors:

- Invalid `whatsapp-business-account-id`
- Permissions/Authorization errors
- Template structure/component validation alerts

[View general Cloud API error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

### Send call button message template

Use this endpoint to **send** a call button message template.

The following is a simplified sample of the send template message request. You can also [learn more about how to send message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview).

#### Request syntax

```
POST /<PHONE_NUMBER_ID>/messages
```

| Parameter | Description | Sample value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br>_String_ | **Required**<br>The business phone number from which you are sending messages.<br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+18762639988` |

#### Request body

```
{
  "to": "14085551234",
  "recipient": "US.13491208655302741918",
  "messaging_product": "whatsapp",
  "type": "template",
  "recipient_type": "individual",
  "template": {
    "name": "wa_voice_call",
    "language": {
      "code": "en"
    },
    "components": [\
      {\
        "type": "button",\
        "sub_type" : "voice_call",\
        "parameters": [\
          {\
            "type": "ttl_minutes",\
            "ttl_minutes": 100\
          },\
          {\
            "type": "payload",\
            "payload": "payload data"\
          }\
        ]\
      }\
    ]
  }
}
```

#### Request parameters

| Parameter | Description | Sample value |
| --- | --- | --- |
| `recipient`<br>_String_ | **Optional**<br>The WhatsApp user’s business-scoped user ID (BSUID) or parent BSUID. Use this instead of, or in addition to, `to`. If you include both, `to` takes precedence.<br>[Learn more about business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) | `"US.13491208655302741918"` |
| `ttl_minutes`<br>_Integer_ | **Optional**<br>Time to live for the CTA button in minutes.<br>Must be between 1 and 43200 (30 days).<br>Default value is 10080 (7 days). | `10800` |
| `payload`<br>_String_ | **Optional**<br>An arbitrary string, useful for tracking.<br>Any app subscribed to the `calls` webhook field on the Messaging account can get this string. The string is included in the `connect` and `terminate` webhook payloads under the `cta_payload` field.<br>Cloud API does not process this field; it returns the value in webhook payloads.<br>Maximum 512 characters.<br>Payload is only available to WhatsApp clients starting on version 2.25.27. | `payload data` |

**Usernames and business-scoped user IDs:** The `recipient` field lets you identify the WhatsApp user by their BSUID instead of, or in addition to, their phone number in `to`. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

#### Success response

![Screenshot showing successful WhatsApp call button template message](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/566207608_1339317967926854_2361800073068017276_n.jpg?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=-47juggyNAkQ7kNvwE7Ewuh&_nc_oc=AdqNQh0aEyTis88bEDd1buCNH6mQHusppFqAGDS3_SiyezV5IXYi11MkL6jMRDbbals&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=XHFlBcT-E_fegNzD8gRSBw&_nc_ss=7b289&oh=00_AQTpWNk6W4MXsj_V078dqVWqDdD5jSAgF17C80tXNT1dAw&oe=6B16EB53)

[Learn more about messaging success responses](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

## Calling deep links

Calling deep links are hyperlinks that route WhatsApp users to call your business.

The process to create a calling deep link is similar to a [chat deep link⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F5913398998672934%2F%3Flocale%3Den_US&h=AUD69EPiB25dbmKRgqMXlkWaIPu1lmccKVl8BZbZ72xQBB-t0RZEYDYiUUZIxYi_-3C5XBPt7w380sRI1qtVC6CSYasHXaS4HXieOp9xlEIo2xz9NG61ha-eBiQ5AhCibWSmwhKE_ncybmRukVLF4FYAhUg), except the format for the call deep link is `wa.me/call/<BUSINESS_PHONE_NUMBER>`

Deep links are not supported on WhatsApp desktop clients.

### Embed calling deep links

You can use calling deep links to advertise WhatsApp calling for your business.

Use these links anywhere calling is useful, such as your website, primary application, or a QR code to be shared.

![Example of calling deep link embedded on a business website](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/560548572_1339317974593520_7716453845465534771_n.jpg?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8MTvuyht1G8Q7kNvwGM_fIK&_nc_oc=Adolljbixp-KWgp6E6tOHaFQ8yH_LoocYdj9Dp81dxCBN2nW9kZmpyIVBbKQBcVy_bI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=XHFlBcT-E_fegNzD8gRSBw&_nc_ss=7b289&oh=00_AQTOeHTuvxuf6mJPGjKTa_48Qyoxg8iuPzH_6oM6UnaMRA&oe=6B1701FA)

### Send calling deep links

You can also send messages to WhatsApp users with a calling deep link.

Since deep links can be made per business phone number, you can use calling deep links to prompt WhatsApp users to contact a different phone number with voice enabled.

The `wa.me/call/<BUSINESS_PHONE_NUMBER>` format is easy to copy, paste, and send, and does not require you to make a template in Meta Business Suite.

![Screenshot showing WhatsApp message with calling deep link](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/561465638_1339317964593521_4488293728274608640_n.jpg?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=w2Ld83f8gCwQ7kNvwGwsnvq&_nc_oc=AdpxczGc3HGWFwFKaZKyL0bW3254vhwPv5K7fJFmnKv5_d4JCuQ-B6BuupNvEZfG1Yo&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=XHFlBcT-E_fegNzD8gRSBw&_nc_ss=7b289&oh=00_AQRwBDP5mHeta01GDrnbsh2h0xIz5UXoGZl2CP0kkXEk9A&oe=6B16FDAB)

### Send payload data in call deep link

You can also send a payload with the deep link. You can use the `biz_payload` query string when sending the call deep link to any user (`wa.me/call/<BUSINESS_PHONE_NUMBER>?biz_payload=payload`).

When a user calls using the provided deep link with the `biz_payload`, any app subscribed to the `calls` webhook field on the Messaging account can get this string. The string is included in the `connect` and `terminate` webhook payloads under the `deeplink_payload` field.

Payload in call deep link is only available to WhatsApp clients starting on version 2.25.27.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *