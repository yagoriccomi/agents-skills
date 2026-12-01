<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration -->
WhatsApp Business Platform

Was this helpful?

# Register a business phone number

Updated: Oct 27, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration.md)

To use your business phone number with Cloud API you must register it. You can only register a number via the API — you cannot register a number through [WhatsApp Manager⁠](https://business.facebook.com/) (WAM) or the App Dashboard.

To get your number ready for Cloud API, complete the following steps:

1. **Add** your business phone number to your WhatsApp account using [WhatsApp Manager](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#add). WhatsApp Manager is entered through a Messaging account today: select the Messaging account first, then manage the phone numbers of the WhatsApp accounts linked to it.
2. **Verify** ownership of the number using [WhatsApp Manager](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#verify).
3. **Register** your business phone number by making an API call to the [registration endpoint](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration#register) below.

Register your business phone number in the following scenarios:

- **Account creation** — When you implement this API, register the business phone number you want to use. Meta enforces two-step verification during account creation to add an extra layer of security to your accounts.
- **Name change** — If your phone is already registered and you want to change its display name, you can update the name via [WhatsApp Manager⁠](https://www.facebook.com/business/help/378834799515077) or [via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names#updating-display-name-via-api). The [phone\_number\_name\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_name_update) webhook confirms when the name change is approved. After approval, re-register your phone number using the endpoint below. Re-registering before approval has no effect, so wait for approval first. See [Display names](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names#re-register-after-display-name-approval) for the complete workflow.

### Migration exception

If you are migrating a phone number from the On-Premises API to the Cloud API, there are extra steps you need to perform before registering a phone number with the Cloud API. See [Migrate From On-Premises API to Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/migrating-from-onprem-to-cloud) for the full process.

## Register a business phone number

To register your verified business phone number, make a `POST` call to `PHONE_NUMBER_ID/register`. Include the parameters listed below.

| Endpoint | Authentication |
| --- | --- |
| `PHONE_NUMBER_ID/register`<br>(See [Get Phone Number ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#get-all-phone-numbers)) | Solution Partners must authenticate themselves with an access token with the `whatsapp_business_management` and `whatsapp_business_messaging` permissions. |

### Limitations

Requests to the registration endpoint are limited to 10 requests per business number in a 72-hour moving window.

When you make a registration request, the API checks how many registration requests you have made to register that number in the last 72 hours. If you have already made 10 requests, the API returns error code `133016`, and the API prevents the number from being registered for the next 72 hours.

### Parameters

| Name | Description |
| --- | --- |
| `messaging_product` | **Required.**<br>The messaging service to use. Set this to `"whatsapp"`. |
| `pin` | **Required.**<br>If your verified business phone number already has two-step verification enabled, set this value to your number’s 6-digit two-step verification PIN. If you cannot recall your PIN, you can change it. See [Two-step verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#two-step-verification).<br>If your verified business phone number does not have two-step verification enabled, set this value to a 6-digit number. This will be the newly verified business phone number’s two-step verification PIN. |
| `data_localization_region` | **Optional.**<br>If included, enables [local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage) on the business phone number. Value must be a 2-letter ISO 3166 country code (for example, `IN`) indicating the country where you want data-at-rest to be stored.<br>Supported values:<br>**APAC**<br>- Australia: `AU`<br>- Indonesia: `ID`<br>- India: `IN`<br>- Japan: `JP`<br>- Singapore: `SG`<br>- South Korea: `KR`<br>**Europe**<br>- EU (Germany): `DE`<br>- Switzerland: `CH`<br>- United Kingdom: `GB`<br>**LATAM**<br>- Brazil: `BR`<br>**MEA**<br>- Bahrain: `BH`<br>- South Africa: `ZA`<br>- United Arab Emirates: `AE`<br>**NORAM**<br>- Canada: `CA`<br>If the number is already registered, deregister it. Then use the [**Settings API**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/settings-api#post-version-phone-number-id-settings) to [enable](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage#enable-local-storage), change, or [disable](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage#disable-local-storage) local storage, and register the number again without this parameter. |

### Example request without local storage

```
curl 'https://graph.facebook.com/v27.0/106540352242922/register' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "pin": "212834"
}'
```

### Example request with local storage

```
curl 'https://graph.facebook.com/v27.0/106540352242922/register' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "pin": "212834",
  "data_localization_region": "CH"
}'
```

All API calls require authentication with access tokens.

Developers can authenticate their API calls with the access token generated in the **App Dashboard** \> **WhatsApp** \> **API Setup**.

Solution Partners must authenticate themselves with an access token with the `whatsapp_business_messaging` and `whatsapp_business_management` permissions. See [System User Access Tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) for information.

## Deregister a business phone number

Deregistering a business phone number makes it unusable with Cloud API. To use the number again, you must re-register it.

Deregistering does not turn off [local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage). To turn it off, see [Disable local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage#disable-local-storage).

To deregister a business phone number, make a `POST` call to `PHONE_NUMBER_ID/deregister`:

| Endpoint | Authentication |
| --- | --- |
| `PHONE_NUMBER_ID/deregister`<br>(See [Get Phone Number ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#get-all-phone-numbers)) | Solution Partners must authenticate themselves with an access token with the `whatsapp_business_messaging` permission. |

### Limitations

- You cannot use this endpoint to deregister a business phone number that is in use with [both Cloud API and the WhatsApp Business app](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).
- Deregistration does not delete a number or its message history. To delete a number and its history, see [Delete a business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#deleting-business-phone-numbers).
- Requests to the deregistration endpoint are limited to 10 requests per business number in a 72-hour moving window. If you exceed this amount, the API returns error code `133016`, and the API prevents the number from being deregistered for the next 72 hours.
- If you attempt to deregister without the `whatsapp_business_messaging` permission, the API returns error code `200`.

### Example

Sample request:

```
curl -X POST \
 'https://graph.facebook.com/v27.0/FROM_PHONE_NUMBER_ID/deregister' \
 -H 'Authorization: Bearer ACCESS_TOKEN'
```

A successful response looks like:

```
{
  "success": true
}
```

## See also

- [Resetting your PIN](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#changing-your-pin-via-whatsapp-manager)
- [Cloud API Local Storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *