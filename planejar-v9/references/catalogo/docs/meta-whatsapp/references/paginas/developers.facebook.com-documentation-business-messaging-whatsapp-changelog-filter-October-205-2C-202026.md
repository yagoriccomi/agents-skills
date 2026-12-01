<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog/?filter=October%205%2C%202026 -->
WhatsApp Business Platform

Changelog

Updated: November 16, 2026

[Get notified](https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog/rss/)

* * *

Changelog (2)

Search Changelog

October 5, 2026

_Marketing Messages API for WhatsApp, Pricing_

Added error code 131065 for max price messages sent to WhatsApp users in countries where max price delivery is unavailable. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing#error-codes).

* * *

October 5, 2026

_Cloud API_

Updated [Payment request CTA templates for Brazil](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta) to add one-click payment (`offsite_card_pay`) and document the new `currency` and `total_amount` fields. Both fields are required for one-click payment messages, optional for Pix messages (where the amount is shown to the user), and not used for Boleto or Payment Link messages.

## Conversation Routing

_Cloud API_, _Webhooks_

Renamed the Incoming Call entry point to Call across the [Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) documentation, because the Call primary handles both user-initiated and business-initiated calls. On a phone number that has Conversation Routing enabled, only the Call primary can initiate, pre-accept, accept, reject, or terminate calls; other responders receive error code `138038`. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/).

Filter

Call Permissions

MM Lite Onboarding

Marketing Messages

Pre-Verified Phone Numbers

Phone Numbers

Official Business Account

Message Templates

Phone Number Registration

Conversational Automation

WhatsApp Business Account

Multi-Partner Solutions

Business Encryption

WhatsApp Business Account On-Behalf Requests

Calls

WhatsApp Business Account Users

Solution Migration

Webhook Subscriptions

WhatsApp Business Profile

Messages

Pre-Verified Phone Number Sharing

Phone Number Verification

Phone Number Management

* * *