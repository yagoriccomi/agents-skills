<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control -->
WhatsApp Business Platform

Was this helpful?

# Thread control

Updated: Oct 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control.md)

Thread control lets responders transfer, release, or take ownership of a [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts). This page covers the three actions, the webhooks that fire when ownership changes, and how to track ownership without a status API.

> **Note:** Standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. See [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

## Ownership model

Exactly one responder owns a thread at any time. A thread with no owner is [idle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/). Thread control changes the owner or returns the thread to idle.

For the role identifiers that responders can hold, see [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#role-identifiers). To check which roles your business holds, and so which actions are available to you, use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/).

## Actions

Use the Thread Control API to pass, release, or take ownership of a thread. All three actions go to the same `thread_control` endpoint on the business phone number and differ only by the `action` parameter.

### Parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `messaging_product` | string | Yes | The messaging service used for the request. Must be `whatsapp`. |
| `action` | string | Yes | The action to perform: `pass`, `release`, or `take`. |
| `to` | string | Conditional | The WhatsApp user’s phone number or `wa_id`. Provide exactly one of `to` or `recipient`. |
| `recipient` | string | Conditional | The WhatsApp user’s BSUID. Provide exactly one of `to` or `recipient`. |
| `metadata` | string | No | Free-form string, maximum 2,000 characters, forwarded verbatim to the receiving app on the resulting `messaging_handovers` event. |
| `control_pass` | object | No | Configuration for a targeted `pass`. Only valid when `action` is `pass`. When omitted, `pass` targets the escalation partner. |
| `control_pass.target_role` | string | Yes, within `control_pass` | The role receiving thread control. Required whenever `control_pass` is present. See [Pass](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#pass) for the accepted values. |

### Identifying the WhatsApp user

Every request must identify the WhatsApp user whose thread you are acting on, in one of two ways:

- `to` — the WhatsApp user’s phone number or `wa_id`.
- `recipient` — the WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids/).

A request that carries both `to` and `recipient`, or neither, is rejected.

`recipient` with a BSUID is the preferred identifier. A BSUID is stable for a given WhatsApp user and business, so it remains a durable key even if the WhatsApp user’s phone number changes. Use `to` only where you do not have a BSUID. The examples on this page use `to` for readability; substitute `recipient` with a BSUID where you track WhatsApp users by BSUID.

### Response

A successful `pass`, `release`, or `take` returns the same response:

```
{
  "messaging_product": "whatsapp",
  "request_id": "<REQUEST_ID>"
}
```

| Field | Description |
| --- | --- |
| `messaging_product` | Always `whatsapp`. |
| `request_id` | Opaque identifier for this request. Include it when you contact support. |

A failed request returns an error instead. Include its `fbtrace_id` when you contact support. See [Errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#errors).

### Pass

Pass transfers ownership from the current thread owner to another responder.

**Untargeted pass** — when `control_pass` is omitted, the platform passes control directly to the account’s designated **escalation partner**. The escalation partner cannot call untargeted `pass`, because it is already the target.

**Targeted pass** — include `control_pass.target_role` to pass to a specific role. `target_role` accepts one of six values:

| `target_role` | Receiving responder |
| --- | --- |
| `ai_agent` | The designated AI agent on the account. This currently evaluates to Meta Business Agent, and it is the one role the business does not configure. |
| `ctwa` | The responder configured for the click-to-WhatsApp ads entry point. |
| `customer_service` | The responder configured for the customer service entry point. |
| `escalation` | The account’s designated escalation partner. |
| `marketing` | The responder configured for the marketing entry point. |
| `utility` | The responder configured for the utility entry point. |

`ai_agent` target is only available in the account where Meta Business Agent is enabled. All other targets are always available. Passing to `escalation` is equivalent to untargeted pass. A request naming a target that is not enabled is rejected. See [Errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#errors).

You can use targeted pass at any time while you own an active messaging thread. It does not need to immediately follow a message from the WhatsApp user. The request is rejected if the thread is idle, you do not own it, the target entry point has no primary or multiple primaries, or the resolved target already owns the thread.

**Who may call:** the current thread owner.

#### Untargeted pass example

```
curl -X POST \
  'https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/thread_control' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "action": "pass"
  }'
```

#### Targeted pass example

```
curl -X POST \
  'https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/thread_control' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "action": "pass",
    "control_pass": {
      "target_role": "ai_agent"
    }
  }'
```

### Release

Release returns the thread to [idle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/). The next inbound message from the WhatsApp user is re-routed by entry point.

> **Note:** Calling `release` on a thread that is already idle succeeds. No guard is needed before calling it.

> **Note:** A release names no new owner, so no `messaging_handovers` event is delivered to your app for a `release`. Which responder answers next is decided by entry-point routing when the WhatsApp user sends their next message.

**Who may call:** the current thread owner. A caller that does not own the thread is rejected, including the escalation partner — it must `take` the thread before it can release it.

```
curl -X POST \
  'https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/thread_control' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "action": "release"
  }'
```

### Take

> **Important:** Only the account’s designated escalation partner can take control of a thread.

Take transfers ownership to the escalation partner, regardless of which responder currently owns the thread.

**Explicit take** — call the endpoint with `action: "take"`.

**Implicit take** — the escalation partner takes ownership simply by sending a Service message to the WhatsApp user. No API call is required.

In both cases, the previous owner receives a `control_taken` webhook event.

```
curl -X POST \
  'https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/thread_control' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "action": "take"
  }'
```

## Events

### messaging\_handovers webhook

The `messaging_handovers` webhook field fires when thread ownership changes. Subscribe to it to react to ownership transfers.

#### control\_passed

Delivered to the **new owner** when a `pass` action succeeds.

Payload fields:

- `previous_owner_role` — the role identifier of the responder that passed control.
- `new_owner_role` — the role identifier of the responder that received control.
- `metadata` — an optional string (maximum 2,000 characters) included by the caller.
- `conversation_context` — included conditionally. See [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/).

**Example payload:**

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "field": "messaging_handovers",\
          "value": {\
            "messaging_product": "whatsapp",\
            "sender": {\
              "phone_number": "<WHATSAPP_USER_PHONE_NUMBER>"\
            },\
            "recipient": {\
              "phone_number_id": "<PHONE_NUMBER_ID>",\
              "display_phone_number": "<PHONE_NUMBER>"\
            },\
            "type": "control_passed",\
            "timestamp": "<TIMESTAMP>",\
            "control_passed": {\
              "previous_owner_role": "ai_agent",\
              "new_owner_role": "escalation",\
              "metadata": "WhatsApp user requested human agent",\
              "conversation_context": {\
                "type": "summary",\
                "summary": {\
                  "text": "AI-generated summary string"\
                }\
              }\
            }\
          }\
        }\
      ]\
    }\
  ]
}
```

#### control\_taken

Delivered to the **previous owner** when a `take` action succeeds — both explicit and implicit takes.

Payload fields:

- `previous_owner_role` — the role identifier of the responder that lost control.
- `new_owner_role` — the role identifier of the responder that took control.
- `metadata` — an optional string (maximum 2,000 characters) included by the caller.

**Example payload:**

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "field": "messaging_handovers",\
          "value": {\
            "messaging_product": "whatsapp",\
            "sender": {\
              "phone_number": "<WHATSAPP_USER_PHONE_NUMBER>"\
            },\
            "recipient": {\
              "phone_number_id": "<PHONE_NUMBER_ID>",\
              "display_phone_number": "<PHONE_NUMBER>"\
            },\
            "type": "control_taken",\
            "timestamp": "<TIMESTAMP>",\
            "control_taken": {\
              "previous_owner_role": "customer_service",\
              "new_owner_role": "escalation",\
              "metadata": "Human agent stepping in"\
            }\
          }\
        }\
      ]\
    }\
  ]
}
```

### Conversation context

A `control_passed` event can carry a `conversation_context` field with an AI-generated summary of the conversation so far, so the new owner has context without the full message history. See [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/) for when it is included and example payloads.

## Tracking ownership

There is no endpoint that reports which responder currently owns a thread, so your integration must derive ownership rather than query it. Treat ownership as local state that you update from webhooks, and design for the fact that it can change without any API call on your side — the escalation partner can take a thread implicitly, and a thread returns to idle on its own after 24 hours.

Maintain that state from the following signals:

- **Messages you receive** — an inbound message delivered to you means you are likely the owner (unless you are in standby).
- **`messaging_handovers` events** — `control_passed` means the named responder now owns the thread. `control_taken` means you lost ownership.
- **Standby events** — if you receive a standby copy, you are not the owner.
- **Service messages you send** — a Service message succeeds only if you already own the thread, so a rejected send tells you that you do not. The exception is the escalation partner, whose Service message takes the thread. See [Sending without ownership](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/#sending-without-ownership).

The [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) does not report ownership. It reports the roles the business configured for you, which tell you which threads can be routed or passed to you, and whether you can `take`.

Reconcile your state after 24 hours of WhatsApp user inactivity, because the thread returns to idle automatically. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/).

## Errors

| Code | Message | Action | Resolution |
| --- | --- | --- | --- |
| 100 | `(#100) Exactly one of to or recipient is required.` | All | Send either `to` with the WhatsApp user’s phone number or `recipient` with their BSUID. |
| 100 | `(#100) Provide only one of to or recipient, not both.` | All | Remove whichever of the two identifiers you do not need. |
| 100 | `(#100) control_pass is only supported for the pass action.` | release, take | Only include `control_pass` when the action is `pass`. |
| 100 | `(#100) recipient is not supported for this phone number.` | All | This phone number is not enabled for BSUID identifiers. Use `to` with a phone number or `wa_id` instead. |
| 100 | `(#100) recipient is invalid.` | All | Verify the BSUID is well-formed and belongs to a WhatsApp user who has messaged your app on this phone number. |
| 100 | `(#100) Could not resolve recipient phone number.` | All | Verify the number is in E.164 format and that a conversation exists with this business phone number. |
| 100 | `(#100) Caller app has no owner business.` | pass | Ensure the app is owned by a Business Manager account. |
| 100 | `(#100) Pass action is not supported.` | pass | The account is not enabled for the `pass` action. Contact the business or your Partner Manager. |
| 100 | `(#100) AI agent target is not supported.` | pass | The account is not enabled for targeted pass to `ai_agent`. Pass without `control_pass` to reach the escalation partner, or contact the business or your Partner Manager. |
| 100 | `(#100) Meta Business Agent is not enabled for this WhatsApp Business account.` | pass | Enable Meta Business Agent for the business phone number, then retry the pass to `ai_agent`. Or pass to another supported target. |
| 100 | `(#100) Target role <role> is not supported.` | pass | The account is not enabled for targeted pass to the entry-point role named in the error. Pass without `control_pass` to reach the escalation partner, or contact the business or your Partner Manager. |
| 100 | `(#100) Take action is not supported.` | take | The account is not enabled for the `take` action. Contact the business or your Partner Manager. |
| 100 | `Method not supported for this endpoint.` | All | The account must be enrolled for thread control before using this endpoint. |
| 131070 | `Message failed to send because another app is controlling this thread now.` | Send a Service message | Receive ownership through routing or a `pass` before sending a Service message. This error also occurs while the thread is idle because it has no owner. This restriction does not apply to the designated escalation partner. |
| 2494191 | `You are not permitted to take thread control for this phone number.` | take | `take` is restricted to the designated escalation partner. Use `pass` if you hold control, or ask the business to configure your business as the escalation partner. |

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and how routing works.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/) — when ownership changes and what returns a thread to idle.
- [Routing roles](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) — read the roles your business holds on a phone number.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) — observe conversations you do not own.
- [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/) — the AI-generated summary delivered on handover and incoming message webhooks.
- [Troubleshooting](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting/) — common problems with thread control actions.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *