<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/two-step-verification -->
WhatsApp Business Platform

Was this helpful?

# Two-Step Verification

Updated: Jun 28, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/two-step-verification.md)

**Note:** The 6-digit two-step verification PIN is being deprecated for eligible Cloud API phone numbers, and eligibility rolls out gradually — see the **2FA PIN** section of [Account model evolution](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/) and [Reset your PIN](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/two-step-verification/#reset-your-pin) below.

Set up two-step verification for your phone number to require a 6-digit PIN when registering the phone number. Use the [WhatsApp Business Phone Number API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#post-version-phone-number-id) to set it up with the parameters below. There is no endpoint to disable two-step verification.

| Endpoint | Authentication |
| --- | --- |
| `/PHONE_NUMBER_ID`<br>(See [Get Phone Number ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#get-all-phone-numbers)) | Solution Partners must authenticate themselves with an access token with the `whatsapp_business_management` and `whatsapp_business_messaging` permissions. |

### Parameters

| Name | Description |
| --- | --- |
| `pin` | **Required.**<br>A 6-digit PIN you wish to use for two-step verification. |

### Example

Sample request:

```
curl -X  POST \
 'https://graph.facebook.com/v27.0/FROM_PHONE_NUMBER_ID' \
 -H 'Authorization: Bearer ACCESS_TOKEN' \
 -H 'Content-Type: application/json' \
 -d '{"pin" : "6_DIGIT_PIN"}'
```

Sample response:

```
{
  "success": true
}
```

All API calls require authentication with access tokens.

Developers can authenticate their API calls with the access token generated in the **App Dashboard** \> **WhatsApp** \> **API Setup**.

Solution Partners must authenticate themselves with an access token with the `whatsapp_business_messaging` and `whatsapp_business_management` permissions. See [System User Access Tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) for information.

## Reset your PIN

**Note:** The 6-digit two-step verification PIN is being deprecated for eligible Cloud API phone numbers, and eligibility rolls out gradually — see the **2FA PIN** section of [Account model evolution](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/). Once a phone number is eligible, the **Two-step verification** tab no longer appears in WhatsApp Manager and there is no PIN to change there. If the tab is still present, the phone number is not yet eligible; follow the steps below.

Resetting your PIN is the non-API alternative to the API setup above. If you forget or misplace your PIN, update your PIN in WhatsApp Manager by following these steps:

1. Go to [settings⁠](https://business.facebook.com/settings/) and log in to your Facebook Business. Click the business you use to manage your Messaging account.
2. In the settings screen, click **Messaging Accounts**. Find the Messaging account you want to update. Click the Messaging account. A panel with its info displays.
3. In the Messaging account info panel, click **Settings**.
4. In the new tab, click **WhatsApp Manager**.
5. In WhatsApp Manager, find your phone number and click **Settings**.
6. Click **Two-step verification**.
7. In the Two-step verification tab, click **Change PIN**.
8. Enter a new PIN and confirm it to complete the update.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *