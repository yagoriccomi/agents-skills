<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/business-profiles -->
WhatsApp Business Platform

Was this helpful?

# Business profiles (business phone numbers) - WhatsApp

Updated: Jun 16, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/business-profiles.md)

## Get your business profile

Use the [WhatsApp Business Profile API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-profile-api#get-version-phone-number-id-whatsapp-business-profile) to get your business phone number’s business profile. WhatsApp users can view your business profile by clicking your business’s name or number in a WhatsApp message thread.

### Sample request

```
curl \
'https://graph.facebook.com/v27.0/1906385232743451/whatsapp_business_profile?fields=about,address,description,email,profile_picture_url,websites,vertical' \
-H 'Authorization: Bearer EAAFl...'
```

### Example response

```
{
  "data": [{\
    "about": "My Butterfly Business sells butterflies",\
    "address": "101 Butterfly Ln., Butterfly, Ohio",\
    "description": "We sell butterflies.",\
    "email": "butterflies@butterflies.com",\
    "messaging_product": "whatsapp",\
    "profile_picture_url": "2:c2FtcGxl...",\
    "websites": [\
       "https://www.butterflies.com/",\
       "https://www.butterflies.com/amea/"\
     ],\
    "vertical": "INDUSTRY"\
  }]
}
```

## Update business profile

Use the [WhatsApp Business Profile API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-profile-api#post-version-phone-number-id-whatsapp-business-profile) to update your profile. In your request, you can include the parameters listed below.

### Parameters

| Name | Description |
| --- | --- |
| `about`<br>_string_ | **Optional.**<br>The business’s **About** text. This text appears in the business’s profile, beneath its profile image, phone number, and contact buttons.<br>- String cannot be empty.<br>- Strings must be between 1 and 139 characters.<br>- Rendered emojis are supported, however, their Unicode values are not. Emoji Unicode values must be Java- or JavaScript-escape encoded.<br>- You can include hyperlinks, but they do not render as clickable links.<br>- Markdown is not supported. |
| `address`<br>_string_ | **Optional.**<br>Address of the business. Character limit 256. |
| `description`<br>_string_ | **Optional.**<br>Description of the business. Character limit 512. |
| `email`<br>_string_ | **Optional.**<br>The contact email address (in valid email format) of the business. Character limit 128. |
| `messaging_product` | **Required.**<br>The messaging service used for the request. Always set it to “whatsapp” if you are using the WhatsApp Business API. |
| `profile_picture_handle`<br>_string_ | **Optional.**<br>Handle of the profile picture. You generate this handle when you upload the binary file for the profile picture to Meta using the [Resumable Upload API](https://developers.facebook.com/docs/graph-api/resumable-upload-api). |
| `vertical` | **Optional.**<br>Business category. The vertical value can be either an empty string or one of the accepted values below. These values map to the following strings, which are displayed in the business profile in the WhatsApp client. Supported Values:<br>- `ALCOHOL` = Alcoholic Beverages<br>- `APPAREL` = Clothing and Apparel<br>- `AUTO` = Automotive<br>- `BEAUTY` = Beauty, Spa, and Salon<br>- `EDU` = Education<br>- `ENTERTAIN` = Entertainment<br>- `EVENT_PLAN` = Event Planning and Service<br>- `FINANCE` = Finance and Banking<br>- `GOVT` = Public Service<br>- `GROCERY` = Food and Grocery<br>- `HEALTH` = Medical and Health<br>- `HOTEL` = Hotel and Lodging<br>- `NONPROFIT` = Non-profit<br>- `ONLINE_GAMBLING` = Online Gambling and Gaming<br>- `OTC_DRUGS` = Over-the-Counter Drugs<br>- `OTHER` = Other<br>- `PHYSICAL_GAMBLING` = Non-Online Gambling and Gaming (E.g. Brick and mortar)<br>- `PROF_SERVICES` = Professional Services<br>- `RESTAURANT` = Restaurant<br>- `RETAIL` = Shopping and Retail<br>- `TRAVEL` = Travel and Transportation |
| `websites`<br>_array of strings_ | **Optional.**<br>The URLs associated with the business. For instance, a website, Facebook Page, or Instagram. You must include the `http://` or `https://` portion of the URL.<br>There is a maximum of 2 websites with a maximum of 256 characters each. |

### Sample request

```
curl -X POST \
  'https://graph.facebook.com/v27.0/1906385232743451/whatsapp_business_profile' \
  -H 'Authorization: Bearer EAAFl...' \
  -H 'Content-Type: application/json' \
  -d '{
    "messaging_product": "whatsapp",
    "about": "ABOUT",
    "address": "ADDRESS",
    "description": "DESCRIPTION",
    "vertical": "INDUSTRY",
    "email": "EMAIL",
    "websites": [\
      "https://WEBSITE-1",\
      "https://WEBSITE-2"\
    ],
    "profile_picture_handle": "HANDLE_OF_PROFILE_PICTURE"
```

### Sample response

```
{
  "success": true
}
```

## Delete business profile

To delete your business profile, you must [delete your phone number](https://developers.facebook.com/docs/whatsapp/phone-numbers#delete-phone-number-from-a-business-account).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *