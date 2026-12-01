<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates -->
WhatsApp Business Platform

Was this helpful?

# Authentication templates

Updated: Oct 5, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates.md)

If your mobile app offers users the option to receive one-time passwords or verification codes via WhatsApp, you must use an authentication template.

Authentication templates consist of:

- Fixed, non-customizable **preset text**: _<VERIFICATION\_CODE> is your verification code._
- An optional **security disclaimer**: _For your security, do not share this code._
- An optional **expiration warning**: _This code expires in <NUM\_MINUTES> minutes._
- Either a **one-tap autofill** button, a **copy code** button, or no button at all if using [zero-tap](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates#zero-tap-authentication-templates).

![Annotated WhatsApp authentication template message labeling the code and preset text, security disclaimer, expiration warning, and Autofill button.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/391704029_868992307740251_3073203578067340408_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=FGCdGA3lkiYQ7kNvwGLDhxh&_nc_oc=AdqLsWMgYrpeZn0NTt8mW0-UbEs76glCGpyMCIlrNDAvH21hAMP58pdhAU0Tlya608U&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=OW9FPTVZPsXrX2y_Bvj1Fg&_nc_ss=7b289&oh=00_AQSxxm_V_uU_IKCwaC5ylcYsSWDshv7cVDiwguEsp3s1jA&oe=6B19505E)

One-tap autofill buttons are the preferred solution because they let users complete authentication without leaving the app. One-tap autofill buttons require additional changes to your Android app’s code. On iOS 26 and later, [Keyboard suggestions](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions) provide native autofill from the push notification with no integration required.

## Linked device security

![WhatsApp chat showing a masked one-time passcode message instructing the user to view it on their primary device, with a Learn more link.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/458481136_1204876024064039_8216873060873003926_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=6gkvMVZR_xUQ7kNvwHmpjsf&_nc_oc=AdpD5q1jh9MjaQze8x00ombCdDibYoVxIIxEFEQ_X5LAsQzsoRv9k4Y-SDBYXNyMTFo&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=OW9FPTVZPsXrX2y_Bvj1Fg&_nc_ss=7b289&oh=00_AQTs0mX5a2M09X0oFrQLHlvUxZSNzQ18WWiDkbZSNllSKw&oe=6B195366)

Authentication templates now feature linked device security. This means that authentication messages are only delivered to a user’s primary WhatsApp device.

Authentication messages that are sent to a user’s linked devices are masked with a prompt instructing the user to view the message on their primary device.

This feature is enabled by default and does not require code changes. Linked device security cannot be configured or customized. Only available on Cloud API.

## One-tap autofill

One-tap autofill works differently on iOS and Android. On iOS it is handled by the operating system through keyboard suggestions; on Android it is handled by a button in the template itself.

### Keyboard suggestions (iOS)

[Keyboard suggestions](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions) are enabled by default for all authentication templates on **iOS 26 and later**. When a WhatsApp user receives an authentication code, iOS detects the OTP in the push notification and presents a one-tap autofill prompt in the keyboard. No integration changes are required.

Earlier iOS versions do not support autofill. For users on those versions, use [copy code authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates#copy-code-authentication-templates) instead.

### One-tap autofill authentication templates (Android)

On Android, authentication templates include a one-tap autofill button.

![WhatsApp authentication template message with verification code, security disclaimer, expiration warning, and a one-tap Autofill button.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/393789031_872892117564016_6400271480127333734_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Pfl0rcZSLRAQ7kNvwEYNBsm&_nc_oc=AdrndNIaxGq7I6enkvK3F4rqnce4FE5hbD1N5piRpyPk1z5iMpIvSUHwR_xELcv3_mA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=OW9FPTVZPsXrX2y_Bvj1Fg&_nc_ss=7b289&oh=00_AQSpT_4TUatJGXaSKhN12nCt-9uvBzI8PJAk1yTvmBqzQA&oe=6B192E28)

When a WhatsApp user taps the autofill button, the WhatsApp client triggers an activity which opens your app and delivers it the password or code.

See [One-Tap Autofill Authentication Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/autofill-button-authentication-templates) to learn how to use them.

## Copy code authentication templates

Copy code authentication templates allow you to send a one-time password or code along with a copy code button to your users.

![WhatsApp authentication template message with verification code, security disclaimer, expiration warning, and a Copy code button.](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/391709210_6733218460105388_4204949555628827374_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ZEtBZ5SYXkMQ7kNvwFOJtes&_nc_oc=AdrqChbrG15dAoUnkqPuC4Mpv8rXKyNP2sJse3UK1CIGfbZUukBAy3_7iJCjMgGFEQA&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=OW9FPTVZPsXrX2y_Bvj1Fg&_nc_ss=7b289&oh=00_AQQfRMjB0_n3Y3cDdt0t5OH36B0alnDWKl8JKWh2ZLZPAA&oe=6B193C7D)

When a WhatsApp user taps the copy code button, the WhatsApp client copies the password or code to the device’s clipboard. The user can then switch to your app and paste the password or code into your app.

See [Copy Code Authentication Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/copy-code-button-authentication-templates) to learn how to use them.

## Zero-tap authentication templates (Android only)

Zero-tap authentication templates allow your users to receive one-time passwords or codes via WhatsApp without having to leave your app.

When a user in your app requests a password or code and you deliver it using a zero-tap authentication template, the WhatsApp client broadcasts the included password or code, which your app can then capture with a broadcast receiver.

See [Zero-Tap Authentication Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/zero-tap-authentication-templates) to learn how to use them.

## Best practices

- Confirm the user’s WhatsApp phone number before sending the one-time password or code to that number.
- Make it clear to your user that the password or code will be delivered to their WhatsApp phone number, especially if you offer multiple ways for the user to receive password or code delivery. See [Getting Opt-In](https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in) for additional tips.
- When the user pastes the password or code into your app, or your app receives it as part of the one-tap autofill button flow, make it clear to the user that your app has captured it.

See also [Best practices for authenticating users via WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-best-practices).

## Customizing time-to-live

See [Time-to-live](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/time-to-live).

## Template previews

You can generate previews of authentication template text in various languages that include or exclude the security recommendation string and code expiration string using the [Message Template Previews API](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/message_template_previews#Reading).

### Request syntax

```
GET /<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_template_previews
  ?category=AUTHENTICATION,
  &language=<LANGUAGE>, // Optional
  &add_security_recommendation=<ADD_SECURITY_RECOMMENDATION>, // Optional
  &code_expiration_minutes=<CODE_EXPIRATION_MINUTES>, // Optional
  &button_types=<BUTTON_TYPES> // Optional
```

### Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<LANGUAGE>`<br>_Comma-separated list_ | **Optional.**<br>Comma-separated list of [language codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages) of language versions you want returned.<br>If omitted, versions of all supported languages will be returned. | `en_US,es_ES` |
| `<ADD_SECURITY_RECOMMENDATION>`<br>_Boolean_ | **Optional.**<br>Set to `true` if you want the security recommendation body string included in the response.<br>If omitted, the security recommendation string will not be included. | `true` |
| `<CODE_EXPIRATION_MINUTES>`<br>_Int64_ | **Optional.**<br>Set to an integer if you want the code expiration footer string included in the response.<br>If omitted, the code expiration footer string will not be included.<br>Value indicates number of minutes until code expires.<br>Minimum `1`, maximum `90`. | `10` |
| `<BUTTON_TYPES>`<br>_Comma-separated list of strings_ | **Required.**<br>Comma-separated list of strings indicating button type.<br>If included, the response will include the button text for each button in the response.<br>For authentication templates, this value must be `OTP`. | `OTP` |

### Example request

```
curl 'https://graph.facebook.com/v17.0/102290129340398/message_template_previews?category=AUTHENTICATION&languages=en_US,es_ES&add_security_recommendation=true&code_expiration_minutes=10&button_types=OTP' \
-H 'Authorization: Bearer EAAJB...'
```

### Example response

```
{
  "data": [\
    {\
      "body": "*{{1}}* is your verification code. For your security, do not share this code.",\
      "buttons": [\
        {\
          "autofill_text": "Autofill",\
          "text": "Copy code"\
        }\
      ],\
      "footer": "This code expires in 10 minutes.",\
      "language": "en_US"\
    },\
    {\
      "body": "Tu código de verificación es *{{1}}*. Por tu seguridad, no lo compartas.",\
      "buttons": [\
        {\
          "autofill_text": "Autocompletar",\
          "text": "Copiar código"\
        }\
      ],\
      "footer": "Este código caduca en 10 minutos.",\
      "language": "es_ES"\
    }\
  ]
}
```

## Bulk management

Use the [Upsert Message Templates API](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/upsert_message_templates#Creating) to bulk update or create authentication templates in multiple languages that include or exclude the optional security and expiration warnings.

If a template already exists with a matching name and language, the template will be updated with the contents of the request, otherwise, a new template will be created.

### Request syntax

```
POST /<WHATSAPP_BUSINESS_ACCOUNT_ID>/upsert_message_templates
```

### Post body

```
{
  "name": "<NAME>",
  "languages": [<LANGUAGES>],
  "category": "AUTHENTICATION",
  "components": [\
    {\
      "type": "BODY",\
      "add_security_recommendation": <ADD_SECURITY_RECOMMENDATION> // Optional\
    },\
    {\
      "type": "FOOTER",\
      "code_expiration_minutes": <CODE_EXPIRATION_MINUTES> // Optional\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "OTP",\
          "otp_type": "<OTP_TYPE>",\
          "supported_apps": [\
            {\
              "package_name": "<PACKAGE_NAME>", // One-tap and zero-tap buttons only\
              "signature_hash": "<SIGNATURE_HASH>" // One-tap and zero-tap buttons only\
            }\
          ]\
        }\
      ]\
    }\
  ]
}
```

### Properties

All template creation properties are supported, with these exceptions:

- The `language` property is not supported. Instead, use `languages` and set its value to an array of [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages) strings. For example: `["en_US","es_ES","fr"]`.
- The `text` property is not supported.
- The `autofill_text` property is not supported.

### Example copy code request

This example creates three authentication templates in English, Spanish, and French, with copy code buttons. Each template is named “authentication\_code\_copy\_code\_button” and includes the security recommendation and expiration time.

```
curl 'https://graph.facebook.com/v17.0/102290129340398/upsert_message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "authentication_code_copy_code_button",
  "languages": ["en_US","es_ES","fr"],
  "category": "AUTHENTICATION",
  "components": [\
    {\
      "type": "BODY",\
      "add_security_recommendation": true\
    },\
    {\
      "type": "FOOTER",\
      "code_expiration_minutes": 10\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "OTP",\
          "otp_type": "COPY_CODE"\
        }\
      ]\
    }\
  ]
}'
```

### Example one-tap autofill request

This example (1) updates an existing template with the name “authentication\_code\_autofill\_button” and language “en\_US”, and (2) creates two new authentication templates in Spanish and French with one-tap autofill buttons. Both newly created templates are named “authentication\_code\_autofill\_button” and include the security recommendation and expiration time.

```
curl 'https://graph.facebook.com/v17.0/102290129340398/upsert_message_templates' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "name": "authentication_code_autofill_button",
  "languages": ["en_US","es_ES","fr"],
  "category": "AUTHENTICATION",
  "components": [\
    {\
      "type": "BODY",\
      "add_security_recommendation": true\
    },\
    {\
      "type": "FOOTER",\
      "code_expiration_minutes": 15\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "OTP",\
          "otp_type": "ONE_TAP",\
          "supported_apps": [\
            {\
              "package_name": "com.example.luckyshrub",\
              "signature_hash": "K8a/AINcGX7"\
            }\
          ]\
        }\
      ]\
    }\
  ]
}'
```

### Example response

```
{
  "data": [\
    {\
      "id": "954638012257287",\
      "status": "APPROVED",\
      "language": "en_US"\
    },\
    {\
      "id": "969725527415202",\
      "status": "APPROVED",\
      "language": "es_ES"\
    },\
    {\
      "id": "969725530748535",\
      "status": "APPROVED",\
      "language": "fr"\
    }\
  ]
}
```

## Sample app

See our [WhatsApp One-Time Password (OTP) Sample App⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-OTP-Sample-App&h=AUCVbEm4CZFdULFhpbd88Q2eDKkt1eFLOkXxyIXNYzoIyhONQQTNpz8JGI234PrGLYSt-jA6WhhkDqooKtR9cZLfRI0AfO8wOLl8GTw316Zf33SrEYUTI5uNaCXBUhbdeIoYHgTFTZShuw) for Android on GitHub. The sample app demonstrates how to send and receive OTP passwords and codes via the API, how to integrate the one-tap autofill and copy code buttons, how to create a template, and how to spin up a sample server.

## Learn more

- [Official Business Account](https://developers.facebook.com/documentation/business-messaging/whatsapp/official-business-accounts) — You may wish to request Official Business Account status to build trust with your users, which will reduce the likelihood that they dismiss or ignore your messages.
- [Status messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks — Subscribe to the messages webhook field so you can be notified when a user receives and reads your authentication template with an OTP button.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *