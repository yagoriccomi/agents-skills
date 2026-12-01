<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/bypass-phone-addition -->
WhatsApp Business Platform

Was this helpful?

# Bypass the phone number addition screen

Updated: Oct 27, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/bypass-phone-addition.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

This document describes how to customize Embedded Signup to bypass the [phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen) (shown below). The same customization also bypasses the [phone number verification screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-verification-screen).

![Embedded Signup phone number addition screen](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/464076811_858112679765152_5952854678961541773_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=XAfGu3pUQH8Q7kNvwED2spv&_nc_oc=AdpDTINjnM1pwnC9uwihVnaX71Nr92tH94B77P4HRiCcQj5J3jLK6MeKABmMayJ7RLs&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=TCor4gXVmg_1MbRj4ecrMA&_nc_ss=7b289&oh=00_AQSUHDQHzGTEzCyhgGiKBWlehEz5QwO7RgzeCPLSdLwb9Q&oe=6B18CF4E)

You might not want your business customers to enter or choose a business phone number in the phone number addition screen. You can customize Embedded Signup to skip the screen entirely. However, after a customer successfully completes the customized flow, you must register a phone number for them. To do this, you can [programmatically create and register their business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/registering-phone-numbers). Alternatively, you can build a UI in your app that lets them register a phone number.

## Enabling the feature

The phone number screen bypass is controlled by the `featureType` parameter. To enable it, set `featureType` to `only_waba_sharing` in the [launch method and callback registration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#launch-method-and-callback-registration) portion of the Embedded Signup code:

```
// Launch method and callback registration
const launchWhatsAppSignup = () => {
  FB.login(fbLoginCallback, {
    config_id: '<CONFIGURATION_ID>', // your configuration ID goes here
    response_type: 'code',
    override_default_response_type: true,
    extras: {
      setup: {},
      featureType: 'only_waba_sharing', // set to only_waba_sharing
      sessionInfoVersion: '3',
    }
  });
}
```

When a business customer successfully completes the bypass (`only_waba_sharing`) flow, the [session logging message event](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) has `event` set to `FINISH_ONLY_WABA`:

```
{
  data: {
    waba_id: "<CUSTOMER_WABA_ID>",
    business_id: "<CUSTOMER_BUSINESS_PORTFOLIO_ID>"
  },
  type: "WA_EMBEDDED_SIGNUP",
  event: "FINISH_ONLY_WABA"
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *