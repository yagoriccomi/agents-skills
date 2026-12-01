<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send -->
WhatsApp Business Platform

Was this helpful?

# Direct Send messages

Updated: Nov 9, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send.md)

Direct Send simplifies WhatsApp utility and authentication integration. Instead of pre-creating and managing message templates, you send business-initiated messages directly and Meta auto-generates the matching templates behind the scenes.

## Eligibility

Direct Send is a premium solution for businesses that meet the [prerequisites⁠](https://www.facebook.com/business/help/595597942906808). It supports utility and authentication (alpha) messaging and is rolling out in phases.

### Utility messaging

Business portfolios with a [messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) of 100,000 or unlimited are generally eligible for Direct Send utility messaging.

Confirm Direct Send availability in [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/message_templates?nav_ref=developer_docs_direct_send_cta) — a banner tells you whether your account is eligible. If your account isn’t eligible, you can [express your interest⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdocs.google.com%2Fforms%2Fd%2Fe%2F1FAIpQLSczh1F7ZZZ2ZW45ozm63dxXN6h-IOT0IV-LcOZz5Jpz82ynEg%2Fviewform&h=AUB_Wl6ylx_97nth1xLv3QdtO4upSPBKD-IDt_W-cXcd96k-pCuWMB73fU6BAgkr7Yh0AkZZENPf_GPX5bvopy9sLkzUt9e6Xx3wqkgnjbNHIl4yIttOmvwFBKPe7YbfdcifGvSiTNL_n0ndVxk4yqFyJ-U).

If your account is ineligible and you send a utility message with the API, you receive this response:

```
{
  "error": {
    "message": "(#100) Invalid parameter",
    "type": "OAuthException",
    "code": 100,
    "error_data": {
      "messaging_product": "whatsapp",
      "details": "Parameter Invalid: The 'category' value requires Direct Send, which isn't enabled for this account. Use an approved message template instead."
    },
    "fbtrace_id": "<FBTRACE_ID>"
  }
}
```

### Authentication messaging

Direct Send for authentication messages is in alpha. It supports text messages and interactive one-time password (OTP) messages with copy code, one-tap autofill, and zero-tap experiences. Android supports one-tap and zero-tap; iOS 26 and later supports one-tap autofill through [keyboard suggestions](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions). Copy code is the fallback when autofill isn’t available on the WhatsApp user’s device.

See [Interactive authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#interactive-authentication-messages) for request examples and requirements.

## What is Direct Send

Direct Send streamlines the integration process, eliminates template creation complexity, and enables more flexible re-categorization enforcement. By removing the template-management step, you can accelerate time-to-market for utility and authentication messaging.

You use the existing `/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages` endpoint to send business-initiated messages without a template, adding a `category` field to the request body:

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages

{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "text",
  "text": {
    "body": "<BODY_TEXT>"
  },
  "category": "utility"
}
```

See [Send utility and authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/send-utility-and-authentication-messages) for the full request reference.

## How Direct Send works

Direct Send auto-creates templates on the fly and matches incoming messages against those templates before sending.

> **How Direct Send selects a template:** When you send a message with a `category` field, Direct Send checks whether it matches an existing template. If it matches, Direct Send uses that template. If not, it sends using a fallback onboarding template and asynchronously creates a new template (content PII-redacted, language detected) so future matching messages use it.

**Onboarding.** When a Messaging account is onboarded to Direct Send, Meta adds a small set of fallback templates to the Messaging account. These are used when an incoming message can’t be matched to an existing template, ensuring Direct Send always attempts to send the message.

**Sending a message.** For each incoming message:

- Direct Send first checks whether the message matches an existing template.
- If a matching template is found, that template is used to send the message.
- If no matching template is found, Direct Send falls back to the onboarding templates and the message is still sent.
- When there’s no match, Direct Send asynchronously triggers creation of a new template from the message. The message content is PII-redacted and its language is detected before the template is created.

## Controlling how templates are generated

If message attribution to a specific template is critical, you can provide a template name as input on the send call. Direct Send creates a template with that exact name, and all messages using that name are attributed to that template.

See [Business-named templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/business-named-templates) for details.

## Next steps

- [Supported features and limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits) — formats, languages, and limits
- [Send utility and authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/send-utility-and-authentication-messages)
- [Supported message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *