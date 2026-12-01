<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update -->
WhatsApp Business Platform

Was this helpful?

# account\_update webhook reference

Updated: Oct 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update.md)

This reference describes trigger events and payload contents for the Messaging account **account\_update** webhook.

The **account\_update** webhook is delivered on your Messaging account, and notifies of changes to the associated WhatsApp account’s [partner-led business verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) submission, the Messaging account’s [authentication-international rate](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) eligibility, or the WhatsApp account’s primary business location, when the Messaging account is shared with a [Solution Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview), [policy or terms violations](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement), offboarding, reconnection, or when the Messaging account is deleted.

## Triggers

- Your WhatsApp account’s partner-led business verification submission is approved, rejected, or discarded.
- A Messaging account is deleted.
- A WhatsApp account or Messaging account is shared (“installed”) or unshared (“uninstalled”) with a partner.
- Your WhatsApp account violates Meta policies or terms.
- A Messaging account becomes eligible for authentication-international rates.
- A Messaging account’s primary business location is set.
- A Messaging account gives the partner access to its ad accounts.
- Your WhatsApp account is restricted due to policy violations or enforcement actions.
- A Messaging account accepts the MM API for WhatsApp terms of service.
- A business customer grants or revokes app permissions for a WhatsApp account or Messaging account.
- A Messaging account’s volume-based pricing tier is updated.
- **New:** A WhatsApp account is offboarded due to a device change or phone number reregistration.
- **New:** A WhatsApp account is reconnected after a device change or phone number reregistration.

- **New:** One of a Messaging account’s business phone numbers moves up a business-initiated calling tier.

## Syntax

```
{
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "changes": [\
        {\
          "value": {\
            "country": "<COUNTRY_CODE>", <!--only included for BUSINESS_PRIMARY_LOCATION_COUNTRY_UPDATE event -->\
            "event": "<EVENT>",\
            "phone_number": "<BUSINESS_DISPLAY_PHONE_NUMBER>", <!-- only included for events about a single business phone number -->\
\
            <!-- only included for AD_ACCOUNT_LINKED event -->\
            "waba_info": {\
              "waba_id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
              "ad_account_linked": "<AD_ACCOUNT_ID>",\
              "owner_business_id": "<BUSINESS_PORTFOLIO_ID>"\
            },\
\
            <!-- only included for ACCOUNT_VIOLATION event -->\
            "violation_info": {\
              "violation_type": "<VIOLATION_TYPE>"\
            },\
\
            <!-- only included for AUTH_INTL_PRICE_ELIGIBILITY_UPDATE event -->\
            "auth_international_rate_eligibility": {\
              "exception_countries": [\
                {\
                  "country_code": "<EXCEPTION_COUNTRY_CODE>",\
                  "start_time": <EXCEPTION_START_TIME>\
                }\
              ],\
              "start_time": <START_TIME>\
            },\
\
            <!-- only included for DISABLED_UPDATE event -->\
            "ban_info": {\
              "waba_ban_state": "<WABA_BAN_STATE>",\
              "waba_ban_date": "<WABA_BAN_DATE>"\
            },\
\
            <!-- only included for VOLUME_BASED_PRICING_TIER_UPDATE event -->\
            "volume_tier_info": {\
              "tier_update_time": <TIER_UPDATE_TIME>,\
              "pricing_category": "<PRICING_CATEGORY>",\
              "tier": "<TIER>",\
              "effective_month": "<EFFECTIVE_MONTH>",\
              "region": "<REGION>"\
            },\
\
            <!-- only included for MM_LITE_TERMS_SIGNED event -->\
            "waba_info": {\
              "waba_id": "<WABA_ID>",\
              "owner_business_id": "<BUSINESS_PORTFOLIO_ID>"\
            },\
\
            <!-- only included for PARTNER_* events -->\
            "waba_info": {\
              "waba_id": "<CUSTOMER_WABA_ID>",\
              "owner_business_id": "<CUSTOMER_BUSINESS_PORTFOLIO_ID>",\
\
              <!-- only included for PARTNER_APP_INSTALLED, PARTNER_APP_UNINSTALLED events -->\
              "partner_app_id": "<PARTNER_APP_ID>",\
\
              <!-- only included if customer onboarded via a multi-partner solution,\
                   omitted from PARTNER_APP_UNINSTALLED events -->\
              "solution_id": "<SOLUTION_ID>",\
              "solution_partner_business_ids": [\
                "<PARTNER_IDS>"\
              ]\
            },\
\
            <!-- only included for PARTNER_REMOVED events where the business\
                 was using both the WhatsApp Business app and Cloud API. -->\
            "disconnection_info": {\
              "reason": "<DISCONNECTION_REASON>",\
              "initiated_by": "<DISCONNECTION_INITIATED_BY>"\
            },\
\
            <!-- only included for PARTNER_CLIENT_CERTIFICATION_STATUS_UPDATE event -->\
            "partner_client_certification_info": {\
              "client_business_id": "<CUSTOMER_BUSINESS_PORTFOLIO_ID>",\
              "status": "<STATUS>",\
              "rejection_reasons": [\
                "<REJECTION_REASONS>"\
              ]\
            },\
\
            <!-- only included for ACCOUNT_RESTRICTION event -->\
            "restriction_info": [\
              {\
                "restriction_type": "<RESTRICTION_TYPE>",\
                "expiration": <RESTRICTION_EXPIRATION>,\
                "remediation": "<REMEDIATION_STEPS>"\
              }\
            ]\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

### Account information for partner events

For `PARTNER_ADDED` and `PARTNER_REMOVED` events, `waba_info` identifies the Messaging account. The `waba_id` value is the Messaging account ID.

For WhatsApp Business app coexistence onboarding, Meta converts the client’s existing WhatsApp Business account into a backward-compatible Messaging account and shares it with your partner business. As a result, you receive a `PARTNER_ADDED` event for the Messaging account.

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<AD_ACCOUNT_ID>`<br>_String_ | Ad account ID. | `633456882212545` |
| `<BUSINESS_DISPLAY_PHONE_NUMBER>`<br>_String_ | Business display phone number the event applies to. Only included for events about a single business phone number, such as `ACCOUNT_VIOLATION` and `ACCOUNT_RESTRICTION` events for calling. | `15550783881` |
| `<BUSINESS_PORTFOLIO_ID>`<br>_String_ | Business portfolio ID. | `131426832456945` |
| `<COUNTRY_CODE>`<br>_String_ | ISO 3166-1 alpha-2 country code of the country where the [business to be based](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location). | `IN` |
| `<CUSTOMER_BUSINESS_PORTFOLIO_ID>`<br>_String_ | Business customer’s business portfolio ID. | `2729063490586005` |
| `<CUSTOMER_WABA_ID>`<br>_String_ | Onboarded business customer’s Messaging account ID. | `365694316623787` |
| `<EVENT>`<br>_String_ | Messaging account event.<br>Values can be:<br>`ACCOUNT_DELETED` — Indicates the Messaging account was deleted.<br>`ACCOUNT_RESTRICTION` — Indicates your WhatsApp account has been restricted due to [policy violations](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement). See `restriction_info` for restriction details.<br>`ACCOUNT_VIOLATION` — Indicates your WhatsApp account violated Meta [policies or terms](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement).<br>`AD_ACCOUNT_LINKED` — Indicates the Messaging account has been onboarded onto Marketing Messages API for WhatsApp through Embedded Signup or Intent API and gives the partner access to its ad accounts.<br>`AUTH_INTL_PRICE_ELIGIBILITY_UPDATE` — Indicates the Messaging account is eligible for [authentication-international rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates).<br>`BUSINESS_PRIMARY_LOCATION_COUNTRY_UPDATE` — Indicates the Messaging account’s [primary business location](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#primary-business-location) has been set.<br>`DISABLED_UPDATE` — Indicates your WhatsApp account violated Meta [policies or terms](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement).<br>`MM_LITE_TERMS_SIGNED` — Indicates that the Messaging account has successfully accepted the MM API for WhatsApp terms of service.<br>`PARTNER_ADDED` — Indicates a WhatsApp account or Messaging account has been shared with a [Solution Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview).<br>`PARTNER_APP_INSTALLED` — Indicates a business customer granted the app one or more permissions.<br>`PARTNER_APP_UNINSTALLED` — Indicates a business customer deauthenticated or uninstalled the app.<br>`PARTNER_CLIENT_CERTIFICATION_STATUS_UPDATE` — Indicates your WhatsApp account’s [partner-led business verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) submission is approved, rejected, or discarded.<br>`PARTNER_REMOVED` — Indicates a WhatsApp account or Messaging account has been unshared with a [Solution Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview).<br>`VOLUME_BASED_PRICING_TIER_UPDATE` — Indicates the Messaging account’s volume-based pricing tier has been updated.<br>**New:**`ACCOUNT_OFFBOARDED` — Indicates the WhatsApp account has been offboarded due to a device change or phone number reregistration.<br>**New:**`ACCOUNT_RECONNECTED` — Indicates the WhatsApp account has been reconnected after a device change or phone number reregistration.<br>**New:**`CALLING_TIER_UPDATE` — Indicates one of the Messaging account’s business phone numbers moved up a [business-initiated calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls) tier, raising the number of calls it can initiate in a rolling 24-hour period. See `phone_number` for the business phone number that moved. | `PARTNER_ADDED` |
| `<DISCONNECTION_INITIATED_BY>`<br>_String_ | Indicates whether the disconnection was initiated by your client or the system. Only included for `PARTNER_REMOVED` events when `disconnection_info` is present.<br>Values can be:<br>`SYSTEM` — The disconnection was system-initiated (for example, due to device inactivity or [enforcement](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement)).<br>`USER` — The disconnection was client-initiated (for example, your client changed their phone number, re-registered on a new device, deleted their WhatsApp account, or registered their business phone number with the consumer WhatsApp app). | `USER` |
| `<DISCONNECTION_REASON>`<br>_String_ | Reason for the disconnection. Only included for `PARTNER_REMOVED` events when the business was using both the [WhatsApp Business app and Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).<br>Values can be:<br>`ACCOUNT_DISCONNECTED` — Your client’s account was disconnected due to [enforcement](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement) or because your client explicitly deleted their WhatsApp account. Can be initiated by either `USER` or `SYSTEM`.<br>`BUSINESS_DOWNGRADE` — Your client registered their business phone number with the consumer WhatsApp app.<br>`CHANGE_NUMBER` — Your client changed their phone number.<br>`COMPANION_INACTIVITY` — A companion device was inactive for approximately 30 days.<br>`PRIMARY_INACTIVITY` — The primary device was inactive for approximately 14 days.<br>`USER_RE_REGISTERED` — Your client re-registered on a new device. | `PRIMARY_INACTIVITY` |
| `<EFFECTIVE_MONTH>`<br>_String_ | Effective month for the volume-based pricing tier update, in `YYYY-MM` format. | `2025-11` |
| `<EXCEPTION_COUNTRY_CODE>`<br>_String_ | ISO 3166-1 alpha-2 country code of the country with a [start time exception](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#exception-countries). | `ID` |
| `<EXCEPTION_START_TIME>`<br>_Integer_ | Unix timestamp indicating authentication-international rate start time for the [exception country](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#exception-countries). | `1751347424` |
| `<PARTNER_IDS>`<br>_Array_ | Strings of business portfolio IDs of the Tech Provider (or Tech Partner) and Solution Partner associated with the [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions). | `"506914307656634","116133292427920"` |
| `<PRICING_CATEGORY>`<br>_String_ | Pricing category for the volume-based pricing tier update. | `UTILITY` |
| `<REGION>`<br>_String_ | Region for the volume-based pricing tier update. | `India` |
| `<REMEDIATION_STEPS>`<br>_String_ | Steps the business can take to remediate the restriction. Only included in `ACCOUNT_RESTRICTION` events, and only when remediation steps are available. See the [account restriction example](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update#account-restriction) for a payload without this field. | `Review your messaging practices and ensure compliance with WhatsApp policies.` |
| `<REJECTION_REASONS>`<br>_Array_ | Rejection reason of the partner-led business verification submission.<br>Values can be:<br>`ADDRESS NOT MATCHING` — The country in the submitted address does not match the country on the client’s business profile. Edit the submission or have your client update their profile and try again.<br>`BUSINESS NOT ELIGIBLE` — Your client is not eligible for verification via partner-provided information. The client can still apply for [Meta business verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) directly.<br>`LEGAL NAME NOT MATCHING` — The legal name in the submission does not match the legal name or business name on the client’s business profile. The system checks for exact, fuzzy, and normalized matches. Edit the submission or have your client update their profile and try again.<br>`LEGAL NAME NOT FOUND IN DOCUMENTS` — The automated document review could not locate the business legal name in the uploaded documents. Common causes include:<br>- The business legal name is not mentioned in the documents<br>- The text in the document is unclear or hard to read<br>`MALFORMED DOCUMENTS` — The uploaded documents could not be processed. The files may be corrupted, password protected, or in an unsupported format.<br>`NONE` — Indicates the submission was not rejected.<br>`WEBSITE NOT MATCHING` — The website domain in the submission does not match the website domain on the client’s business profile. Edit the submission or have your client update their profile and try again. | `LEGAL NAME NOT FOUND IN DOCUMENTS` |
| `<RESTRICTION_EXPIRATION>`<br>_Integer_ | Unix timestamp indicating when the restriction expires. Only included for `ACCOUNT_RESTRICTION` events. | `1641330498` |
| `<RESTRICTION_TYPE>`<br>_String_ | Type of restriction applied to the account. Only included for `ACCOUNT_RESTRICTION` events.<br>Values can be:<br>`RESTRICTED_ADD_PHONE_NUMBER_ACTION` — Business cannot add new phone numbers to the account.<br>`RESTRICTED_BIZ_INITIATED_AND_USER_INITIATED_CALLING` — Business cannot make or receive calls.<br>`RESTRICTED_BIZ_INITIATED_MESSAGING` — Business cannot initiate conversations with customers.<br>`RESTRICTED_BUSINESS_INITIATED_CALLING` — Business cannot initiate outbound calls.<br>`RESTRICTED_CUSTOMER_INITIATED_MESSAGING` — Business cannot respond to customer-initiated messages.<br>`RESTRICTED_DIRECT_SEND_UTILITY_TEMPLATES` — Business cannot send utility templates via Direct Send.<br>`RESTRICTED_USER_INITIATED_CALLING` — Business cannot receive inbound calls from users.<br>`RESTRICTED_USER_INITIATED_CALLING_CALL_BUTTON_HIDDEN` — Call button is hidden from users due to low pickup rates.<br>`RESTRICTED_UTILITY_TEMPLATES` — Business cannot create utility templates. | `RESTRICTED_BIZ_INITIATED_MESSAGING` |
| `<SOLUTION_ID>`<br>_String_ | [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions) solution ID. | `303610109049230` |
| `<START_TIME>`<br>_Integer_ | Unix timestamp indicating start time for all countries with authentication-international pricing for which you do not have an [exception](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates#exception-countries). | `1748780624` |
| `<STATUS>`<br>_String_ | Status of the [partner-led business verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) submission.<br>Values can be:<br>`APPROVED` — Submission has been reviewed and approved.<br>`DISCARDED` — Submission has been discarded due to technical issues or has not made progress for a while.<br>`FAILED` — Submission has been reviewed and rejected. See `<REJECTION_REASONS>` for details.<br>`PENDING` — Submission is pending review.<br>`REVOKED` — Submission has been revoked. | `APPROVED` |
| `<TIER>`<br>_String_ | Volume range for the pricing tier, in `min:max` format. | `25000001:50000000` |
| `<TIER_UPDATE_TIME>`<br>_Integer_ | Unix timestamp indicating when the pricing tier was updated. | `1743451903` |
| `<VIOLATION_TYPE>`<br>_String_ | Violation type.<br>See [Violations](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement-violations) for a list of possible values. | `ADULT` |
| `<WABA_BAN_STATE>`<br>_String_ | Your WhatsApp account’s ban state.<br>Values can be:<br>`DISABLE` — Indicates your WhatsApp account is disabled.<br>`REINSTATE` — Indicates your WhatsApp account has been reinstated.<br>`SCHEDULE_FOR_DISABLE` — Indicates your WhatsApp account has been scheduled to be disabled. | `REINSTATE` |
| `<WABA_BAN_DATE>`<br>_String_ | Indicates when your WhatsApp account was banned. | `April 17, 2025` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Examples

### Account deleted

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "event": "ACCOUNT_DELETED"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Account restriction

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1641330498,\
      "changes": [\
        {\
          "value": {\
            "event": "ACCOUNT_RESTRICTION",\
            "restriction_info": [\
              {\
                "restriction_type": "RESTRICTED_BIZ_INITIATED_MESSAGING",\
                "expiration": 1641330498\
              },\
              {\
                "restriction_type": "RESTRICTED_ADD_PHONE_NUMBER_ACTION",\
                "expiration": 1641330498\
              }\
            ]\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Account violation

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "event": "ACCOUNT_VIOLATION",\
            "violation_info": {\
              "violation_type": "ADULT"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Ad account linked

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1744823932,\
      "changes": [\
        {\
          "field": "account_update",\
          "value": {\
            "event": "AD_ACCOUNT_LINKED",\
            "waba_info": {\
              "owner_business_id": "2329417887457253",\
              "ad_account_linked": "980198427534243",\
              "waba_id": "980198427658004"\
            }\
          }\
        }\
      ]\
    }\
  ]
}
```

### Authentication-international eligibility

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "auth_international_rate_eligibility": {\
              "exception_countries": [\
                {\
                  "country_code": "ID",\
                  "start_time": 1751347424\
                }\
              ],\
              "start_time": 1748780624\
            },\
            "event": "AUTH_INTL_PRICE_ELIGIBILITY_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Disabled update

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "event": "DISABLED_UPDATE",\
            "ban_info": {\
              "waba_ban_state": "REINSTATE",\
              "waba_ban_date": "April 17, 2025"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### MM API for WhatsApp terms of service

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1744823932,\
      "changes": [\
        {\
          "field": "account_update",\
          "value": {\
            "event": "MM_LITE_TERMS_SIGNED",\
            "waba_info": {\
              "owner_business_id": "2329417887457253",\
              "waba_id": "980198427658004"\
            }\
          }\
        }\
      ]\
    }\
  ]
}
```

### Partner added

The following example identifies the Messaging account shared with your partner business. For coexistence onboarding, this is the client’s existing WhatsApp Business account after Meta converts it into a Messaging account. The account keeps its existing ID.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1744823932,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_ADDED",\
            "waba_info": {\
              "waba_id": "980198427658004",\
              "owner_business_id": "2329417887457253",\
              "solution_id": "1715120619246906",\
              "solution_partner_business_ids": [\
                "2949482758682047",\
                "520744086200222"\
              ]\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Partner app installed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1745337174,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_APP_INSTALLED",\
            "waba_info": {\
              "waba_id": "1191624265890717",\
              "owner_business_id": "2329417887457253",\
              "partner_app_id": "5731794616896507",\
              "solution_id": "1715120619246906",\
              "solution_partner_business_ids": [\
                "2949482758682047",\
                "520744086200222"\
              ]\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Partner app uninstalled

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1748477359,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_APP_UNINSTALLED",\
            "waba_info": {\
              "waba_id": "184943124712545",\
              "owner_business_id": "1284923862322270",\
              "partner_app_id": "869361281603019"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Partner-led business verification status

```
{
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743138982,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_CLIENT_CERTIFICATION_STATUS_UPDATE",\
            "partner_client_certification_info": {\
              "client_business_id": "2729063490586005",\
              "status": "APPROVED",\
              "rejection_reasons": [\
                "NONE"\
              ]\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

### Partner removed

The following example identifies the Messaging account that was unshared from your partner business.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1748477359,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_REMOVED",\
            "waba_info": {\
              "waba_id": "980198427658004",\
              "owner_business_id": "2329417887457253"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Partner removed (WhatsApp Business app disconnection)

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "2949482758682047",\
      "time": 1748477359,\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_REMOVED",\
            "waba_info": {\
              "waba_id": "980198427658004",\
              "owner_business_id": "2329417887457253"\
            },\
            "disconnection_info": {\
              "reason": "PRIMARY_INACTIVITY",\
              "initiated_by": "SYSTEM"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Primary business location set

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743138982,\
      "changes": [\
        {\
          "value": {\
            "country": "IN",\
            "event": "BUSINESS_PRIMARY_LOCATION_COUNTRY_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Pricing tiering update

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "volume_tier_info": {\
                "tier_update_time": 1743451903,\
                "pricing_category": "UTILITY",\
                "tier": "25000001:50000000",\
                "effective_month": "2025-11",\
                "region": "India"\
            },\
            "event": "VOLUME_BASED_PRICING_TIER_UPDATE"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Account offboarded

Sent when a WhatsApp account is offboarded due to a device change or phone number reregistration.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "event": "ACCOUNT_OFFBOARDED"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Account reconnected

Sent when a WhatsApp account is reconnected after a device change or phone number reregistration.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "event": "ACCOUNT_RECONNECTED"\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

### Calling tier update

Sent when one of the Messaging account’s business phone numbers moves up a [business-initiated calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls) tier.

The `calling_limit_info` object identifies the phone number’s previous and current calling limit tiers. Supported values are `CALLING_TIER_NO_ACCESS`, `CALLING_TIER_1K`, `CALLING_TIER_15K`, and `CALLING_TIER_UNLIMITED`.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "time": 1743451903,\
      "changes": [\
        {\
          "value": {\
            "phone_number": "15550783881",\
            "event": "CALLING_TIER_UPDATE",\
            "calling_limit_info": {\
              "current_limit": "CALLING_TIER_15K",\
              "previous_limit": "CALLING_TIER_1K"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *