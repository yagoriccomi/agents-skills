<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contacts-messages -->
WhatsApp Business Platform

Was this helpful?

# Contacts messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contacts-messages.md)

Contacts messages allow you to send rich contact information directly to WhatsApp users, such as names, phone numbers, physical addresses, and email addresses.

![Annotated contacts message diagram labeling the formatted name Barbara Johnson, profile arrow, Message button, and Save contact button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/441381765_2668119610015051_1596469393832242771_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=pXywvTk6770Q7kNvwFBOL7X&_nc_oc=AdrxpA1MK8Yiws7J9uE2OJ2OsVjWuATye6zvxkUJM_VrJuiuoGQxvcLr5j1FNCr9XnI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=5ORloZiom1KUycNDsa6Dew&_nc_ss=7b289&oh=00_AQRPfgQ3hNmHlH7Sie2xO0p6NYgn_8SLMaWyo9lbzIg_-g&oe=6B18B972)

When a WhatsApp user taps the message’s profile arrow, it displays the contact’s information in a profile view:

![Contact profile view for Dr. Barbara Joana Johnson Esq., showing job title, company, phone numbers, emails, and address](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441391825_1516000578987481_5920245070887074504_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=6YWRKcDuXJwQ7kNvwFHZCKD&_nc_oc=AdosI0sFA4lGEDn2V1d2TfNINKVKfrluN7Mge6JQKhulMvYYZkgcT-H1H_C-P9P5Byo&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=5ORloZiom1KUycNDsa6Dew&_nc_ss=7b289&oh=00_AQTj1b7LG9PL4B4RAcbk-SEqQ7171N0oVG4S7j-RAHU5ig&oe=6B18B627)

Each message can include information for up to 257 contacts, although it is recommended to send fewer for usability and negative feedback reasons.

A contact’s metadata (for example, addresses, birthdays, emails) may not be supported by the recipient, especially on their primary device. Refer to this [documentation⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F378279804439436%2F%3Fcms_platform%3Dandroid&h=AUApiAoZHVdol17MRTpQa9C_ViLcNOuPStsEQ9BEyqjIzgrfMjr3bQhUtzn4pNXe3k-EKbpc8R23wCJ303asv4k1KIEkMH0LqYhyfG4RIaJXM6qwj5DSFbFELOEfvbbcfLK0vSrqNTaVrQ) for the definitions of primary and linked devices.

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a contacts message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "contacts",
  "contacts": [\
    {\
      "addresses": [\
        {\
          "street": "<STREET_NUMBER_AND_NAME>",\
          "city": "<CITY>",\
          "state": "<STATE_CODE>",\
          "zip": "<ZIP_CODE>",\
          "country": "<COUNTRY_NAME>",\
          "country_code": "<COUNTRY_CODE>",\
          "type": "<ADDRESS_TYPE>"\
        }\
        <!-- Additional addresses objects go here, if using -->\
      ],\
      "birthday": "<BIRTHDAY>",\
      "emails": [\
        {\
          "email": "<EMAIL_ADDRESS>",\
          "type": "<EMAIL_TYPE>"\
        }\
        <!-- Additional emails objects go here, if using -->\
      ],\
      "name": {\
        "formatted_name": "<FULL_NAME>",\
        "first_name": "<FIRST_NAME>",\
        "last_name": "<LAST_NAME>",\
        "middle_name": "<MIDDLE_NAME>",\
        "suffix": "<SUFFIX>",\
        "prefix": "<PREFIX>"\
      },\
      "org": {\
        "company": "<COMPANY_OR_ORG_NAME>",\
        "department": "<DEPARTMENT_NAME>",\
        "title": "<JOB_TITLE>"\
      },\
      "phones": [\
        {\
          "phone": "<PHONE_NUMBER>",\
          "type": "<PHONE_NUMBER_TYPE>",\
          "wa_id": "<WHATSAPP_USER_ID>"\
        }\
        <!-- Additional phones objects go here, if using -->\
      ],\
      "urls": [\
        {\
          "url": "<WEBSITE_URL>",\
          "type": "<WEBSITE_TYPE>"\
        }\
        <!-- Additional URLs go here, if using -->\
      ]\
    }\
  ]
}'
```

## Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<ADDRESS_TYPE>`<br>_String_ | **Optional.**<br>Type of address, such as home or work. | `Home` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BIRTHDAY>`<br>_String_ | **Optional.**<br>Contact’s birthday. Must be in `YYYY-MM-DD` format. | `1999-01-23` |
| `<CITY>`<br>_String_ | **Optional.**<br>City where the contact resides. | `Menlo Park` |
| `<COMPANY_OR_ORG_NAME>`<br>_String_ | **Optional.**<br>Name of the company where the contact works. | `Lucky Shrub` |
| `<COUNTRY_CODE>`<br>_String_ | **Optional.**<br>ISO two-letter country code. | `US` |
| `<COUNTRY_NAME>`<br>_String_ | **Optional.**<br>Country name. | `United States` |
| `<DEPARTMENT_NAME>`<br>_String_ | **Optional.**<br>Department within the company. | `Legal` |
| `<EMAIL_ADDRESS>`<br>_String_ | **Optional.**<br>Email address of the contact. | `bjohnson@luckyshrub.com` |
| `<EMAIL_TYPE>`<br>_String_ | **Optional.**<br>Type of email, such as personal or work. | `Work` |
| `<FIRST_NAME>`<br>_String_ | **Optional.**<br>Contact’s first name. | `Barbara` |
| `<FORMATTED_NAME>`<br>_String_ | **Required.**<br>Contact’s formatted name. This will appear in the message alongside the profile arrow button. | `Barbara J. Johnson` |
| `<JOB_TITLE>`<br>_String_ | **Optional.**<br>Contact’s job title. | `Lead Counsel` |
| `<LAST_NAME>`<br>_String_ | **Optional.**<br>Contact’s last name. | `Johnson` |
| `<MIDDLE_NAME>`<br>_String_ | **Optional.**<br>Contact’s middle name. | `Joana` |
| `<PHONE_NUMBER>`<br>_String_ | **Optional.**<br>WhatsApp user phone number. | `+16505559999` |
| `<PHONE_NUMBER_TYPE>`<br>_String_ | **Optional.**<br>Type of phone number, such as cell, mobile, main, iPhone, home, or work. | `Home` |
| `<PREFIX>`<br>_String_ | **Optional.**<br>Prefix for the contact’s name, such as Mr., Ms., Dr., etc. | `Dr.` |
| `<STATE_CODE>`<br>_String_ | **Optional.**<br>Two-letter state code. | `CA` |
| `<STREET_NUMBER_AND_NAME>`<br>_String_ | **Optional.**<br>Street address of the contact. | `1 Lucky Shrub Way` |
| `<SUFFIX>`<br>_String_ | **Optional.**<br>Suffix for the contact’s name, if applicable. | `Esq.` |
| `<WEBSITE_TYPE>`<br>_String_ | **Optional.**<br>Type of website, such as company, work, personal, Facebook Page, or Instagram. | `Company` |
| `<WEBSITE_URL>`<br>_String_ | **Optional.**<br>Website URL associated with the contact or their company. | `https://www.luckyshrub.com` |
| `<WHATSAPP_USER_ID>`<br>_String_ | **Optional.**<br>WhatsApp user ID. If omitted, the message will display an Invite to WhatsApp button instead of the standard buttons.<br>See [Button Behavior](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contacts-messages/#button-behavior) below. | `19175559999` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |
| `<ZIP_CODE>`<br>_String_ | **Optional.**<br>Postal or ZIP code. | `94025` |

## Button behavior

If you include the contact’s WhatsApp ID in the message (via the `wa_id` property), the message will include a **Message** and a **Save contact** button:

![Contacts message for Barbara Johnson with a Message button and a Save contact button below the contact name](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441399296_815661620463689_7258599973025915055_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=2k0_8PzjYF4Q7kNvwEJJ-iI&_nc_oc=Adq9bA15s2HQLQAH-kVMs1-xV_MRNDM_q8SMDtwfJ9WfvJJy-_Ex-HYzl_2aGA5lJTk&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=5ORloZiom1KUycNDsa6Dew&_nc_ss=7b289&oh=00_AQRMGAhuCcu6378czjAAszXSMNHLo-aOQPEXRG-iF0quaA&oe=6B18BFEA)

If the WhatsApp user taps the **Message** button, it will open a new message with the contact. If the user taps the **Save contact** button, they will be given the option to save the contact as a new contact, or to update an existing contact.

If you omit the `wa_id` property, both buttons will be replaced with an **Invite to WhatsApp** button:

![Contacts message for Barbara Johnson with a single Invite to WhatsApp button below the contact name](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441366594_855962089669296_5557083162637364924_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=b3pVlKM_CNsQ7kNvwHN2GtD&_nc_oc=Adoj8UTMFl1ZnTdWj74Ae6_Es9tvf_MuzCpOtpnmHYZAuuUpadaASa5KSi5Bs8bjNMY&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=5ORloZiom1KUycNDsa6Dew&_nc_ss=7b289&oh=00_AQRne0uAozhFd1nx1Gf67yTqO8r5Dgl4r8wclez19kZNkw&oe=6B18A5D7)

## Example request

Example request to send a contacts message with two physical addresses, two email addresses, two phone numbers, and two website URLs.

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "to": "+16505551234",
  "type": "contacts",
  "contacts": [\
    {\
      "addresses": [\
        {\
          "street": "1 Lucky Shrub Way",\
          "city": "Menlo Park",\
          "state": "CA",\
          "zip": "94025",\
          "country": "United States",\
          "country_code": "US",\
          "type": "Office"\
        },\
        {\
          "street": "1 Hacker Way",\
          "city": "Menlo Park",\
          "state": "CA",\
          "zip": "94025",\
          "country": "United States",\
          "country_code": "US",\
          "type": "Pop-Up"\
        }\
      ],\
      "birthday": "1999-01-23",\
      "emails": [\
        {\
          "email": "bjohnson@luckyshrub.com",\
          "type": "Work"\
        },\
        {\
          "email": "bjohnson@luckyshrubplants.com",\
          "type": "Work (old)"\
        }\
      ],\
      "name": {\
        "formatted_name": "Barbara J. Johnson",\
        "first_name": "Barbara",\
        "last_name": "Johnson",\
        "middle_name": "Joana",\
        "suffix": "Esq.",\
        "prefix": "Dr."\
      },\
      "org": {\
        "company": "Lucky Shrub",\
        "department": "Legal",\
        "title": "Lead Counsel"\
      },\
      "phones": [\
        {\
          "phone": "+16505559999",\
          "type": "Landline"\
        },\
        {\
          "phone": "+19175559999",\
          "type": "Mobile",\
          "wa_id": "19175559999"\
        }\
      ],\
      "urls": [\
        {\
          "url": "https://www.luckyshrub.com",\
          "type": "Company"\
        },\
        {\
          "url": "https://www.facebook.com/luckyshrubplants",\
          "type": "Company (FB)"\
        }\
      ]\
    }\
  ]
}'
```

## Example response

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *