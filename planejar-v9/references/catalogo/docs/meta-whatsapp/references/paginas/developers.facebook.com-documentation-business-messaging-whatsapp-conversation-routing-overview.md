<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview -->
WhatsApp Business Platform

Was this helpful?

# Conversation Routing

Updated: Oct 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview.md)

Conversation Routing controls which responder receives each inbound message when more than one responder is connected to the same WhatsApp account. It gives each conversation an explicit owner so that messages, notifications, and handovers reach the right integration.

> **Note:** Standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. See [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

> **Note:** Throughout the Conversation Routing documentation, “you” means the partner integrating with the WhatsApp Business Platform. “The business” means the end business that owns the WhatsApp account and its phone numbers, and that configures routing. “WhatsApp user” means the person messaging the business.

## Overview

By default, every responder connected to a WhatsApp account receives every inbound message. This works when a single responder handles all conversations, but it breaks down when a business uses separate integrations for different purposes — for example, one partner for customer service and another for marketing responses.

Conversation Routing solves this by assigning each inbound message to a single responder based on the message’s **entry point** — the context in which the WhatsApp user’s message arrives. The business configures which responder is the **primary** for each entry point, and the platform delivers the message only to that responder.

Routing is not something you enable through the API. It becomes active on an account when two things are true: the account has more than one responder that could answer an inbound message, and the business has a routing configuration in place. Setting that configuration up is the business’s decision, not yours — see [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/). A routing configuration is deleted automatically if fewer than two responders remain on the account, which disables Conversation Routing and returns delivery to the default behavior in which every connected responder receives everything. A configuration is also only ever created when the account does not already have one, so re-onboarding the account, connecting another partner, or enabling a Meta Business Agent never overwrites the configuration the business already has.

## Key concepts

A **thread** is a conversation between a business and a WhatsApp user on a specific WhatsApp Business phone number. Conversation Routing manages thread ownership — which responder is responsible for a given thread at any point in time.

The routing configuration itself is anchored on the WhatsApp account rather than on an individual phone number. The business sets an account-level default and can optionally override it for a specific phone number — see [Routing configuration levels](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/#routing-configuration-levels).

| Concept | Description |
| --- | --- |
| Primary | The responder configured to receive inbound messages for a given entry point. The primary becomes the thread owner when a new thread begins. |
| Thread owner | The responder that currently owns a thread. Only the owner should send messages to the WhatsApp user on that thread. |
| Standby partner | A partner that receives a copy of traffic on threads it does not own, for context-building purposes. A standby partner must not reply to the WhatsApp user. |
| Entry point | The context that determines which responder receives an inbound message. See [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/). |
| Responder | Any party that can hold a role on the WhatsApp account and receive routed traffic: a third-party partner app, a Meta app, or a first-party AI responder. Where this documentation says **partner**, it means a responder that is specifically a third party. |
| Escalation partner | The designated partner that can take control of any thread, regardless of who currently owns it. Each account has at most one escalation partner. |
| Thread control | The API actions — `pass`, `release`, and `take` — that transfer or release thread ownership. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/). |
| Thread state | A thread is either **idle** (no owner) or **owned** (a specific responder holds it). See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/). |

### Role identifiers

Each responder holds one or more role identifiers that the platform uses to route messages and deliver webhooks:

| Role identifier | Description |
| --- | --- |
| `customer_service` | The responder configured as primary for the Service entry point. |
| `marketing` | The responder configured as primary for the Marketing Message Response entry point. |
| `utility` | The responder configured as primary for the Utility Response entry point. |
| `ctwa` | The responder configured as primary for the Click to WhatsApp (CTWA) entry point. |
| `ai_agent` | Designated AI agent. This currently evaluates to Meta Business Agent. It is the one role the business does not configure, and it is the role a targeted `pass` can name — see [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/#pass). |
| `escalation` | The designated escalation partner. |
| `calls` | The responder configured as primary for the Call entry point, also called the Call primary. |

> **Note:**`ai_agent` is not an entry point, and a Meta Business Agent is not confined to it. The business can configure a Meta Business Agent as the primary for any entry point, or as the escalation partner, in which case it holds that role and appears under that role identifier on webhooks. `ai_agent` identifies a first-party AI responder as the target of a targeted `pass`.

> **Note:**`calls` never appears as `previous_owner_role` or `new_owner_role` on a handover webhook. Calling is webhook routing only: handling a call never makes a responder the thread owner. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/).

To check which of these roles your business holds on a phone number, use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/).

## How it works

When a WhatsApp user sends a message to a WhatsApp Business phone number that has Conversation Routing enabled:

1. **The platform determines the entry point.** The entry point depends on how the WhatsApp user arrived and what they are replying to — a Click to WhatsApp ad click, a reply to a marketing or utility template, or a message with no qualifying recent template. For the full derivation order, see [how the entry point is determined](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/#how-the-entry-point-is-determined).

2. **The platform resolves the recipient from the thread state and the entry point.** On an idle thread, the message is delivered to the responder configured as primary for that entry point, and that responder becomes the thread owner. On a thread that already has an owner, the message is delivered to the current owner — except for a Click to WhatsApp ad click or a template postback, which reset the thread and re-route it by entry point. For the full ordered logic, see [resolving the primary](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/#resolving-the-primary).

3. **Standby partners receive a copy.** Any partner that the business has granted standby visibility receives a copy of the message through the [standby webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/). Standby partners must not reply to the WhatsApp user.

4. **The owner can transfer control.** The thread owner can pass control to another responder, or the escalation partner can take control, using the [Thread control API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).


> **Note:** The entry-point lookback window and the thread idle window are both 24 hours long, but they measure different things. The lookback determines the entry point; the idle window determines when a thread loses its owner. See [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) and [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/).

## Requirements

To use Conversation Routing, you need:

- An eligible WhatsApp account hierarchy with at least one business phone number registered on Cloud API
- More than one responder on the account that could answer an inbound message — two or more partners, or a single partner alongside a first-party responder such as a Business Agent
- Business-side configuration in Meta Business Suite mapping entry points to responders

## Next steps

- [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) — learn how the platform decides which responder receives each inbound message.
- [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/) — understand the configuration paths and set up routing.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — transfer conversation ownership between responders.
- [Routing roles](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) — read the roles your business holds on a phone number.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *