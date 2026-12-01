<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types -->
WhatsApp Business Platform

Was this helpful?

# Supported message types

Updated: Nov 9, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types.md)

Direct Send supports text and several interactive message types. For every type, remember to add `"category": "utility"` (or `"authentication"` where supported) to the request body to invoke Direct Send.

Interactive message headers can be `text`, `image`, `video`, or `document`. See [Media message headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers) for details.

## Text messages

Text messages contain a text body and an optional link preview.

> **Note.** The `preview_url` field is not currently supported. Messages sent with Direct Send do not render a URL preview.

Add `"category": "utility"` or `"category": "authentication"` to the bottom of your request body to invoke Direct Send.

> **Authentication messages:** Direct Send can infer a numeric OTP from a text authentication message and add a copy code button by default, unless inference is disabled for your business. It selects the code if the body contains exactly one 4–6-digit number. Otherwise, it selects a number with 4 or more digits only if there is exactly one. If neither rule finds a single candidate, no code is inferred. For explicit code selection or alphanumeric OTPs, use [interactive authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#interactive-authentication-messages) and provide the OTP in `otp.code`.

[Learn more about formatting text messages](https://developers.facebook.com/docs/whatsapp/cloud-api/messages/text-messages)

## Interactive call-to-action URL button messages

Call-to-action (CTA) URL button messages map a URL to a button, so you don’t include the raw URL in the message body. Use the combined CTA URL and reply button format instead—see [Interactive button messages with CTA URL or reply buttons](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#interactive-button-messages-with-cta-url-or-reply-buttons).

> **Note.** The header must be `type: "text"`, `"image"`, `"video"`, or `"document"`. See [Media message headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers).

[Learn more about formatting CTA URL button messages](https://developers.facebook.com/docs/whatsapp/cloud-api/messages/interactive-cta-url-messages)

## Interactive reply button messages

Reply button messages let you send up to three predefined replies for the user to choose from. Selecting a button triggers a messages webhook describing the user’s choice.

[Learn more about formatting interactive reply button messages](https://developers.facebook.com/docs/whatsapp/cloud-api/messages/interactive-reply-buttons-messages)

### Reply button taps use the template webhook format

Sending a reply button and receiving the tap use different formats.

Direct Send delivers your message as a template, so a reply button tap arrives in the template quick-reply format: top-level `"type": "button"` with a `button` object. It does not arrive as `"type": "interactive"` with an `interactive.button_reply` object, which is the format used for free-form Cloud API interactive messages.

Read the button label from `button.text`. If your integration reads `interactive.button_reply.title`, it finds no value, because that object isn’t present.

The `messages` entry looks like this:

```
{
  "context": {
    "from": "<BUSINESS_DISPLAY_PHONE_NUMBER>",
    "id": "<WHATSAPP_MESSAGE_ID_OF_THE_MESSAGE_YOU_SENT>"
  },
  "from": "<WHATSAPP_USER_PHONE_NUMBER>", <!-- omitted if user's phone number is unavailable -->
  "from_user_id": "<BSUID>",
  "id": "<WHATSAPP_MESSAGE_ID>",
  "timestamp": "<WEBHOOK_TRIGGER_TIMESTAMP>",
  "type": "button",
  "button": {
    "payload": "<BUTTON_ID>",
    "text": "<BUTTON_LABEL>"
  }
}
```

| Field | Description |
| --- | --- |
| `type` | Always `button` for a reply button tap. |
| `button.text` | The label of the button the user tapped. |
| `button.payload` | The `id` you set on the reply button when you sent the message. |
| `context.id` | The ID of the Direct Send message that contained the button. Use it to correlate the reply with the message you sent. |

For the surrounding envelope — `metadata`, `contacts`, and the `entry` wrapper — see the [button messages webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/button). That reference shows the same value in `payload` and `text`. With Direct Send the two differ, because `payload` carries the button `id` you set.

## Interactive button messages with CTA URL or reply buttons

This is the recommended way to send interactive buttons. You can mix call-to-action URL and reply buttons in the same message:

- Up to **10** buttons total.
- A maximum of **2** CTA buttons.
- CTA buttons are always listed **before** reply buttons.

Reply buttons in a mixed-button message behave the same way on tap as they do in a reply button message — see [Reply button taps use the template webhook format](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#reply-button-taps-use-the-template-webhook-format).

## Interactive authentication messages

Send an interactive authentication message to deliver a one-time password (OTP) with a copy code, one-tap autofill, or zero-tap experience. Direct Send creates and uses the authentication template; you don’t pre-create a template.

### Zero-tap terms acceptance

Zero-tap authentication can deliver a verification code to your app automatically, without the WhatsApp user tapping a button. Before using this experience, review the [WhatsApp Terms for WhatsApp Business Platform⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwhatsapp.com%2Flegal%2FWhatsApp-Terms-for-WhatsApp-Business-Platform%2F&h=AUAlEelXPt5qOaOZpkbId5BSVCGCVLf3jn_vNlSXTzqqN2YXXXuJPfz412lpFuJkLFUHnlZyalIUeBpvS9uRHTI97-rUvwTYdfpKvab2MgQXRlSSOdSMwjksc6TQzjI9zCwkO-2VLdXsZg) and [zero-tap best practices⁠](https://business.facebook.com/business/help/285737223876109).

`zero_tap_terms_accepted` communicates an affirmation by the business sending the message. By setting it to `true`, you confirm on behalf of your business that:

- You understand that your use of zero-tap authentication is subject to the WhatsApp Terms for WhatsApp Business Platform.
- You take responsibility for ensuring WhatsApp users expect the code to be filled in automatically on their behalf when they choose to receive it through WhatsApp.

Include this affirmation as `interactive.action.buttons[0].otp.zero_tap_terms_accepted` in each `zero_tap` request. The API does not infer it from a previous message, an existing template, or your account’s access to zero-tap authentication. Omit the field for `copy_code` and `one_tap`.

### Requirements

- Set the top-level `category` to `authentication`.
- Set the top-level `type` to `interactive` and `interactive.type` to `button`.
- Include exactly one button. Set its `type` to `otp` and include an `otp` object.
- Set `otp.code` to 4 to 10 ASCII alphanumeric characters. The same code must appear as a standalone value in `interactive.body.text`.
- Address the message with `to` and the WhatsApp user’s phone number. Authentication messages don’t support business-scoped user IDs.
- For `zero_tap`, include the [business’s terms affirmation](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#zero-tap-terms-acceptance) with `zero_tap_terms_accepted` set to `true`.
- Don’t include `zero_tap_terms_accepted` for `copy_code` or `one_tap`. Any occurrence, including `false` or `null`, is rejected.
- For Direct Send zero-tap authentication, use an explicit `otp` button with the acceptance field. Don’t supply a zero-tap OTP URL through a `cta_url` button.

### OTP experiences

One-tap autofill uses a button on Android and [keyboard suggestions](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions) on iOS 26 and later. iOS keyboard suggestions also work with copy code messages and require no additional app integration. Zero-tap is Android-only. Copy code is the fallback when autofill isn’t available on the WhatsApp user’s device.

For iOS keyboard suggestions, use a numeric code of 4 to 8 digits. Other supported codes use the copy code fallback. The WhatsApp user’s device must have WhatsApp notifications and security code autofill enabled.

| `otp_type` | Experience | Required fields | Fallback behavior |
| --- | --- | --- | --- |
| `copy_code` | Displays a button that copies the code to the device clipboard. | `code`, `otp_type` | Displays a copy code button. |
| `one_tap` | On eligible Android devices, tapping the button opens your app and delivers the code. | `code`, `otp_type`, `supported_apps` | Displays a copy code button when the device, app, or handshake isn’t eligible. |
| `zero_tap` | On eligible Android devices, broadcasts the code to your app without requiring a button tap. | `code`, `otp_type`, `supported_apps`, `zero_tap_terms_accepted` set to `true` | Falls back to one-tap autofill when eligible, then to a copy code button. |

For Android app setup, eligibility checks, and the OTP Android SDK, see [One-tap autofill authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/autofill-button-authentication-templates) and [Zero-tap authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/zero-tap-authentication-templates).

### Copy code example

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages

{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "category": "authentication",
  "interactive": {
    "type": "button",
    "body": {
      "text": "Your verification code is 123456."
    },
    "action": {
      "buttons": [\
        {\
          "type": "otp",\
          "otp": {\
            "code": "123456",\
            "otp_type": "copy_code",\
            "text": "Copy Code",\
            "code_expiration_minutes": 10\
          }\
        }\
      ]
    }
  }
}
```

### One-tap example

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages

{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "category": "authentication",
  "interactive": {
    "type": "button",
    "body": {
      "text": "Your verification code is 123456."
    },
    "action": {
      "buttons": [\
        {\
          "type": "otp",\
          "otp": {\
            "code": "123456",\
            "otp_type": "one_tap",\
            "text": "Copy Code",\
            "autofill_text": "Autofill",\
            "code_expiration_minutes": 10,\
            "supported_apps": [\
              {\
                "package_name": "<ANDROID_PACKAGE_NAME>",\
                "signature_hash": "<ANDROID_SIGNATURE_HASH>"\
              }\
            ]\
          }\
        }\
      ]
    }
  }
}
```

### Zero-tap example

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages

{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "category": "authentication",
  "interactive": {
    "type": "button",
    "body": {
      "text": "Your verification code is 123456."
    },
    "action": {
      "buttons": [\
        {\
          "type": "otp",\
          "otp": {\
            "code": "123456",\
            "otp_type": "zero_tap",\
            "zero_tap_terms_accepted": true,\
            "text": "Copy Code",\
            "autofill_text": "Autofill",\
            "code_expiration_minutes": 10,\
            "supported_apps": [\
              {\
                "package_name": "<ANDROID_PACKAGE_NAME>",\
                "signature_hash": "<ANDROID_SIGNATURE_HASH>"\
              }\
            ]\
          }\
        }\
      ]
    }
  }
}
```

### OTP parameters

| Parameter | Required | Description |
| --- | --- | --- |
| `interactive.action.buttons[0].type` | Yes | Must be `otp`. An interactive authentication message must contain exactly one button. |
| `interactive.action.buttons[0].otp.code` | Yes | The OTP. Use 4 to 10 ASCII alphanumeric characters. The same value must appear as a standalone value in `interactive.body.text`. |
| `interactive.action.buttons[0].otp.otp_type` | Yes | OTP experience. Supported values are `copy_code`, `one_tap`, and `zero_tap`. |
| `interactive.action.buttons[0].otp.zero_tap_terms_accepted` | Required for `zero_tap` | Your business’s affirmation that it understands its zero-tap use is subject to the [WhatsApp Terms for WhatsApp Business Platform⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwhatsapp.com%2Flegal%2FWhatsApp-Terms-for-WhatsApp-Business-Platform%2F&h=AUAlEelXPt5qOaOZpkbId5BSVCGCVLf3jn_vNlSXTzqqN2YXXXuJPfz412lpFuJkLFUHnlZyalIUeBpvS9uRHTI97-rUvwTYdfpKvab2MgQXRlSSOdSMwjksc6TQzjI9zCwkO-2VLdXsZg) and takes responsibility for ensuring WhatsApp users expect automatic code retrieval. See [Zero-tap terms acceptance](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#zero-tap-terms-acceptance). Boolean; must be `true` in each zero-tap request. Missing, `false`, or `null` is rejected. Omit the field entirely for `copy_code` and `one_tap`; any occurrence is rejected. |
| `interactive.action.buttons[0].otp.text` | No | Copy code button label. Defaults to `Copy Code`. Maximum 25 characters. Must not be empty or contain template variables, line breaks, formatting characters, URLs, or emoji. |
| `interactive.action.buttons[0].otp.autofill_text` | No | One-tap autofill button label for `one_tap` and `zero_tap`. Defaults to `Autofill`. Maximum 25 characters. Must not be empty or contain template variables, line breaks, formatting characters, URLs, or emoji. Don’t include this field for `copy_code`. |
| `interactive.action.buttons[0].otp.code_expiration_minutes` | No | Code expiration time from 1 to 90 minutes. Defaults to 10 minutes. |
| `interactive.action.buttons[0].otp.supported_apps` | Required for `one_tap` and `zero_tap` | One to five Android apps that can receive the code. Each `package_name` must be unique. Don’t include this field for `copy_code`. |
| `interactive.action.buttons[0].otp.supported_apps[].package_name` | Required with `supported_apps` | Android application package name. Maximum 224 characters. Use at least two dot-separated segments. Each segment must start with a letter and contain only letters, numbers, or underscores. |
| `interactive.action.buttons[0].otp.supported_apps[].signature_hash` | Required with `supported_apps` | App signing-key hash used to verify the Android app. Must contain exactly 11 characters using only letters, numbers, `+`, `/`, or `=`. |

For `zero_tap`, omitting `zero_tap_terms_accepted` or setting it to `false` or `null` returns HTTP 400 with error code `131009`. The error includes the zero-tap attestation, terms link, and best-practices link. Supplying the field for `copy_code` or `one_tap` also returns `131009`. Values that don’t match the request schema are rejected before semantic validation.

## Call on WhatsApp (voice call) button

The WhatsApp voice call (“Call on WhatsApp”) button lets a WhatsApp user tap to start a WhatsApp voice call to your business phone number. To send it, send a free-form interactive message with a top-level `"category": "utility"` and a single voice call button. The `display_text` and `ttl_minutes` you provide are applied to the voice call button.

### Prerequisites

Before you can send a voice call button, enable calling on your business phone number (see the [WhatsApp Business Calling prerequisites](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/#step-1--prerequisites)):

- Subscribe your app to the `calls` webhook field for the Messaging account.
- [Enable calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings/): send `POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/settings` with `{"calling": {"status": "ENABLED"}}`.

If calling isn’t enabled, the send fails with error `138000` (Calling API not enabled). If the required `calls` webhook subscription is missing, enabling calling returns error `138018` (technical prerequisites not met).

### Availability

The voice call (“Call on WhatsApp”) button is user-initiated — the WhatsApp user taps to call your business. The regional restrictions that apply to business-initiated calling don’t apply to this button. For current availability, see the [WhatsApp Business Calling documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/#availability).

### Example request

```
POST /<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages

{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "interactive",
  "category": "utility",
  "interactive": {
    "type": "voice_call",
    "body": { "text": "Call our support team for help with your order." },
    "action": {
      "name": "voice_call",
      "parameters": { "display_text": "Call Support", "ttl_minutes": 1440 }
    }
  }
}
```

### Parameters

| Parameter | Required | Description |
| --- | --- | --- |
| `interactive.type` | Yes | Must be `voice_call`. |
| `interactive.body.text` | Yes | Message body. Maximum 1024 characters. |
| `interactive.header` | No | Text header only. Maximum 60 characters. Footers aren’t supported for voice call messages. |
| `action.name` | Yes | Must be `voice_call`. |
| `action.parameters.display_text` | No | Button label. Maximum 20 characters. Defaults to `Call on WhatsApp` when omitted. |
| `action.parameters.ttl_minutes` | No | 1 to 43200 (1 minute to 30 days). Defaults to 7 days. The button grays out after it expires. |

### Limits and behavior

- Exactly one voice call button per message, sent on its own; it can’t be combined with CTA URL or reply buttons in the same message.
- A footer isn’t allowed on voice call messages.
- A `ttl_minutes` value outside 1 to 43200 returns HTTP `400` error code `100`.

[Learn more about WhatsApp Business Calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/)

## Message success and pricing

The message-success webhook payload is at parity with the current Cloud API message-status webhook and includes pricing details. See the [webhook statuses object](https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks/components#statuses-object) and [per-message pricing webhooks](https://developers.facebook.com/docs/whatsapp/pricing/updates-to-pricing#per-message-pricing-cloud-api-webhooks) for the latest structure.

Direct Send adds one field to the status webhook: **`template_id`**, the template used to send the Direct Send message. It appears in the `statuses` section:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "statuses": [\
              {\
                "id": "<ID>",\
                "status": "<read/delivered/sent>",\
                "timestamp": "<EPOCH_TIME>",\
                "recipient_id": "<RECIPIENT_PHONE_NUMBER>", <!-- omitted if user's phone number is unavailable -->\
                "recipient_user_id": "<BSUID>",\
                "template_id": "<TEMPLATE_ID>",\
                "conversation": { },\
                "pricing": { }\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

> **Note.**`recipient_id` is the recipient’s phone number, and is omitted if the phone number is unavailable. `recipient_user_id` is the recipient’s business-scoped user ID (BSUID). It’s populated whenever you address a message with `to` or `recipient`, except for `failed` statuses, where it’s only included if you used `recipient`. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids/).

## Related

- [Media message headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *