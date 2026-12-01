<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions -->
WhatsApp Business Platform

Was this helpful?

# Keyboard suggestions

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions.md)

**iOS only:** Keyboard suggestions apply to iOS devices (iOS 26 and later). Android devices have their own keyboard suggestions mechanism and are not affected by these settings.

iOS 26 introduced native OTP autofill support for third-party messaging apps, including WhatsApp. When a WhatsApp user receives an authentication code on an iOS 26 device, iOS detects the OTP in the push notification and presents a one-tap autofill prompt in the keyboard, similar to how SMS OTP autofill works.

This feature works automatically with your existing authentication templates. You do not need to create new templates or update your integration.

## How it works

1. Your app sends an authentication template message containing an OTP to a WhatsApp user.
2. The WhatsApp user’s iOS device receives a push notification containing the code.
3. iOS detects the numeric code in the notification and presents a one-tap autofill prompt in the keyboard.
4. The WhatsApp user taps the prompt to autofill the code into your app.

The copy code button remains available in the WhatsApp message as a fallback.

## Requirements

For Keyboard suggestions to work, the WhatsApp user’s device must meet these requirements:

- The device must be running **iOS 26** or later.
- WhatsApp notifications must be enabled: **Settings** \> **Notifications** \> **WhatsApp** \> **Allow Notifications**.
- Autofill for security codes must be enabled: **Settings** \> **Passwords** \> **Password Options** \> **Autofill Security Codes**.

If any of these conditions are not met, the WhatsApp user will not see the autofill prompt. They can still use the copy code button in the WhatsApp message.

## Limitations

- iOS only detects **numeric codes of 3 to 8 digits**. Alphanumeric codes are not supported for autofill.
- Autofill does not trigger when the WhatsApp app is in the foreground, because iOS relies on the push notification to extract the code.
- This feature is only available on iOS 26 and later. WhatsApp users on earlier iOS versions are not affected.

## Related

For Android OTP delivery, see [zero-tap authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/zero-tap-authentication-templates).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *