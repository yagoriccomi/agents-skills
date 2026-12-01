WhatsApp Business Platform

Was this helpful?

# Contacts messages

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contacts-messages.md)

Contacts messages allow you to send rich contact information directly to WhatsApp users, such as names, phone numbers, physical addresses, and email addresses.

![Annotated contacts message diagram labeling the formatted name Barbara Johnson, profile arrow, Message button, and Save contact button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/441381765_2668119610015051_1596469393832242771_n.png?_nc_cat=104&ccb=1-7&_nc_sid=e280be&_nc_ohc=tQlgZTqMWY0Q7kNvwHhEFuz&_nc_oc=AdqFmACOQ2zpAVGQmtDWN3ejZHAMkj64cb2cjWVwG8sPPD9BMo9n9vJac4JRnSWaJ6M&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=wF-unU3ddqXAO0CFdjuhJQ&_nc_ss=7b289&oh=00_AQCuYDeZJelo1lV9w4UTh6C1t39O3pYpuA17J55I3lcA4g&oe=6A6FC132)

When a WhatsApp user taps the message’s profile arrow, it displays the contact’s information in a profile view:

![Contact profile view for Dr. Barbara Joana Johnson Esq., showing job title, company, phone numbers, emails, and address](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441391825_1516000578987481_5920245070887074504_n.png?_nc_cat=100&ccb=1-7&_nc_sid=e280be&_nc_ohc=v6CMOtoo8Z8Q7kNvwFrj7je&_nc_oc=Adocd2-phW1Ew4azrQFuP68R1Mt4kcwczifu3fD7pzNByqjZdQyeiWneFQwjg_F8ikE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=wF-unU3ddqXAO0CFdjuhJQ&_nc_ss=7b289&oh=00_AQC007hr03BUFz35Lyo5ZaZsVqSUDLm9CIRAQwSkKVxpfA&oe=6A6FBDE7)

Each message can include information for up to 257 contacts, although it is recommended to send fewer for usability and negative feedback reasons.

A contact’s metadata (for example, addresses, birthdays, emails) may not be supported by the recipient, especially on their primary device. Refer to this [documentation⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F378279804439436%2F%3Fcms_platform%3Dandroid&h=AUAa0IRb2h9O3xF3nNuj5InJgH8L2_leKTick32s-rJQIFsYzIOuQrYdTwui5gJk5PYZ9TPcwpw3fy6P_BzECmcdVGh3cYqc_DLIzwQZI5jltgL_0pnNkTt4urq17PamIS2IFexHIpNcaw) for the definitions of primary and linked devices.

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send a contacts message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "contacts",
  "contacts": [\
    {\
      "addresses": [\
        {\
          "street": "<STREET_NUMBER_AND_NAME>",\
          "city": "<CITY>",\
          "state": "<STATE_CODE>",\
          "zip": "<ZIP_CODE>",\
          "country": "<COUNTRY_NAME>",\
          "country_code": "<COUNTRY_CODE>",\
          "type": "<ADDRESS_TYPE>"\
        }\
        <!-- Additional addresses objects go here, if using -->\
      ],\
      "birthday": "<BIRTHDAY>",\
      "emails": [\
        {\
          "email": "<EMAIL_ADDRESS>",\
          "type": "<EMAIL_TYPE>"\
        }\
        <!-- Additional emails objects go here, if using -->\
      ],\
      "name": {\
        "formatted_name": "<FULL_NAME>",\
        "first_name": "<FIRST_NAME>",\
        "last_name": "<LAST_NAME>",\
        "middle_name": "<MIDDLE_NAME>",\
        "suffix": "<SUFFIX>",\
        "prefix": "<PREFIX>"\
      },\
      "org": {\
        "company": "<COMPANY_OR_ORG_NAME>",\
        "department": "<DEPARTMENT_NAME>",\
        "title": "<JOB_TITLE>"\
      },\
      "phones": [\
        {\
          "phone": "<PHONE_NUMBER>",\
          "type": "<PHONE_NUMBER_TYPE>",\
          "wa_id": "<WHATSAPP_USER_ID>"\
        }\
        <!-- Additional phones objects go here, if using -->\
      ],\
      "urls": [\
        {\
          "url": "<WEBSITE_URL>",\
          "type": "<WEBSITE_TYPE>"\
        }\
        <!-- Additional URLs go here, if using -->\
      ]\
    }\
  ]
}'
```

## Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `<ACCESS_TOKEN>` |
| `<ADDRESS_TYPE>`<br>_String_ | **Optional.**<br>Type of address, such as home or work. | `Home` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v25.0 |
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
| `<WHATSAPP_USER_ID>`<br>_String_ | **Optional.**<br>WhatsApp user ID. If omitted, the message will display an Invite to WhatsApp button instead of the standard buttons.<br>See [Button Behavior](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/contacts-messages#button-behavior) below. | `19175559999` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required.**<br>WhatsApp user phone number. | `+16505551234` |
| `<ZIP_CODE>`<br>_String_ | **Optional.**<br>Postal or ZIP code. | `94025` |

## Button behavior

If you include the contact’s WhatsApp ID in the message (via the `wa_id` property), the message will include a **Message** and a **Save contact** button:

![Contacts message for Barbara Johnson with a Message button and a Save contact button below the contact name](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/441399296_815661620463689_7258599973025915055_n.png?_nc_cat=102&ccb=1-7&_nc_sid=e280be&_nc_ohc=-JACfRK9g3wQ7kNvwFEFUNR&_nc_oc=AdqUak2DhHn2achMUXxotmAPvltba06bnUqQlfWIrgI_rckhf2RRxH4beCLhzrh67d4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=wF-unU3ddqXAO0CFdjuhJQ&_nc_ss=7b289&oh=00_AQApO1JlFVEmuxVRuGvZcWDoO7npceKZSROr_YL6ETc0Tg&oe=6A6FC7AA)

If the WhatsApp user taps the **Message** button, it will open a new message with the contact. If the user taps the **Save contact** button, they will be given the option to save the contact as a new contact, or to update an existing contact.

If you omit the `wa_id` property, both buttons will be replaced with an **Invite to WhatsApp** button:

![Contacts message for Barbara Johnson with a single Invite to WhatsApp button below the contact name](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/441366594_855962089669296_5557083162637364924_n.png?_nc_cat=111&ccb=1-7&_nc_sid=e280be&_nc_ohc=roPbg29jAikQ7kNvwHGs6S6&_nc_oc=AdoyzabH7OzRay9vzuyhzHvjw2Io1s84QXn5eZtfwS7f7qQO2_W0fKRvksdFcIo63zU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=wF-unU3ddqXAO0CFdjuhJQ&_nc_ss=7b289&oh=00_AQAu_NUM1rOSNYRqjPJ-LlaEHXK3HV36J8CL1nE-21TWdA&oe=6A6FE5D7)

## Example request

Example request to send a contacts message with two physical addresses, two email addresses, two phone numbers, and two website URLs.

```
curl 'https://graph.facebook.com/v25.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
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
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *