<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/app-only-install -->
WhatsApp Business Platform

Was this helpful?

# App-Only Install

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/app-only-install.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

You can configure Embedded Signup so that only [business tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens) can be used to access assets owned by customers onboarded via the flow. This approach scopes access to the customer’s assets rather than relying on [system tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens), simplifies onboarding for other Meta assets, and supports a larger number of onboardings. Because a business token grants access only to a specific customer’s assets, a compromised token affects fewer assets.

App-Only Install can’t be used to [onboard WhatsApp Business app users](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

## Enabling the feature

To enable this feature, set `features` to `app_only_install` in the Embedded Signup configuration.

```
{
  "config_id": "<CONFIGURATION_ID>",
  "response_type": "code",
  "override_default_response_type": true,
  "extras": {
    "version": "v4",
    "features": [\
      {\
        "name": "app_only_install"\
      }\
    ]
  }
}
```

To enable this feature along with a [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions):

```
{
  "config_id": "<CONFIG_ID>",
  "response_type": "code",
  "override_default_response_type": true,
  "extras": {
    "version": "v4",
    "features": [\
      {\
        "name": "app_only_install"\
      }\
    ],
    "setup": {
      "solutionID": "<SOLUTION_ID>"
    }
  }
}
```

When a business customer successfully completes the flow, the [session logging message event](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) has `event` set to `FINISH`:

```
{
  data: {
    phone_number_id: "<CUSTOMER_BUSINESS_PHONE_NUMBER_ID>",
    waba_id: "<CUSTOMER_WABA_ID>",
    business_id: "<CUSTOMER_BUSINESS_ID>",
  },
  type: "WA_EMBEDDED_SIGNUP",
  event: "FINISH",
}
```

When a business customer successfully completes the flow, you receive an **account\_update** webhook with `event` set to `PARTNER_APP_INSTALLED`.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<PARTNER_BUSINESS_ID_1>",\
      "time": "<WEBHOOK_TRIGGER_TIMESTAMP>",\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_APP_INSTALLED",\
            "waba_info": {\
              "waba_id": "<WABA_ID>",\
              "owner_business_id": "<WABA_OWNER_BUSINESS_ID>",\
              "partner_app_id": "<APP_ID>",\
              "solution_id": "<SOLUTION_ID>",\
              "solution_partner_business_ids": [\
                "<PARTNER_BUSINESS_ID_1>",\
                "<PARTNER_BUSINESS_ID_2>"\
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

If an onboarded business customer uses [Meta Business Suite⁠](https://business.facebook.com/) to uninstall/remove the app, an **account\_update** webhook is triggered with `event` set to `PARTNER_APP_UNINSTALLED`.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<PARTNER_BUSINESS_ID>",\
      "time": "<WEBHOOK_TRIGGER_TIMESTAMP>",\
      "changes": [\
        {\
          "value": {\
            "event": "PARTNER_APP_UNINSTALLED",\
            "waba_info": {\
              "waba_id": "<WABA_ID>",\
              "owner_business_id": "<WABA_OWNER_BUSINESS_ID>",\
              "partner_app_id": "<APP_ID>"\
            }\
          },\
          "field": "account_update"\
        }\
      ]\
    }\
  ]
}
```

You can use the [System User Access Tokens API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/system_user_access_tokens) to get an onboarded business customer’s business token.

```
curl -i -X POST "https://graph.facebook.com/v22.0/<CUSTOMER_BUSINESS_PORTFOLIO_ID>/system_user_access_tokens
  ?appsecret_proof=<APPSECRET_PROOF_HASH>
  &access_token=<ACCESS_TOKEN>
  &fetch_only=true"
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *