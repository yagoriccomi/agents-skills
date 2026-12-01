<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby -->
WhatsApp Business Platform

Was this helpful?

# Standby webhooks

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby.md)

Standby webhooks notify your app about conversation activity on a WhatsApp Business phone number when another responder owns the thread — for example, another app sharing the number, or Meta Business Agent (AI).

## Overview

When more than one responder shares your WhatsApp Business phone number, exactly one of them owns each WhatsApp user conversation — the **thread owner** — and every other responder is a **passive observer**. See [Conversation Routing overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) for how ownership is assigned.

As a passive observer, your app receives **standby webhooks** — real-time notifications about what is happening in the conversation without being expected to respond. This allows your app to:

- **Maintain conversation context** — Stay informed about the conversation so your app can respond intelligently if control is later transferred to it.
- **Monitor messaging activity** — Track what other responders are saying to WhatsApp users on the business’s behalf.
- **Measure delivery** — Observe delivery and read receipts for messages sent by other responders.

Do not reply to the WhatsApp user in response to a standby webhook. Only the thread owner may send Service messages, so a Service message from any other non-owner is rejected and your send fails. The one exception is the designated escalation partner, whose Service message is itself an implicit `take` of the thread. If you are not the escalation partner, you must become the thread owner before you can respond — see [Becoming the thread owner](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby#becoming-the-thread-owner).

### What is a message echo?

When another responder on the number — such as Meta Business Agent — sends an outbound message to a WhatsApp user, your app receives an “echo” of that message: a copy of what was sent, so your app stays informed even though it did not initiate the message.

## Prerequisites

Standby is **off by default**. Your app does not receive standby webhooks until both of the following are true:

- Your app is subscribed to the `standby` webhook field in the [App Dashboard](https://developers.facebook.com/apps).
- The business has granted your app standby visibility in its routing configuration in Meta Business Suite.

You also need a valid webhook URL configured to receive notifications.

The business controls standby visibility — your app cannot grant it to itself. You can decline standby by not subscribing to the field.

## Subscribing to standby webhooks

To receive standby webhooks, subscribe to the `standby` field in your app’s Webhooks configuration:

1. Go to your app in the [Meta Developer Portal](https://developers.facebook.com/apps).
2. Navigate to **WhatsApp > Configuration > Webhook fields**.
3. Subscribe to the **standby** field.

Subscribing alone is not enough — the business must also grant your app standby visibility. See [Prerequisites](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby#prerequisites).

## When you receive each webhook type

| What happened | What your app receives | Sub-field |
| --- | --- | --- |
| WhatsApp user sends a message on a thread you do not own | Standby inbound message | `standby.messages` |
| Another responder sends a message to the WhatsApp user | Standby message echo | `standby.message_echoes` |
| A message sent by another responder gets delivered or read | Standby status receipt | `standby.statuses` |

See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/#standby-partners-and-call-webhooks) for how call webhooks are delivered to responders who do not own the thread.

## What you will NOT receive

You will **not** receive standby webhooks when:

- **You own the thread** — You receive regular `messages` webhooks instead (under the `messages` field).
- **Your own app sends a message** — You do not echo yourself.
- **The business hasn’t granted standby visibility** — The business grants it in its routing configuration.
- **You haven’t subscribed to the `standby` field** — Subscription is required in your app’s webhook configuration.

## Payload structure

### Common envelope

Every standby webhook uses this envelope:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {}\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

The `standby` object contains one of: `messages`, `message_echoes`, or `statuses`.

### Parameters

\| Name \| Type \| Description \|
\|------\|------\|-------------\|
\| `object` \| string \| Always `whatsapp_business_account`. \|
\| `entry` \| array \| Array of entry objects. \|
\| `entry[].id` \| string \| Your Messaging account ID. \|
\| `entry[].changes` \| array \| Array of change objects. \|
\| `entry[].changes[].value.messaging_product` \| string \| Always `whatsapp`. \|
\| `entry[].changes[].value.metadata.display_phone_number` \| string \| The business phone number in international format. \|
\| `entry[].changes[].value.metadata.phone_number_id` \| string \| ID of the business phone number. \|
\| `entry[].changes[].value.standby` \| object \| The standby payload. Contains one of: `messages`, `message_echoes`, or `statuses`. \|
\| `entry[].changes[].field` \| string \| Always `standby` for standby webhooks. \|

## Standby inbound message

Dispatched when a WhatsApp user sends a message on a thread your app does **not** own (for example, another responder or Meta Business Agent owns it).

### Example payload

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {\
              "contacts": [\
                {\
                  "profile": {\
                    "name": "Test User",\
                    "username": "<USERNAME>" <!-- only included if user has adopted a username -->\
                  },\
                  "wa_id": "<WA_ID>", <!-- omitted if user's phone number is unavailable -->\
                  "user_id": "<BSUID>",\
                  "parent_user_id": "<PARENT_BSUID>" <!-- only included if parent BSUIDs enabled -->\
                }\
              ],\
              "messages": [\
                {\
                  "from": "<WA_ID>", <!-- omitted if user's phone number is unavailable -->\
                  "from_user_id": "<BSUID>",\
                  "from_parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
                  "id": "<MESSAGE_ID>",\
                  "timestamp": "<TIMESTAMP>",\
                  "text": {\
                    "body": "Test standby message"\
                  },\
                  "type": "text"\
                }\
              ]\
            }\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

### Parameters

| Name | Type | Description |
| --- | --- | --- |
| `standby.contacts` | array | Array of contact objects describing the message sender. |
| `standby.contacts[].profile.name` | string | The WhatsApp user’s profile name. |
| `standby.contacts[].profile.username` | string | _(Optional)_ The WhatsApp user’s [username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#user-usernames). Only included if the user has adopted a username. |
| `standby.contacts[].wa_id` | string | _(Optional)_ The WhatsApp user’s WhatsApp ID (phone number). Omitted if the user has adopted a username and their phone number is unavailable. |
| `standby.contacts[].user_id` | string | The WhatsApp user’s [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) (BSUID). |
| `standby.contacts[].parent_user_id` | string | _(Optional)_ The WhatsApp user’s [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids). Only included if your business portfolio is enrolled in parent BSUIDs. |
| `standby.messages` | array | Array of message objects. |
| `standby.messages[].from` | string | _(Optional)_ Sender’s WhatsApp ID. Omitted if the user has adopted a username and their phone number is unavailable. |
| `standby.messages[].from_user_id` | string | Sender’s BSUID. |
| `standby.messages[].from_parent_user_id` | string | _(Optional)_ Sender’s parent BSUID. Only included if your business portfolio is enrolled in parent BSUIDs. |
| `standby.messages[].id` | string | Unique message identifier (`wamid.*`). |
| `standby.messages[].timestamp` | string | Unix epoch timestamp in seconds. |
| `standby.messages[].type` | string | Message type — for example, `text`, `image`, `document`, `audio`, `video`, `location`, `contacts`, `interactive`, `button`, `reaction`. |
| `standby.messages[].text.body` | string | Text content (present when `type` is `text`). |

All message types supported by WhatsApp (such as image, document, audio, video, location, contacts, interactive, and reaction) are delivered in standby using the same schema as [standard incoming message webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages). The example above shows a `text` message; other types include their respective content objects.

Use `user_id` and `from_user_id` to identify the WhatsApp user. `wa_id` and `from` are omitted when the user has adopted a username and their phone number is unavailable. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids).

## Standby message echo

Dispatched when another responder on the number — such as Meta Business Agent — sends a message to the WhatsApp user. The echo contains the **send-time parameters** exactly as passed to the [Send Message API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) — not the rendered content.

### Text message echo

A plain text message sent by another responder to the WhatsApp user:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {\
              "message_echoes": [\
                {\
                  "id": "<MESSAGE_ID>",\
                  "timestamp": "<TIMESTAMP>",\
                  "message": {\
                    "messaging_product": "whatsapp",\
                    "to": "<WHATSAPP_USER_PHONE_NUMBER>",\
                    "recipient_type": "individual",\
                    "type": "text",\
                    "text": {\
                      "body": "Hello! Your order #12345 has shipped.",\
                      "preview_url": true\
                    },\
                    "context": {\
                      "message_id": "<PREVIOUS_MESSAGE_ID>"\
                    }\
                  }\
                }\
              ]\
            }\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

### Template message echo

For template messages, the echo contains two template-related objects:

- **`message.template`** — The send-time parameters (template name, language, component variable values) as passed to the [Send Message API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#message-templates). This tells you _what values_ were substituted.
- **`template`** (sibling of `message`, inside each echo object) — The full unhydrated template definition, matching the format described in [Templates overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview). This tells you the _template structure_ with placeholder markers (for example, `1`), not the rendered text.

Use the sibling `template` object to understand the template layout, and `message.template` to see which parameter values were filled in at send time.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {\
              "message_echoes": [\
                {\
                  "id": "<MESSAGE_ID>",\
                  "timestamp": "<TIMESTAMP>",\
                  "message": {\
                    "messaging_product": "whatsapp",\
                    "to": "<WHATSAPP_USER_PHONE_NUMBER>",\
                    "recipient_type": "individual",\
                    "type": "template",\
                    "template": {\
                      "name": "summer_sale_2026",\
                      "language": { "code": "en_US" },\
                      "components": [\
                        {\
                          "type": "header",\
                          "parameters": [\
                            { "type": "image", "image": { "id": "<MEDIA_ID>" } }\
                          ]\
                        },\
                        {\
                          "type": "body",\
                          "parameters": [\
                            { "type": "text", "text": "Maria" },\
                            { "type": "text", "text": "25%" }\
                          ]\
                        },\
                        {\
                          "type": "button",\
                          "sub_type": "url",\
                          "index": 0,\
                          "parameters": [\
                            { "type": "text", "text": "summer2026" }\
                          ]\
                        }\
                      ]\
                    }\
                  },\
                  "template": {\
                    "name": "summer_sale_2026",\
                    "language": "en_US",\
                    "category": "MARKETING",\
                    "components": [\
                      { "type": "HEADER", "format": "IMAGE" },\
                      { "type": "BODY", "text": "Hi 1, enjoy 2 off!" },\
                      { "type": "FOOTER", "text": "Limited time" },\
                      {\
                        "type": "BUTTONS",\
                        "buttons": [\
                          { "type": "URL", "text": "Shop Now", "url": "https://example.com/1" }\
                        ]\
                      }\
                    ],\
                    "status": "APPROVED"\
                  }\
                }\
              ]\
            }\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

### Interactive flow message echo

A flow-type interactive message sent by another responder:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {\
              "message_echoes": [\
                {\
                  "id": "<MESSAGE_ID>",\
                  "timestamp": "<TIMESTAMP>",\
                  "message": {\
                    "messaging_product": "whatsapp",\
                    "to": "<WHATSAPP_USER_PHONE_NUMBER>",\
                    "recipient_type": "individual",\
                    "type": "interactive",\
                    "interactive": {\
                      "type": "flow",\
                      "header": {\
                        "type": "text",\
                        "text": "Book Appointment"\
                      },\
                      "body": {\
                        "text": "Schedule your visit with us."\
                      },\
                      "footer": {\
                        "text": "Tap below to continue"\
                      },\
                      "action": {\
                        "name": "flow",\
                        "parameters": {\
                          "flow_id": "<FLOW_ID>",\
                          "flow_cta": "Book Now",\
                          "flow_action": "navigate",\
                          "flow_action_payload": {\
                            "screen": "APPOINTMENT_SCREEN"\
                          }\
                        }\
                      }\
                    }\
                  },\
                  "flow": {\
                    "id": "<FLOW_ID>",\
                    "name": "Appointment Booking",\
                    "status": "PUBLISHED",\
                    "categories": ["APPOINTMENT_BOOKING"]\
                  }\
                }\
              ]\
            }\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

### Parameters

| Name | Type | Description |
| --- | --- | --- |
| `standby.message_echoes` | array | Array of echo objects. |
| `standby.message_echoes[].id` | string | Unique message ID (`wamid.*`) assigned at send time. |
| `standby.message_echoes[].timestamp` | string | Unix epoch in seconds when the message was sent. |
| `standby.message_echoes[].message` | object | The exact request body as passed to [POST /{phone-number-id}/messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api). Contains all send-time parameters, so the WhatsApp user is identified only by the `to` (phone number) or `recipient` (BSUID) value the sender passed. |
| `standby.message_echoes[].template` | object | _(Optional)_ Present only for template messages. The full unhydrated template definition. See [Templates overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview). |
| `standby.message_echoes[].flow` | object | _(Optional)_ Present only for flow messages. The full flow definition as returned by GET /{flow-id}. |

For template messages, `message.template` carries only the send-time **parameters** (variable values) — see [Cloud API — Send message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#message-templates). The sibling `template` object contains the full template definition format as described in [Templates overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview).

## Standby status receipt

Dispatched when there are delivery status updates (`sent`, `delivered`, `read`) for messages sent by another responder.

### Example payload

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_PHONE_NUMBER>",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "standby": {\
              "statuses": [\
                {\
                  "id": "<MESSAGE_ID>",\
                  "status": "delivered",\
                  "timestamp": "<TIMESTAMP>",\
                  "recipient_id": "<RECIPIENT_WA_ID>", <!-- omitted if message sent to BSUID and user's phone number is unavailable -->\
                  "recipient_user_id": "<BSUID>",\
                  "recipient_parent_user_id": "<PARENT_BSUID>", <!-- only included if parent BSUIDs enabled -->\
                  "conversation": {\
                    "id": "<CONVERSATION_ID>",\
                    "origin": {\
                      "type": "utility"\
                    }\
                  },\
                  "pricing": {\
                    "billable": true,\
                    "pricing_model": "PMP",\
                    "category": "utility",\
                    "type": "regular"\
                  }\
                }\
              ]\
            }\
          },\
          "field": "standby"\
        }\
      ]\
    }\
  ]
}
```

### Parameters

| Name | Type | Description |
| --- | --- | --- |
| `standby.statuses` | array | Array of status objects. |
| `standby.statuses[].id` | string | The message ID this status refers to. |
| `standby.statuses[].status` | string | Delivery status: `sent`, `delivered`, or `read`. |
| `standby.statuses[].timestamp` | string | Unix epoch in seconds of the status event. |
| `standby.statuses[].recipient_id` | string | _(Optional)_ WhatsApp ID of the message recipient. Omitted if the message was sent to the user’s BSUID and their phone number is unavailable. |
| `standby.statuses[].recipient_user_id` | string | BSUID of the message recipient. |
| `standby.statuses[].recipient_parent_user_id` | string | _(Optional)_ Parent BSUID of the message recipient. Only included if your business portfolio is enrolled in parent BSUIDs. |
| `standby.statuses[].conversation.id` | string | Conversation ID. |
| `standby.statuses[].conversation.origin.type` | string | Conversation origin: `utility`, `marketing`, `authentication`, `service`, or `referral_conversion`. |
| `standby.statuses[].pricing.billable` | boolean | Whether this message is billable. |
| `standby.statuses[].pricing.pricing_model` | string | Pricing model (for example, `PMP`). |
| `standby.statuses[].pricing.category` | string | Pricing category. |
| `standby.statuses[].pricing.type` | string | Pricing type (for example, `regular`). |

## Standby suppresses the conversation summary

Standby events and `conversation_context` are not sent together for the same conversation.

If you receive standby events, you already have the full picture, so no `conversation_context` summary is included when a thread is handed to you. If you do **not** receive standby events, `conversation_context` may be included when its eligibility and delivery conditions are met. Treat it as optional. See [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/).

## Becoming the thread owner

A standby observer becomes the thread owner in one of two ways:

- **Receive a pass** — the current owner calls `pass` and your role is the target, or you are the escalation partner receiving an untargeted `pass`.
- **Take** — if you are the designated escalation partner, you can take control explicitly with `action=take`, or implicitly by sending a Service message.

If you are not the designated escalation partner, do not send Service messages until you receive a pass. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) for both actions.

## Best practices

- **Use standby for context, not for responding** — Standby webhooks are designed for passive listening. To respond, first become the thread owner. If you are the designated escalation partner, sending a Service message can take ownership implicitly; see [Becoming the thread owner](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby#becoming-the-thread-owner).
- **Store context** from standby events so your app can provide continuity if it becomes the thread owner. Index stored events by [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids/) where you have one — a BSUID stays stable for a given WhatsApp user and business even if the user’s phone number changes.
- **Handle duplicates** — Use the message `id` field to deduplicate events in case of redelivery.
- **Monitor delivery** — Use status receipts to track delivery and read rates for messages sent by other responders.

## See also

- [Conversation Routing overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — Key concepts and how routing works
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) — Guide to observing conversations you do not own
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — Transfer, release, or take thread ownership
- [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/) — The AI-generated summary delivered when you are not on standby

- [Webhooks overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview) — General webhook setup and verification
- [Webhooks reference — Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages) — Standard incoming message webhook reference
- [Send Message API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) — Message API reference (echoed `message` field mirrors this)
- [Send message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#message-templates) — Template send parameters reference
- [Templates overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview) — Template definition format

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *