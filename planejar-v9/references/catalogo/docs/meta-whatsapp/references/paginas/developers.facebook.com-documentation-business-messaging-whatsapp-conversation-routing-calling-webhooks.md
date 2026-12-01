<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks -->
WhatsApp Business Platform

Was this helpful?

# Calling webhooks

Updated: Oct 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks.md)

> **Important:** This page covers Conversation Routing for call webhooks and call permission replies. Neither one creates, transfers, or clears [thread](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) ownership.

## The Call entry point

On a WhatsApp Business phone number that has Conversation Routing enabled, calls are routed through the **Call** entry point. The responder configured as the primary for this entry point, the **Call primary**, handles calls in both directions:

- **User-initiated calls** — a WhatsApp user calls the business phone number. The Call primary receives the call webhooks and can answer the call. See [User-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls/).
- **Business-initiated calls** — the business calls a WhatsApp user. The Call primary places the call and receives its call webhooks. See [Business-Initiated Calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls/).

> **Important:** Only the Call primary can take call actions on this phone number. If any other responder tries to initiate, pre-accept, accept, reject, or terminate a call, the request fails with error code `138038`. Being a messaging primary, the escalation partner, or a standby partner does not by itself allow call actions.

A WhatsApp user’s reply to a [call permission request](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions/) is also routed by the Call entry point, so it goes to the Call primary rather than to a messaging primary.

To check whether your business is the Call primary on a phone number, use the [Routing Roles API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/). The response includes `calls` in `roles` when you are.

The Call entry point is one of the five entry points the business maps in the Conversation Routing configuration in Meta Business Suite. Its primary can be a different responder than any messaging primary. See [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/).

## Webhooks for the Call primary

If your app is the Call primary, you receive:

- **Call webhooks** on the `calls` field, for calls in both directions. These include the recording and transcript webhooks when [call recording](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-recording/) or [call transcription](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-transcription/) is enabled.
- **Call permission replies** on the `messages` field, as an interactive message with `interactive.type` set to `call_permission_reply`.
- **Voicemail** on the `messages` field, as an audio message, when [voicemail](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings/#voicemail) is enabled.

Subscribe to **both**`calls` and `messages`. A subscription to `calls` alone does not deliver call permission replies or voicemail. To handle the calls themselves, see [User-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls/) and [Business-Initiated Calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls/).

## Standby partners and call webhooks

If your app is a [standby partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/), you receive copies on the `standby` field for visibility only. For calls, what you receive depends on who placed the call:

- **User-initiated calls** — every call lifecycle webhook, such as `connect`, `error`, and `terminate`.
- **Business-initiated calls** — the `terminate` webhook only, so you see the end of the call but not the rest of its lifecycle.

You also receive a copy of each call permission reply. Standby partners never receive call recordings, transcripts, or voicemail. These go to the Call primary only.

This applies whether your app is subscribed at the WhatsApp Business account level or at the business messaging account level. To receive these copies, subscribe to the `standby` field. See [Enabling standby](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/#enabling-standby).

## What is not supported

- **No `pass`, `release`, or `take` for calls.** Thread control actions apply to messaging threads only. You cannot transfer a call between responders using the [Thread Control API](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).
- **Answering a call does not grant thread ownership.** Even if your app handles the call, this does not make you the thread owner for messaging purposes.
- **A call does not reset thread state.** A call in either direction does not return a messaging thread to idle and does not trigger re-routing of messages.

## Interaction with messaging

The messaging [thread’s](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#key-concepts) ownership is completely unaffected by calls:

- If a messaging thread is owned by Partner A and a call webhook is routed to Partner B, Partner A still owns the messaging thread.
- If the messaging thread is idle, a call webhook does not claim ownership — the thread remains idle until a messaging event claims it.
- Call webhooks and messaging are routed independently. The Call primary can be a different responder than the primary for any messaging entry point.

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and why handling a call never grants thread ownership.
- [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) — the five entry points including Call.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/) — what does and does not change thread ownership.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — the actions that transfer messaging thread ownership.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) — how standby visibility is granted and what standby delivers for messaging.
- [User-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls/) — answer a call placed by a WhatsApp user with the Calling API.
- [Business-Initiated Calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls/) — place a call to a WhatsApp user with the Calling API.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *