<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data -->
WhatsApp Business Platform

Was this helpful?

# Pre-filling screens

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

If you know details about your customer’s business, such as its name and address, you can inject this data into Embedded Signup. Injecting this data can pre-fill screens or bypass them altogether, reducing the amount of input and interaction required by your customers.

For example, here is the business portfolio screen, pre-filled with business’s name, email address, website, and country:

![Embedded Signup business portfolio screen pre-filled with the business name, email, website, and country.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/465727373_1573223883300812_8312998736298536563_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=f1epXekP51kQ7kNvwGPqvGy&_nc_oc=AdqPc7WgF951GnyVpRMUoCd632A2Nr-xhzhblq77wq4qZ8OFSuCbMl56py0E98xfRgg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=TEdbHzeT48Y71uL01nRu3A&_nc_ss=7b289&oh=00_AQQogTcp7QzFUvlGXPGg11FqJlICJyU-MOk7ksDKIG_-Jg&oe=6B198147)

For the best experience, inject [business portfolio data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data#business-portfolio-data), a [pre-verified number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data#pre-verified-phone-numbers), and [phone profile data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data#phone-profile-data). Injecting this data provides the best experience for your customer, as it:

- entirely pre-fills the business portfolio screen
- bypasses the business phone number verification screen
- automatically sets the business phone number’s profile information in the WhatsApp client

## Embedded Signup integration helper

The Embedded Signup Integration Helper provides a convenient way for you to create pre-filled data payloads and test their impact on the flow. To access the payload tool:

- Navigate to **App Dashboard** \> **WhatsApp** \> **Embedded Signup Builder**.
- Locate the **Embedded Signup Setup** section.
- Locate the **Embedded Signup Pre-fill** row.
- Click the **Edit pre-fill data** button.

## Injecting data

The `FB.login` function, which gets called when a business customer launches Embedded Signup, accepts an object as an argument. Use this object’s `extras.setup` property to inject data:

```
// Launch method and callback registration
const launchWhatsAppSignup = () => {
  FB.login(fbLoginCallback, {
    config_id: '<CONFIGURATION_ID>', // your configuration ID goes here
    response_type: 'code',
    override_default_response_type: true,
    extras: {
      setup: {
        business: {
          // Business portfolio data goes here
        },
        preVerifiedPhone: {
          // Pre-verified phone number IDs go here
        },
        phone: {
          // Phone number profile data goes here
        },
        whatsAppBusinessAccount: {
          // Not supported. Embedded Signup ignores this object.
        }
      },
      featureType: '',
      sessionInfoVersion: '3',
    }
  });
}
```

### Business portfolio data

You can inject the following business portfolio details into the business portfolio screen:

- business portfolio name
- business portfolio email address
- business portfolio website
- business portfolio country (as well as additional address details)
- business phone number

Alternatively, you can inject _just an existing business portfolio ID_, and Embedded Signup automatically injects the portfolio’s existing details into the screen. Injecting just the portfolio ID can be useful if you want a pre-verified phone number to be associated with the customer’s existing business portfolio.

Injecting business portfolio data will pre-fill the business portfolio screen.

![Embedded Signup business portfolio screen with callouts mapping business.name, business.email, business.website, and address.country to their fields.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/465818706_1256612865537779_5095106003564232822_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=x58efEvzXiYQ7kNvwGz1V_T&_nc_oc=AdphohICdyWf1Ocw1pMicNn0lR4vVShyanDjvjMG25HP0sMYHDgjah6mUHr_hnNcbRE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=TEdbHzeT48Y71uL01nRu3A&_nc_ss=7b289&oh=00_AQQmyWgmF6F84w8XP6_KsDy9BytdiwHA1iTD7cPI2c_nTw&oe=6B19629A)

Note that even if you inject data, the business customer can still edit this data using the **Edit** button, if they wish.

When a business customer completes the flow, Embedded Signup uses the business portfolio information you injected to create the business customer’s business portfolio, WhatsApp account, and Messaging account.

#### Business object syntax

The `business` object pre-fills the business portfolio screen. Use the following syntax:

```
setup: {
  business: {
    id: <BUSINESS_PORTFOLIO_ID>,
    name: '<BUSINESS_PORTFOLIO_NAME>',
    email: '<BUSINESS_PORTFOLIO_EMAIL_ADDRESS>',
    website: '<BUSINESS_PORTFOLIO_WEBSITE>',
    address: {
      streetAddress1: '<BUSINESS_PORTFOLIO_STREET_ADDRESS_LINE_1>',
      streetAddress2: '<BUSINESS_PORTFOLIO_STREET_ADDRESS_LINE_2>',
      city: '<BUSINESS_PORTFOLIO_CITY>',
      state: '<BUSINESS_PORTFOLIO_STATE>',
      zipPostal: '<BUSINESS_PORTFOLIO_ZIP_CODE>',
      country: '<BUSINESS_PORTFOLIO_COUNTRY>'
    },
    phone: {
      code: <BUSINESS_PORTFOLIO_COUNTRY_CALLING_CODE>,
      number: '<BUSINESS_PORTFOLIO_PHONE_NUMBER>'
    },
    timezone: '<BUSINESS_PORTFOLIO_TIME_ZONE>'
  }
}
```

#### Business object parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BUSINESS_PORTFOLIO_ID>`<br>_Integer or null_ | **Required if using an existing business portfolio, otherwise set to null or omit to create a new portfolio.**<br>Set to the business customer’s existing business portfolio ID if you want to pre-fill the screen with data already set on the business portfolio, or if you want to associate a pre-verified phone number with this portfolio.<br>If set to a portfolio ID, Embedded Signup checks whether the business customer owns the portfolio.<br>If they own it, Embedded Signup injects its existing data into the flow and ignores all other business object properties.<br>If they do not own it, Embedded Signup ignores the ID and treats it as `null`.<br>Set to `null` (or omit the `id` property entirely) if you want to create a new business portfolio. If the business customer already has a business portfolio, Embedded Signup pre-selects one of their existing portfolios. The injected `business.name`, `business.email`, `business.website`, and `address` values pre-fill the form only when the business customer creates a new portfolio. | `2729063490586005` |
| `<BUSINESS_PORTFOLIO_NAME>`<br>_String_ | **Required if creating a new business portfolio.**<br>Business portfolio name.<br>This name will also be used as the Messaging account name, which is visible in WhatsApp Manager.<br>Maximum 75 characters. | `Wind & Wool` |
| `<BUSINESS_PORTFOLIO_EMAIL_ADDRESS>`<br>_String_ | **Required if creating a new business portfolio.**<br>The business’s email address.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `support@windandwool.com` |
| `<BUSINESS_PORTFOLIO_COUNTRY_CALLING_CODE>`<br>_Integer_ | **Required if injecting a business phone number.**<br>Business phone number country calling code. | `1` |
| `<BUSINESS_PORTFOLIO_PHONE_NUMBER>`<br>_String_ | **Required if injecting a business phone number.**<br>Business phone number, without country calling code. | `6505559999` |
| `<BUSINESS_PORTFOLIO_WEBSITE>`<br>_String_ | **Required if creating a new business portfolio.**<br>The business’s website URL.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `https://windandwool.com/` |
| `<BUSINESS_PORTFOLIO_STREET_ADDRESS_LINE_1>`<br>_String_ | The business’s street address, line 1.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `1 Hacker Way` |
| `<BUSINESS_PORTFOLIO_STREET_ADDRESS_LINE_2>`<br>_String_ | The business’s street address, line 2.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `Suite 1` |
| `<BUSINESS_PORTFOLIO_CITY>`<br>_String_ | The business’s city address.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `Menlo Park` |
| `<BUSINESS_PORTFOLIO_STATE>`<br>_String_ | The business’s state address.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `California` |
| `<BUSINESS_PORTFOLIO_ZIP_CODE>`<br>_String_ | The business’s zip code address.<br>This information will appear in the **Meta Business Suite** \> **Business portfolio** \> **Settings** \> **Business info** panel. | `94025` |
| `<BUSINESS_PORTFOLIO_COUNTRY>`<br>_String_ | **Required if creating a new business portfolio.**<br>Business address [ISO 3166-1 alpha-2⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fen.wikipedia.org%2Fwiki%2FISO_3166-1_alpha-2&h=AUA260QAPooX2aE_PWkqX6-AIIGbbsxwQmCsKBoz1v4US06eQWjOhKnBxlJmX2pJrtUBVJEkniUjKgPHpn5ygD6goUsYNFGAai6O4udHaPrs2egEsl2dtouvnmG0K7Fua237z7zveZSkjw) country code. | `US` |
| `<BUSINESS_PORTFOLIO_TIME_ZONE>`<br>_String_ | The business’s time zone in<br>[UTC offset⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fen.wikipedia.org%2Fwiki%2FList_of_tz_database_time_zones&h=AUA260QAPooX2aE_PWkqX6-AIIGbbsxwQmCsKBoz1v4US06eQWjOhKnBxlJmX2pJrtUBVJEkniUjKgPHpn5ygD6goUsYNFGAai6O4udHaPrs2egEsl2dtouvnmG0K7Fua237z7zveZSkjw) format. | `UTC-07:00` |

#### Example business object

```
setup: {
  business: {
    name: 'Wind & Wool',
    email: 'support@windandwool.com',
    website: 'https://windandwool.com/',
    address: {
      streetAddress1: '1 Hacker Way',
      streetAddress2: 'Suite 1',
      city: 'Menlo Park',
      state: 'California',
      zipPostal: '94025',
      country: 'US'
    },
    phone: {
      code: 1,
      number: '6505559999'
    },
    timezone: 'UTC-07:00'
  }
}
```

### Pre-verified phone numbers

You can inject a [pre-verified business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-verified-numbers) ID into Embedded Signup. If the customer picks that number, Embedded Signup skips the [phone number verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-verification-screen) screen.

The number will appear in the [phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen):

![Embedded Signup phone number addition screen with a verified pre-verified phone number, callout mapping the preVerifiedPhone field.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/465853311_1297615144933767_5353203651542728771_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=jNdSOL8RmmoQ7kNvwFA2Naw&_nc_oc=Adq4liI7D0BsyFd7YbvZYGDSxi6vvblpx_efRG5ZvlQyzkWYL9nWm3ytjufvngBOZpQ&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=TEdbHzeT48Y71uL01nRu3A&_nc_ss=7b289&oh=00_AQSzPP_l_ycXGnNjRqVZLX0jemCcnZtAm1L35WGCQcCEeA&oe=6B196511)

#### PreVerifiedPhone object syntax

The `preVerifiedPhone` object injects a pre-verified phone number ID, which appears as a choice in the phone number addition screen. If the customer picks it, Embedded Signup skips the verification screen. Use the following syntax:

```
setup: {
  preVerifiedPhone: {
    ids: [\
      '<PRE-VERIFIED_PHONE_NUMBER_ID>'\
    ]
  }
}
```

Replace `<PRE-VERIFIED_PHONE_NUMBER_ID>` with a unique, pre-verified business phone number ID.

If you include more than one pre-verified business phone number ID, each valid number appears as a choice in the phone number addition screen.

#### Example preVerifiedPhone object

```
setup: {
  preVerifiedPhone: {
    ids: [\
      '106540352242922'\
    ]
  }
}
```

### Phone profile data

You can inject the following phone number profile data. This data does not pre-fill any Embedded Signup screens, but Embedded Signup populates the business phone number’s profile in the WhatsApp client with it, which is visible to WhatsApp users.

- Phone number profile display name
- Phone number category
- Phone number description

![WhatsApp client Business info profile with callouts mapping phone.displayName, phone.category, and phone.description to the profile.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/466002126_2208553189514290_7696161917337366109_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=_bB_yUE8tUMQ7kNvwGtlOkC&_nc_oc=AdoG5n9Ak3EObiYoxDG6GKnYBjiQHZcGKZC9XXsehcjd0a8QvCyPtLFA1Be4XXYVepE&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=TEdbHzeT48Y71uL01nRu3A&_nc_ss=7b289&oh=00_AQTSMTOHzTceNVanem6fJyL3h5SQpntTDuX-BHjwnRRqMQ&oe=6B197A9F)

If you do not include this data, Embedded Signup sets the category to **Other**, and the business customer must set or edit their profile data on their own.

Your customers can do this in the [**WhatsApp Manager** \> **Account tools** \> **Phone numbers** panel⁠](https://business.facebook.com/latest/whatsapp_manager/phone_numbers/) by selecting their business phone number and accessing the **Profile** tab. You can also provide a way for them to update it programmatically by using the [WhatsApp Business Profile API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-profile-api#post-version-phone-number-id-whatsapp-business-profile).

#### Phone object syntax

The `phone` object populates the business phone number’s profile in the WhatsApp client. Use the following syntax:

```
setup: {
  phone: {
    displayName: '<PHONE_PROFILE_DISPLAY_NAME>',
    category: '<PHONE_PROFILE_DISPLAY_CATEGORY>',
    description: '<PHONE_PROFILE_DISPLAY_DESCRIPTION>'
  }
}
```

#### Phone object parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<PHONE_PROFILE_DISPLAY_NAME>`<br>_String_ | **Required.**<br>Business profile display name, visible to WhatsApp users in the WhatsApp client (see screenshot above). | `Wind & Wool` |
| `<PHONE_PROFILE_DISPLAY_CATEGORY>`<br>_String_ | **Required.**<br>Business profile display category.<br>See the vertical field in the [GET /<WHATSAPP\_BUSINESS\_PHONE\_ID>/`whatsapp_business_profile`](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-profile-api#fields) endpoint reference for a list of possible values. | `APPAREL` |
| `<PHONE_PROFILE_DISPLAY_DESCRIPTION>`<br>_String_ | **Required.**<br>Business phone number profile description.<br>- Maximum 512 characters.<br>- Rendered emojis are supported; however, their Unicode values are not. Emoji Unicode values must be Java- or JavaScript-escape encoded.<br>- Hyperlinks can be included but will not render as clickable links.<br>- Markdown is not supported. | `Bespoke artisan apparel and lifestyle goods from upcoming designers.` |

#### Example phone object

```
setup: {
  phone: {
    displayName: 'Wind & Wool',
    category: 'APPAREL',
    description: 'Bespoke artisan apparel and lifestyle goods from upcoming designers.'
  }
}
```

### Messaging accounts

Embedded Signup does not support the `whatsAppBusinessAccount` object. If you include a WABA ID, Embedded Signup ignores it. It does not use that Messaging account for the pre-verified phone number.

#### WhatsAppBusinessAccount object syntax

The `whatsAppBusinessAccount` object has no effect on the flow and does not appear in any pre-filled screen. The syntax is:

```
setup: {
  whatsAppBusinessAccount: {
    ids: '<WABA_ID>'
  }
}
```

`<WABA_ID>` is a WABA ID. Embedded Signup ignores it, so you do not need to include it.

#### Example whatsAppBusinessAccount object

This example includes a WABA ID with a pre-verified phone number. Embedded Signup ignores the WABA ID.

```
setup: {
  preVerifiedPhone: {
    ids: [\
      '106540352242922'\
    ]
  },
  whatsAppBusinessAccount: {
    id: [\
      '432428883295692'\
    ]
  }
}
```

## Examples

### New business portfolio, pre-verified number, and display profile

```
// Launch method and callback registration
const launchWhatsAppSignup = () => {
  FB.login(fbLoginCallback, {
    config_id: '31602279155865',
    response_type: 'code',
    override_default_response_type: true,
    extras: {
      setup: {
        business: {
          name: 'Wind & Wool',
          email: 'support@windandwool.com',
          website: 'https://windandwool.com/',
          address: {
            streetAddress1: '1 Hacker Way',
            streetAddress2: 'Suite 1',
            city: 'Menlo Park',
            state: 'California',
            zipPostal: '94025',
            country: 'US'
          },
          phone: {
            code: 1,
            number: '6505559999'
          },
          timezone: 'UTC-07:00'
        },
        preVerifiedPhone: {
          ids: [\
            '106540352242922'\
          ]
        },
        phone: {
          displayName: 'Wind & Wool',
          category: 'APPAREL',
          description: 'Bespoke artisan apparel and lifestyle goods from upcoming designers.'
        }
      },
      featureType: '',
      sessionInfoVersion: '3',
    }
  });
}
```

### Existing business portfolio, pre-verified number, and display profile

```
// Launch method and callback registration
const launchWhatsAppSignup = () => {
  FB.login(fbLoginCallback, {
    config_id: '31602279155865',
    response_type: 'code',
    override_default_response_type: true,
    extras: {
      setup: {
        business: {
          id: '2729063490586005'
        },
        preVerifiedPhone: {
          ids: [\
            '106540352242922'\
          ]
        },
        phone: {
          displayName: 'Wind & Wool',
          category: 'APPAREL',
          description: 'Bespoke artisan apparel and lifestyle goods from upcoming designers.'
        }
      },
      featureType: '',
      sessionInfoVersion: '3',
    }
  });
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *