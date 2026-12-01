<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing -->
WhatsApp Business Platform

Was this helpful?

# Entry points and routing

Updated: Oct 6, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing.md)

When Conversation Routing is active, every inbound message from a WhatsApp user is assigned an **entry point** that determines which responder receives it. This page explains what entry points are, how they are derived, and how the platform resolves the primary responder for each one.

## What an entry point is

An entry point is a label the platform assigns to an inbound message based on the context in which the WhatsApp user sent it — what they are replying to, or how they arrived. The entry point tells the platform which responder should receive the message.

### What a postback is

Several of the rules below turn on whether an inbound message is a **postback** — a structured reply produced by interacting with a message rather than by typing. A postback is any of the following:

- Tapping a **quick-reply button**.
- Selecting an option from a **list message**.
- Submitting a **WhatsApp Flow**, which arrives as a Flow reply.

A contextual (quoted) reply is not a postback. Quoting a message carries context, but the WhatsApp user typed the reply themselves.

## The five entry points

| Entry point | What produces it |
| --- | --- |
| Marketing Message Response | The last outbound message the business sent in the preceding 24 hours was a marketing message template, or the WhatsApp user replies to such a template with a contextual (quoted) reply or a postback. |
| Utility Response | The last outbound message the business sent in the preceding 24 hours was a utility message template, or the WhatsApp user replies to such a template with a contextual (quoted) reply or a postback. |
| Click to WhatsApp (CTWA) | The WhatsApp user arrives through a Click to WhatsApp ad. |
| Service | The WhatsApp user sends a message with no qualifying marketing or utility template in the preceding 24 hours, or replies to a service message. This is the default. |
| Call | The WhatsApp user calls the business, or replies to a call permission request. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/). |

## How the entry point is determined

The platform derives the entry point from the WhatsApp user’s intent, in this order:

- If the WhatsApp user arrives through a **Click to WhatsApp ad**, the entry point is **Click to WhatsApp (CTWA)**, regardless of any recent outbound message.
- If the WhatsApp user **calls** the business, or replies to a **call permission request**, the entry point is **Call**.
- If the WhatsApp user **replies to a specific message** — a contextual (quoted) reply, or a [postback](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing#what-a-postback-is) — the entry point comes from the message being replied to: a **marketing message template** maps to **Marketing Message Response**, a **utility message template** maps to **Utility Response**, and a **service message** maps to **Service**.
- For any other message, the platform looks at the **last outbound message** the business sent to the WhatsApp user within the preceding **24 hours** and derives the entry point from its type: a marketing template maps to **Marketing Message Response**, a utility template maps to **Utility Response**.
- If there is **no qualifying outbound message** in the past 24 hours, the entry point is **Service**. This is the default.

These rules do not apply to business-initiated calls, because the call does not come from the WhatsApp user. The Call primary places a business-initiated call and receives its call webhooks. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/).

> **Note:** This 24-hour lookback window determines the entry point only. It is not the same as the 24-hour thread idle window that determines when a [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) loses its owner. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/).

## Resolving the primary

Once the entry point is known, the platform resolves which responder receives the message using the following ordered logic:

1. **Does routing apply?** Routing applies only to an account that has more than one responder and a routing configuration in place. When no routing configuration exists, every connected responder receives every inbound message.

2. **Is the message a change of intent?** A **Click to WhatsApp ad click**, and a [postback](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing#what-a-postback-is) on a **marketing or utility message template**, signal a change of intent. These **reset the thread state** and are routed by entry point even when another responder already owns the thread. A postback on an **authentication template** or on a **free service message** does not signal a change of intent and does not reset the thread — the message is delivered to the current owner. A contextual (quoted) reply is not a change of intent either, and does not reset the thread. A **call** routes to the Call primary independently of the messaging thread and does not change its owner.

3. **Does the thread already have an owner?** Aside from the changes of intent in step 2, routing configuration is consulted only when a [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) is idle — that is, has no active owner. If a responder already owns the thread, the message is delivered to the current owner regardless of its entry point. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/).

4. **Route to the configured primary.** When the thread is idle — or was just reset by a CTWA click or postback in step 2 — the platform delivers the message to the responder configured as the **primary** for that entry point. Each entry point maps to exactly one responder. For the Marketing Message Response and Utility Response entry points, the business can instead choose **Route to Sender**, which routes the reply to the responder that sent the template rather than to a statically configured primary. In either case the responder that receives the message becomes the thread owner at that moment, before it replies. See [Claiming ownership](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/#claiming-ownership).


This step does not apply to the Call entry point. Calling is notification routing only: the Call primary receives the call webhooks, but handling a call does not make it the thread owner. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/).

The business configures which responder is the primary for each entry point — or selects Route to Sender for the Marketing Message Response and Utility Response entry points — in Meta Business Suite. See [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/).

## Routing configuration levels

The business can set routing at two levels:

- **Account default configuration** — applies to every phone number on the account. This is the base configuration that all numbers inherit.
- **Phone-number-specific configuration** — applies only to selected phone numbers, overriding the account default for those numbers. This is how a business can enable different routing behavior on some numbers but not others.

When a phone number no longer uses a phone-number-specific configuration, it returns to the account default. The platform resolves routing per phone number, so partners must expect the primary for a given entry point to differ from one number to another on the same account.

## When no configuration exists

An account being eligible for routing is not the same as routing being configured. When no routing configuration exists for an entry point — that is, until the business designates a primary for it — step 4 of the ordered logic above is skipped for that entry point: the platform does not filter by entry point, and **all connected responders receive every inbound message**.

No partner is a standby partner in this state, so no partner receives standby echoes, and no partner receives a conversation summary covering messages that another partner sent. Every connected partner already receives the inbound traffic directly. See [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) and [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/).

This is the default state before the business sets up Conversation Routing. See [Prepare for Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing/) for what changes when routing takes effect.

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and how routing works.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/) — when a thread has an owner, what clears that owner, and what changes it.
- [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/) — configure routing in Meta Business Suite.
- [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/) — how call webhooks for user-initiated and business-initiated calls are routed.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *