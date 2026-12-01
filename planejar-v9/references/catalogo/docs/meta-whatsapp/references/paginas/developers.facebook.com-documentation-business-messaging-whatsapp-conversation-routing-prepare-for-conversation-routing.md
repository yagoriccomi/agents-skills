<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing -->
WhatsApp Business Platform

Was this helpful?

# Prepare for Conversation Routing

Updated: Oct 8, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing.md)

> **Warning:** Once a business assigns a second responder, your app may stop receiving messages it previously received, with no change on your side. Build for routing before it applies to you.

> **Note:** Standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. See [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

## When routing applies

Conversation Routing is not a setting you turn on. It becomes active on an account once that account has more than one responder and the business has set up a routing configuration in Meta Business Suite.

## What changes when routing applies

| Behavior | Single responder | Multiple responders (routing active) |
| --- | --- | --- |
| Inbound messages | Every inbound message reaches you. | Traffic on threads you already own, plus the traffic you are configured as [primary](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) for when the thread is idle, plus [standby](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) copies where granted. |
| Inbound implies you may reply | Yes — if you receive a message, you may respond. | No — receiving a message does not mean you own the [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts). Check ownership before replying. |
| Handover events | None. | `messaging_handovers` events fire when thread ownership changes. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/). |

## When you may reply

Under routing, the webhook you receive tells you your role, and your role determines whether you may respond:

| Your role | Webhook you receive | May you reply? |
| --- | --- | --- |
| Primary (thread owner) | An inbound `messages` webhook (once routing is configured), or a `messaging_handovers``control_passed` event. | Yes — respond to the WhatsApp user. |
| Standby (passive listener) | A `standby` webhook. | No — observe only. Do not respond. |

Receiving a message on the `standby` field does not make you the thread owner. Use standby copies for context-building, analytics, or monitoring — never as permission to reply.

> **Note:** An inbound `messages` webhook indicates you own the thread only once the business has configured routing. Before any configuration exists, every responder receives every inbound message and no responder is primary (see [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/)). In that state, track ownership from `messaging_handovers` events and your own local state rather than treating an inbound message as proof of ownership.

## Assess your exposure

Before routing applies, evaluate your integration:

- **Which entry points does your product depend on?** If you handle customer service, you need to be primary for the Service entry point. If you handle marketing responses, you need Marketing Message Response. See [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/).
- **Do you assume that receiving a message means you may reply?** Under routing, that assumption breaks. You may receive a standby copy or a message on a thread you do not own.

## Prepare your integration

Take these steps before routing applies to accounts you serve:

1. **Subscribe to `messaging_handovers` now**, before routing applies. This ensures you receive ownership-change events immediately when routing takes effect. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).

2. **Stop treating an inbound message as permission to reply.** Check whether you own the thread before responding. If you receive a standby copy, do not reply — take or receive control first. See [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/).

3. **Handle `control_taken`**, including the implicit case. The escalation partner can take ownership of a thread simply by sending a Service message — your app receives a `control_taken` event with no prior API call. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#take).

4. **Subscribe to the `standby` webhook field and request standby visibility from the business** if you need full visibility into conversations you do not own. Standby is off by default, and the subscription alone is not enough — see [Enabling standby](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/#enabling-standby) for everything that must be in place.

5. **Handle `control_passed`.** When another responder passes thread control to you, you receive a `messaging_handovers``control_passed` event — as the escalation partner when the `pass` is untargeted, or when a targeted `pass` names one of the roles you hold on the account. See the [`target_role` values](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#pass) for every role a targeted `pass` can reach. Control has been transferred to you — you are now the thread owner and should respond to the WhatsApp user’s message. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).


## Working with the business

Because routing configuration is UI-only, you cannot configure it yourself. Communicate the following to the business:

- Which [entry points](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) you want to be primary for.
- Whether you need [standby](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) visibility.
- Whether you are the [escalation partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts).

The business configures all of this in Meta Business Suite. See [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/).

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and how routing works.
- [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) — the five entry points and when no configuration exists.
- [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/) — configure routing in Meta Business Suite.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — transfer, release, or take thread ownership.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *