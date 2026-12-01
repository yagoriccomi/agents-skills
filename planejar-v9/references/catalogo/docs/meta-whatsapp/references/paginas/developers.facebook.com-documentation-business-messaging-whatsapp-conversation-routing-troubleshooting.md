<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting -->
WhatsApp Business Platform

Was this helpful?

# Troubleshooting

Updated: Oct 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting.md)

This page covers the most common Conversation Routing issues, their likely causes, and how to resolve them.

> **Note:** Standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. See [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement).

## Symptoms

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| No inbound messages | Your app is not configured as primary for any entry point, and standby is not granted. | Use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) to check your roles and `is_standby`. If `roles` is empty, ask the business to assign you as primary for the relevant entry points, or grant standby. See [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started). |
| Messages went to another partner | Another partner is the primary for the entry point the message came through, or that partner already owns the [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview#key-concepts). | Check which entry point the message arrived on and who is the configured primary. See [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing). |
| Duplicate webhook deliveries | Your app is a standby partner and is receiving standby copies of activity on threads it does not own, in addition to the messages it receives on threads it owns. | Standby copies are delivered only for threads your app does not own; owner traffic arrives on the normal delivery path. Check whether your app is a standby partner and treat standby webhooks as passive context — do not confuse them with, or respond to them as, traffic on threads you own. See [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners). |
| `pass` returns an error | The caller is not the current thread owner. | Verify your app owns the thread before calling `pass`. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#pass). |
| `take` rejected | The caller is not the designated escalation partner. | Use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/) to check whether `roles` includes `escalation`. `take` is restricted to the escalation partner. Ask the business to configure your business as the escalation partner, or use `pass` if you currently own the thread. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#take). |
| No `control_passed` received | Your app may not be subscribed to the `messaging_handovers` webhook field. | Subscribe to `messaging_handovers`. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#messaging_handovers-webhook). |
| `conversation_context` missing | One or more conditions for inclusion are not met: the receiving partner must not have standby visibility, and the business must have accepted the required terms and be eligible. | Review the [conditions for conversation\_context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context#when-it-is-included). This field is optional — do not assume it is present. |
| Thread reverted to idle unexpectedly | 24 hours of WhatsApp user inactivity, or a `release` by the owner, returns a thread to idle. A CTWA click or a template postback (marketing or utility) also clears the owner, but re-routes the same message immediately. | See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle#what-returns-a-thread-to-idle). |

## FAQ

**How do I know who owns the thread?**
There is no API to query current thread ownership. Maintain local state from messages, `messaging_handovers` events, and standby events. See [Tracking ownership](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#tracking-ownership).

**Can I query ownership via API?**
No. There is no ownership status endpoint.

**How do I check which roles I hold?**
Use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/). It returns the roles your business holds on a phone number, including `calls` if you are the Call primary, and whether the business granted you standby visibility. It reports configuration, not thread ownership.

**Why did the thread reset?**
A thread returns to idle after 24 hours of WhatsApp user inactivity, or when the owner calls `release`. A CTWA ad click or a template postback also clears the owner, but the same message is re-routed immediately rather than leaving the thread idle. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle).

**Can I pass to a specific partner?**
You can pass to a specific role using `control_pass.target_role`, which accepts `ai_agent`, `ctwa`, `customer_service`, `escalation`, `marketing`, or `utility`. `escalation` is always available; the other five roles require that the account be enabled for targeted pass to that role. An untargeted pass goes to the escalation partner. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#pass).

**Can I take control?**
Only the designated escalation partner can take control — either explicitly via the API or implicitly by sending a Service message. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#take).

**Does a call change ownership?**
No. Calls route to the Call primary independently of messaging, and never create, transfer, or clear thread ownership. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks).

**What happens after 24 hours?**
The thread returns to idle. The next inbound message is re-routed by entry point.

**Can I configure routing via API?**
No. Routing configuration is UI-only, managed by the business in Meta Business Suite. See [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started).

## Error codes

For the full list of thread control errors, see the errors table in [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#errors). For Routing Roles API errors, see [Routing roles](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/#errors).

### Calling API errors

| Error code | Cause | Fix |
| --- | --- | --- |
| `138038` | Your app tried to initiate, pre-accept, accept, reject, or terminate a call, but it is not the Call primary for this phone number. Being the primary for a messaging entry point does not allow call actions. | Send Calling API requests from the app configured as the Call primary. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks#the-call-entry-point). |

## Getting support

- You can reach out to any of the [standard support channels](https://developers.facebook.com/documentation/business-messaging/whatsapp/support); for API integrations, please raise a [Direct support ticket⁠](https://business.facebook.com/direct-support/) with question type ‘ **Conversation Routing**’.
- For a question about a specific thread control call, include the `request_id` from its response, or the `fbtrace_id` from the error response if the call failed. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#response).
- You can contact your Partner Manager with any concerns.
- To request a capability that Conversation Routing does not currently offer, raise it through the same channels — a Direct support ticket with question type ‘ **Conversation Routing**’, or your Partner Manager.

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview) — key concepts and how routing works.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control) — actions, events, and error codes.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle) — when threads become idle and how ownership changes.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *