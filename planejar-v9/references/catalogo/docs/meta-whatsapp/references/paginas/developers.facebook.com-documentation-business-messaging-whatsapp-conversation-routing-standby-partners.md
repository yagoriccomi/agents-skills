<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners -->
WhatsApp Business Platform

Was this helpful?

# Standby partners

Updated: Oct 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners.md)

A standby partner receives a copy of traffic on [threads](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) it does not own. This lets your integration maintain context about conversations handled by another responder so that you are ready if control is transferred to you.

> **Note:** Standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. See [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

> **Warning:** Do not reply to the WhatsApp user from a standby receipt. Take or receive control first — the one exception is the designated escalation partner, whose Service message is itself an implicit `take`. A Service message from any other non-owner is rejected, so your send fails rather than silently reaching the WhatsApp user.

## What standby is

When a business grants your app standby visibility, you receive a copy of the traffic on threads owned by other responders. You are a passive observer — the thread owner’s experience is unaffected.

Standby is not the same as being the thread owner. As a standby partner, you:

- Receive the **standby webhook** with a copy of the traffic.
- Cannot reply to the WhatsApp user with a Service message — the send is rejected unless you are the designated escalation partner, for whom the Service message is itself an implicit `take`. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/#sending-without-ownership).
- Cannot call `pass` or `release` on the thread.
- Can call `take` only if you are the designated escalation partner.

## Enabling standby

Standby requires three conditions:

1. **Field subscription** — your app must subscribe to the `standby` field on the **WhatsApp Business Account** webhook topic.
2. **Business-granted permission** — the business must explicitly grant your app standby visibility in the Conversation Routing configuration in Meta Business Suite.
3. **The business has accepted the required terms** — the standby visibility option only appears in the Conversation Routing configuration once the business has accepted the [Meta Business Agents and Platform Terms of Service](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

Standby is **off by default**. A partner does not receive standby webhooks until the business grants it.

To check whether the business has granted your business standby visibility, use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) and read `is_standby`. It reports the business’s grant only, so also confirm your app is subscribed to the `standby` field.

## What you receive

When standby is enabled for your app, you receive the `standby` webhook for three classes of messaging traffic on threads you do not own:

- **Inbound messages** — messages the WhatsApp user sends to the business.
- **Echoes** — copies of the messages other responders send to the WhatsApp user, so you see the outbound side of the conversation as well.
- **Receipts** — the `sent`, `delivered`, and `read` receipts for other responders’ outbound messages.

For the full payload shape and the list of fields delivered under standby, see the [standby webhooks reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby/).

Call events are not part of these three classes and follow a different pattern. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/#standby-partners-and-call-webhooks).

## Building context

Use the standby webhook to keep local state about conversations you might later need to handle. This preparation is valuable because:

- If the thread owner calls `pass` to transfer control to you, you already know what the conversation is about.
- If you are the escalation partner and need to `take` control, you have the full message history.
- If the thread becomes idle and the next message is re-routed to you, your context is current.

Store incoming standby events locally so you can retrieve them quickly if you receive control. Index them by [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids/) where you have one: a BSUID is stable for a given WhatsApp user and business, so it stays a valid key even if the WhatsApp user’s phone number changes. This is the same identifier the [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#identifying-the-whatsapp-user) actions take as `recipient`.

## Becoming the owner

A standby partner becomes the thread owner in one of two ways:

- **Receive a pass** — the current owner calls `pass` and your role is the target (or you are the escalation partner receiving an untargeted `pass`). See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#pass).
- **Take** — if you are the designated escalation partner, you can take control explicitly via the API or implicitly by sending a Service message. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#take).

> **Note:** The [standby webhooks reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby/) describes sending a Service message as a way for any observing app to become the active handler. That applies where your app shares the phone number with Meta Business Agent and no routing configuration exists. Once Conversation Routing is active, only the designated escalation partner can take a thread that way — a Service message from any other standby partner is rejected.

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and how routing works.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — transfer, release, or take thread ownership.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/) — when threads become idle and how ownership changes.
- [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/) — configure standby visibility in Meta Business Suite.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *