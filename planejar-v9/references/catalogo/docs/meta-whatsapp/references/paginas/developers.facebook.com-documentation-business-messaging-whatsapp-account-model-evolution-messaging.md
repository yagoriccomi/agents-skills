<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging -->
WhatsApp Business Platform

Was this helpful?

# Managing messaging accounts

Updated: Nov 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging.md)

A business phone number can have more than one Messaging account. Billing, spend limits, and analytics belong to the Messaging account rather than to the phone number, so every send message request has to resolve to exactly one Messaging account. The `messaging_account_id` parameter is how you resolve it yourself in the cases where Meta cannot.

> **Note:**`paid_messaging_account_id` is a deprecated, backward-compatible alias for `messaging_account_id`, so new integrations should use `messaging_account_id`. Migrate to `messaging_account_id` by December 31, 2026; after that, `paid_messaging_account_id` is planned for removal in a future Graph API version. If you supply both `messaging_account_id` and `paid_messaging_account_id`, `messaging_account_id` takes precedence and `paid_messaging_account_id` is ignored.

## When to include messaging\_account\_id

**Include `messaging_account_id` whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number in your request.**

The access token is the only thing in a send message request that identifies you, so it is what Meta resolves the Messaging account from. If your token has messaging access to exactly one Messaging account on that phone number, Meta selects it for you and you do not need the parameter. If your token has messaging access to two or more, nothing in the request says which one you meant, so name it explicitly.

The rule is about ambiguity, not about who you are. It applies the same way whether you are a partner sending on a client’s phone number or a direct developer sending on your own. What matters is only how many Messaging accounts your token can send from.

> **Note on tokens and apps:** every Graph API access token belongs to an app, and Embedded Signup creates one Messaging account per partner app, so in the common partner case your token reaches a single Messaging account on a given phone number and there is nothing to disambiguate. Reason about your own integration in terms of the token rather than the app: the token is what carries the asset permissions that determine which Messaging accounts you can send from, and it is those permissions — not the app on its own — that decide whether your request is ambiguous.

### Common cases

These are the situations where a token commonly has messaging access to more than one Messaging account on a single phone number. They illustrate the rule above — they are not a complete list.

| Case | Why the token reaches more than one Messaging account |
| --- | --- |
| **Direct developer holding several Messaging accounts** | You own every Messaging account on your phone number and your token can send with more than one of them. Nothing in the request distinguishes them, so you choose. |
| **Direct developer working with a partner** | You outsource part of your messaging, such as marketing messages, to a partner. That requires two Messaging accounts on the same phone number, one yours and one theirs, and your token reaches both. |
| **Partner holding several shared Messaging accounts** | A client shares two or more Messaging accounts with you, all on the same business phone number. |
| **Multiple billing currencies** | A client uses one phone number across markets that bill in different currencies. Each currency requires its own Messaging account, and the client shares all of them with you. |

To get a list of Messaging account IDs that have been shared with your business portfolio, use the [Client WhatsApp Business Accounts API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/business/client-whatsapp-business-accounts-api).

### If you omit it when more than one is reachable

Do not rely on Meta resolving an ambiguous request for you. When your token reaches more than one Messaging account and you omit `messaging_account_id`, the outcome is not guaranteed: the message may be billed and attributed to a Messaging account you did not intend, or the request may be rejected. Send the parameter whenever ambiguity is possible, even while it is still optional.

## When the parameter is required

A WhatsApp account is linked to exactly one business phone number, so “more than one Messaging account on the same phone number” and “more than one Messaging account on the same WhatsApp account” describe the same condition.

| Phase | Timing | Messages API version | Behavior |
| --- | --- | --- | --- |
| **Phase 1 — General availability** | H2 2026 | All versions | Optional. If omitted, Meta attempts to resolve the Messaging account from your access token. |
| **Phase 2 — New Graph API version** | H1 2027 | Newest version | **Required** when your token has messaging access to more than one Messaging account on the same phone number. |
|  |  | Older versions | Still optional. Meta attempts to resolve the Messaging account from your access token. |
| **Phase 3 — Mandatory transition** | H1 2028 | All versions | Required on every Messages API version when your token has messaging access to more than one Messaging account on the same phone number. |

## Example syntax

To charge a specific Messaging account, include `messaging_account_id` in the request body:

```
curl -X POST \
  'https://graph.facebook.com/v22.0/<BUSINESS_PHONE_NUMBER_ID>/messages' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "messaging_account_id": "<MESSAGING_ACCOUNT_ID>",
    "type": "template",
    "template": {
      "name": "<TEMPLATE_NAME>",
      "language": { "code": "<LANGUAGE_CODE>" }
    }
  }'
```

## Calling API

The Calling API accepts `messaging_account_id` too, and the same rule applies: include it whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number in your request. The phased timeline above is for the Messages API.

- **Graph API:** Include `messaging_account_id` in the request body of [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference) requests, for any `action`: `connect`, `pre_accept`, `accept`, `reject`, or `terminate`. Send the same value on every request for a call.
- **SIP:** Set the `x-wa-meta-messaging-account-id` header on the INVITE requests you send to Meta for business-initiated calls (including the first INVITE that Meta challenges for authentication; if you can’t set custom headers, use a request URI parameter with the same name), on the `200 OK` you send for user-initiated calls, and on any BYE you send. See [Custom SIP headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#custom-sip-headers).

If you omit the parameter when your token reaches more than one Messaging account, the request can be rejected. See [Calling error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#calling-error-codes) and [SIP errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#sip-errors).

To place a call from a specific Messaging account, include `messaging_account_id` in the request body:

```
curl -X POST \
  'https://graph.facebook.com/v22.0/<BUSINESS_PHONE_NUMBER_ID>/calls' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "to": "<WHATSAPP_USER_PHONE_NUMBER>",
    "action": "connect",
    "messaging_account_id": "<MESSAGING_ACCOUNT_ID>",
    "session": {
      "sdp_type": "offer",
      "sdp": "<RFC_8866_SDP>"
    }
  }'
```

For SIP, add the header to your INVITE:

```
x-wa-meta-messaging-account-id: <MESSAGING_ACCOUNT_ID>
```

If you can’t set custom headers on the INVITE, add it as a parameter on the request URI instead:

```
sip:+11234567890@wa.meta.vc;transport=tls;x-wa-meta-messaging-account-id=<MESSAGING_ACCOUNT_ID>
```

## Billing and receipts

### Check payment methods

Use the Messaging account API to check which payment method is attached to a Messaging account:

```
curl -X GET \
  'https://graph.facebook.com/v22.0/<MESSAGING_ACCOUNT_ID>?fields=primary_funding_id' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>'
```

If `primary_funding_id` is absent, the Messaging account has no payment method attached and cannot send paid messages.

### Delivery receipts

Delivery receipts return to the sending app. The payload format is unchanged. If you bill WhatsApp users based on delivery receipt volume, query `primary_funding_id` on the Messaging account you sent from to determine which line of credit was charged.

## Learn more

- [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/) — overview of the new account model
- [Onboarding changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/) — how client onboarding changes with the new account model

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *