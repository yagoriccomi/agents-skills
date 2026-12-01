<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits -->
WhatsApp Business Platform

Was this helpful?

# Supported features and limits

Updated: Nov 9, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits.md)

This page summarizes what Direct Send supports.

## Supported message formats

| Category | Support | Features |
| --- | --- | --- |
| Utility messages, per [Meta’s category guidelines](https://developers.facebook.com/docs/whatsapp/updates-to-pricing/new-template-guidelines) | ✅ Supported | Text messages · Interactive call-to-action URL button messages · Interactive reply button messages · Interactive messages with mixed call-to-action URL and reply buttons (up to 10 total, max 2 CTA) · Custom time-to-live (TTL) · Image, video, and document message headers · Interactive voice call (“Call on WhatsApp”) button messages |
| Authentication messages, per [Meta’s category guidelines](https://developers.facebook.com/docs/whatsapp/updates-to-pricing/new-template-guidelines) | ✅ Supported (alpha) | Text messages · Interactive one-time password (OTP) messages with copy code, one-tap autofill, and zero-tap experiences |
| Marketing messages | ❌ Not supported | Phone number (PSTN call) buttons, and all button formats other than CTA URL, reply, and voice call · Address, audio, contacts, location, sticker, and reaction messages · Other media formats |

> **Note.** Any message format or feature not listed here is not yet supported.
>
> The voice call (“Call on WhatsApp”) button is a standalone interactive type — send it on its own. It can’t be combined with CTA URL or reply buttons in the same message.

## Supported languages

All [WhatsApp Cloud API languages](https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates/supported-languages) are supported.

## Message format limits

Direct Send aligns with the message-length limits for business-initiated template messages:

- **Body text:** 1024 characters
- **Header:** 60 characters
- **Footer:** 60 characters
- **Button text:** 20 characters

Button counts:

- **Quick reply buttons:** 10 (max)
- **Call-to-action (CTA) buttons:** 2 (max)
- **Voice call buttons:** 1 (max) — sent on its own; can’t be combined with CTA URL or reply buttons in the same message
- **Authentication OTP buttons:** Exactly 1 per interactive authentication message

Authentication OTP message:

- **Code (`code`):** 4 to 10 ASCII alphanumeric characters; the same code must appear as a standalone value in the message body
- **Copy code and autofill labels:** 25 characters (max)
- **Supported Android apps (`supported_apps`):** 1 to 5; required for `one_tap` and `zero_tap` requests (Android app configuration)
- **iOS keyboard suggestions:** Appear only for numeric codes of 4 to 8 digits; see [OTP experiences](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#otp-experiences) for requirements and fallback behavior
- **Zero-tap terms acceptance:** Your business must affirm that it understands the applicable terms and takes responsibility for ensuring WhatsApp users expect automatic code retrieval. See [Zero-tap terms acceptance](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#zero-tap-terms-acceptance) for the terms link, meaning of `zero_tap_terms_accepted`, and request requirements.

Voice call button:

- **Button label (`display_text`):** 20 characters
- **Active duration (`ttl_minutes`):** 1 to 43200 (1 minute to 30 days); defaults to 7 days (10080 minutes)

## Message throughput

Direct Send supports standard Cloud API throughput, per [Cloud API throughput eligibility](https://developers.facebook.com/docs/whatsapp/throughput).

## Message pacing

Direct Send messages are subject to [business portfolio pacing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/portfolio-pacing). A paced message may be held and delivered later, or dropped. These outcomes are reported only through [status messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks: a dropped message triggers a webhook with `status` set to `failed` and error code `135000`.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *