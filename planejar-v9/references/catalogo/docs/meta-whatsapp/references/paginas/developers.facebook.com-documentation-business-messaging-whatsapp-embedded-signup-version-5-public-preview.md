<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5-public-preview -->
WhatsApp Business Platform

Was this helpful?

# Version 5 Public Preview

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5-public-preview.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

Release date: October 20, 2026.

v5-public-preview is [v5](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5) with the preview UI, the same relationship as [v4-public-preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4-public-preview) to v4. WhatsApp Business app onboarding defaults, the opt-out, and the session info object are identical to v5.

## Extras configuration

```
extras: {
    version: "v5-public-preview"
}
```

To opt out of WhatsApp Business app onboarding, add `{ name: "whatsapp_business_app_onboarding", enabled: false }` to `features`, as in [v5](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5#opt-out-of-whatsapp-business-app-onboarding).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *