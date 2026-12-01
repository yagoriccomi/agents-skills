<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/whatsapp-business-app-login -->
WhatsApp Business Platform

Was this helpful?

# WhatsApp Business app login

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/whatsapp-business-app-login.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

WhatsApp Business app login is in beta. The behavior described here is still under development, may contain errors, and is subject to change. This document is for the exclusive use of beta testers and is not intended for general distribution.

WhatsApp Business app login lets your business customers onboard to [coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) without a Facebook account. Business customers identify themselves with the phone number already registered on the WhatsApp Business app and approve the connection in the app itself.

This guide assumes that you are familiar with both [coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) and [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview).

## Requirements

Your business customer must meet all of the following requirements:

- They use the latest version of the WhatsApp Business app.
- They have not added their phone number as a WhatsApp account on any Facebook Page.
- They have not added their phone number to any business portfolio. This means that they have not set up the number as a WhatsApp account in [Inbox⁠](https://www.facebook.com/business/help/353293243562513) in Meta Business Suite, and they have not onboarded the number to coexistence or Cloud API.

## Limitations

During the beta test period, you can onboard an unlimited number of business phone numbers with WhatsApp Business app login. This policy may be adjusted during the beta test, and limits may be imposed based on the test outcomes and progress.

Onboarding pauses when the beta test concludes. It may resume during a later testing phase or when the product launches publicly. We cannot guarantee that the product advances to a later testing stage or launches publicly, and we cannot provide a timeline for either.

Business customers who onboard with WhatsApp Business app login are also subject to one further limitation: the WhatsApp account cannot be accessed in Ads Manager.

## Set up Embedded Signup

Create or reuse a [Facebook Login for Business configuration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#step-2-create-a-facebook-login-for-business-configuration) that uses the WhatsApp Embedded Signup login variant. Even if your configuration requests other permissions, access tokens generated through WhatsApp Business app login include only the following permissions:

- `whatsapp_business_management`
- `whatsapp_business_messaging`
- `whatsapp_business_manage_events`

Your business customer does not see any other permission on the permissions screen.

For more details on these permissions, see the [Permissions reference](https://developers.facebook.com/docs/permissions#w).

Send your Facebook Login for Business **configuration ID** to your partner manager or partner engineer for allowlisting. Your app cannot launch WhatsApp Business app login until the configuration ID is allowlisted.

You can reuse your existing code to launch Embedded Signup. Your app must be in Live mode. WhatsApp Business app login is not available for apps in Development mode.

## What your business customer sees

Business customers see the WhatsApp Business app login experience only when they are not already logged in to their Facebook account.

The flow has three phases. These screens may be modified during the beta test.

### Phase 1: Enter the phone number

The business customer launches Embedded Signup and enters the phone number registered on the WhatsApp Business app. Embedded Signup then sends a message to that number from the official Facebook Business Account, and shows a QR code the customer can scan to verify it.

![Embedded Signup screen titled Onboard using the WhatsApp Business app, with a country code dropdown and a WhatsApp Business phone number field filled in](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/775281808_1588698576322124_8990712728884331057_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TdXDshlVAcwQ7kNvwGaU1ES&_nc_oc=AdopJ1wH83HRqn7GZhWMDcd1x2I-gVCOvXwWJ8xUrAPu3FWxcZGTlWpX7H5ML4-OcAY&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQRo0b48HilKKIXc7Z6zqrcuJbJpHDPYtFkQzmHg27BQGA&oe=6B1976F9)

![Embedded Signup screen titled Continue setup on the WhatsApp Business app, showing a QR code to verify the phone number and a link to verify with an access code instead](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/778936350_1588698572988791_4208331912534418381_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ABc2yFQZN4kQ7kNvwHn2BS0&_nc_oc=AdpJ8UqMei0x-9lYSLNHpjbWDbpXdMmTtOhYdAAWwJ9elTGviMKuCQAnAwpqwu3qPJo&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQQzxUNo3bYx-qEmoRlwhdvvjwnO1tN5yJtx2QOOREm_lg&oe=6B1958ED)

### Phase 2: Confirm in the WhatsApp Business app

The business customer opens the WhatsApp Business app, connects to the Business Platform, and chooses whether to share their chat history. The chat history choice cannot be changed later.

![WhatsApp Business app screen titled Connect to the Business Platform, listing that the customer can keep using the app, can share up to 6 months of chat history, and that 1-1 chats will be managed using a secure service from Meta](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/777298580_1588698542988794_4119520021711225805_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=kkBwV4Gp1ccQ7kNvwFLC5zD&_nc_oc=AdoQvFW7GlCdNDCuqRL4tFh13zykrG7Cu2NlnhUeAMKzxEHwmC5mJnBh-eCvqVijNE4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQTA8w6kAWuSilwviqW0BZf_9Azd_tuhu963MsGM0BX-ew&oe=6B195527)

![Share chat history sheet in the WhatsApp Business app with Share all chats selected and Don't share chats as the alternative, noting the decision cannot be changed later](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/778985551_1588698562988792_115306804547273126_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=tnv9sx9rWJ4Q7kNvwGCH06G&_nc_oc=AdqBFpla4mmc0o1XMqQXZ4olrQcVygGpZpDl5DMvOJFpk9Cppxy2xBxBhpyD5Dw95-Y&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQSYQ2ib3n7Zj3paDx7Fv9jsbecXQTxHhMdovIoMWRTPBQ&oe=6B195FE5)

![WhatsApp Business app Connect to the Business Platform screen with a confirmation sheet appearing at the bottom](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/778957974_1588698556322126_2037692026661793168_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=GxKBsVHjGM8Q7kNvwEBBvzq&_nc_oc=Ado2q5khPBuVLfHFpm-PsN6wyTmaShypqnrmveMMylrchfDpf6m_D9eh0Nhjom-oLWM&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQT_zRk7xnKj1xbvHzQQnR5t_W6ibVDYdhN6SD2ipEQJ8A&oe=6B196FCD)

![WhatsApp Business app Business Platform screen with a sheet reading You're connected, finish your final steps on the partner's platform](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/778957785_1588698559655459_5564835047297239203_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TlNYX0aw1XsQ7kNvwFf-Ihx&_nc_oc=AdrBYUMjK6C4bbYyNX-sXRidY7yk_LmLTA8qNq_bvRpE-tkMmlRpP3j_6N_-j6htgZQ&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQTXfeOUVZx0YYenua3_8s2i46CMrqBhu8gr3VX8UusxeQ&oe=6B1955DE)

### Phase 3: Finish in Embedded Signup

Your client returns to Embedded Signup, where Meta converts their existing WhatsApp Business account into a backward-compatible Messaging account. Meta shares your client’s WhatsApp account and converted Messaging account with you. The Messaging account keeps its existing ID, returned in `waba_id`; no partner-specific Messaging account is created. Your client reviews their business information and the permissions shared with you, then finishes the flow.

![Embedded Signup screen reading Connecting your account, this may take a few moments, with a Retry button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/778958153_1588698569655458_4167470869923275726_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ZEFA4dU29j8Q7kNvwFnzyhi&_nc_oc=AdqoGQu_uXf24lzO9NjqBYwNMhtm_Bhv7fzlcKRZR85JVM9jTfS2gBHigrdgRh2yEDU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQQbF0-siqsw3N7870UnfEqUgrVdNfg4HSiZ0hYWcH1hgw&oe=6B1969AB)

![Embedded Signup screen with a banner confirming the WhatsApp Business account has been created, followed by an overview of what the customer can do with Cloud API](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/775506913_1588698589655456_1303613376629696574_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=xrph7eiHJs4Q7kNvwG9dI7W&_nc_oc=Ado1measKo3S-yyFFxwA7g7r_wf2Gzdyegj59qHTK6dFEsuQOakw5PTiE98vM41vbU8&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQQ1-K62TzS51yd4pu1BuwtbZAYVE_b9QkS_PNLnOWHcXg&oe=6B1971A8)

![Embedded Signup screen titled Review your business information, with a time zone dropdown](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/778972717_1588698579655457_8041864717712541394_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=f6TTObFU0GkQ7kNvwGOtnsT&_nc_oc=AdpLLeXIF60GSZQ6eB1d3qBFRj-JrxcDLsW07Rhx5zR4tM8oPL0IdE9tPZWQOw2f-s4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQSeTRVKcwfEBWZqB3qFQ6_BlkhZhq7dPTOqD8BjFq04FA&oe=6B196D18)

![Embedded Signup screen listing the permissions shared with the partner, including managing WhatsApp accounts and accessing conversations in WhatsApp](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/778957845_1588698586322123_2665702810902113691_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=M7t3_OdvRWoQ7kNvwGWwuQo&_nc_oc=AdoVzbTbJW93FRGlXOXuRykyLI8fbrI-ivOzbxALTq0isuqP1AfRT5O2KaKxWe3crb4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQTpkKyEJL4Xmz3WDIbzvUGK5-Ylgykdlr9yhoYPdCRkXQ&oe=6B196455)

![Embedded Signup screen confirming the account is connected to the partner, listing the shared WhatsApp Business account and a Finish button](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/778957849_1588698566322125_4166152002496548395_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=aR6zkO-rEiQQ7kNvwH69wit&_nc_oc=AdoTEBx9WZXtgq0IuuU8HGo_YKygOzBiMnFMvLdRZ9jU1_i3uaKK7svHR-RmTJJcS8E&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQQT7zrYNJMpuEOzFaRzD0P1DbyUG7gO8YxlygDOHFdT9g&oe=6B1977E8)

## After the business customer completes onboarding

Embedded Signup sends its [response callback](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#response-callback) as it does for any other business customer. Follow the standard Cloud API procedures to complete onboarding, but **skip** the step to [register the phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/registering-phone-numbers#step-4--register-the-number). As with coexistence, the number was already registered on the WhatsApp platform when the business customer set up their account on the WhatsApp Business app.

The finish [session log event](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) that Embedded Signup sends to the browser window that spawned the flow also includes `is_wa_login_user: true` in its `data` object.

For this flow, `waba_id` identifies the converted Messaging account, `phone_number_id` identifies the existing WhatsApp Business app phone number, and `business_id` identifies the associated Meta business portfolio. The WhatsApp account ID is not returned during this phase.

## Give business customers access to Meta Business Suite

Starting with the beta release, business customers who onboarded with WhatsApp Business app login can reach their WhatsApp account and Messaging account in Meta Business Suite. Add the following login URL to your product experience to enable this:

```
https://business.facebook.com/business/loginpage/new/?next=https%3A%2F%2Fbusiness.facebook.com%2F%3Fnav_ref%3Dbiz_unified_f3_login_page_to_mbs&login_options%5B0%5D=FB&login_options%5B1%5D=IG&login_options%5B2%5D=SSO&login_options%5B3%5D=WABA&config_ref=biz_login_tool_flavor_mbs
```

This URL presents Facebook, Instagram, and WhatsApp login options. Business customers who choose the WhatsApp option authenticate with their WhatsApp Business app account and then reach Meta Business Suite.

![Meta Business Suite login page titled Log into business tools from Meta, with Login with Facebook and Login with WhatsApp Business App buttons](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/778985403_1588698599655455_6711729441486039675_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=LuMAf2_grZ4Q7kNvwFEqFsy&_nc_oc=AdoDvkKRI2VC4tyP0wYFm7J03U_RTluo9_JRN7m9_xocsw3pkJYcZj82SE6Bhzxo6no&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQTEYR9xJxnHl9d5k4MywkSw9-nF9_Z2nCK1BD0MqzmwSA&oe=6B19798D)

Share this Meta Business Suite URL with your product team so that they can add it to your product experience for WhatsApp Business app login customers.

Signing in has the same three phases as onboarding: the business customer enters the phone number registered on the WhatsApp Business app, confirms in the WhatsApp Business app, and then lands in Meta Business Suite.

![Three browser windows showing the Meta business tools login page, the Log in with WhatsApp Business phone number dialog, and the QR code dialog used to verify the number](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/777824925_1588698596322122_8830245888435153756_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8Agr3-RZFhoQ7kNvwGduGDb&_nc_oc=Ado-z13wd8eEjFcIQYUaceejJzmG4oSDJ18jFVNjXQtuZ5pT90YdA52chKTNCZd4lJ0&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQRbUNSVQ_zIeYcJOe_oP34rvoW1MfSAJxNkqII29naDow&oe=6B196201)

The business customer receives a message from the official Facebook Business Account, scans the QR code shown in Meta Business Suite, and confirms the verification in the WhatsApp Business app.

![Five phone screens showing a Facebook Business notification, the verification message in the WhatsApp Business app, the Log into Meta Business Suite screen, the QR code scanner, and a confirmation that the phone number has been verified](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/778958271_1588698592988789_9078259720849502959_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=rW4hIMCNbzYQ7kNvwHC5-Hs&_nc_oc=Ado9c5w_AwGirRzQR-7bjSfpOfaYL1Xc4r-hDlq2wlTuGTIOLL4nz1FwrnPeHw9kCiA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQRMvENRx3C_ekdPiXWxSgO8G5v2lr5cYm6m_bhxyTtCIA&oe=6B195615)

## Send marketing messages

Starting with the beta release, business customers who onboarded with WhatsApp Business app login can use the [Marketing Messages Lite API](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) to send promotional content, announcements, and campaigns. With it, they can:

- Send marketing message templates to customers who have opted in
- Manage marketing campaigns and audience targeting
- Track delivery status and engagement metrics
- Handle customer opt-in and opt-out preferences

Integrate the Marketing Messages Lite API the same way you would for a standard Cloud API account. The endpoints, authentication methods, and request and response formats are unchanged.

Marketing messages are paid messages. Make sure that your business customers have a valid payment method attached to their Messaging account before you enable the Marketing Messages Lite API for them.

## Coexistence features

The following coexistence features behave the same for accounts onboarded with WhatsApp Business app login:

- Chat history and contact synchronization
- Messaging
- Pricing
- Customer service window

## Manage assets

Business customers who onboarded to coexistence with WhatsApp Business app login can reach WhatsApp Manager and Meta Business Suite, so they can manage assets and templates in the UI instead of only through the API.

To do this, a business customer must be onboarded to coexistence with WhatsApp Business app login and have the appropriate permissions in Meta Business Suite.

### Open WhatsApp Manager from Meta Business Suite

1. Sign in to Meta Business Suite with the login URL above.
2. If they have more than one business portfolio, select the portfolio from the dropdown menu in the top left.
3. Navigate to the **Settings** (gear icon) > **Accounts** \> **Messaging accounts** panel.
4. In the list of Messaging accounts, select the account or click its **Details** link.
5. In the **Summary** tab, click the **WhatsApp Manager** button.

### What business customers can manage in WhatsApp Manager

![WhatsApp Manager Overview panel with navigation for message templates, account tools, and payment configurations, a missing payment method alert, a messaging tiers panel, a business status panel, and a Messaging accounts section](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/814728952_1615346783657303_1873347099888548520_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=MZ9xfpjj2DUQ7kNvwGfmt_8&_nc_oc=AdqD1agozi5Gz05G2FDKLSxNFExfWYOsDtlKQwnYqgkyW1IoiFBUkm5Ai_DyuXtlB8A&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iy6BNkfePCp8ZfKlso46rA&_nc_ss=7b289&oh=00_AQRWHes1XOuIAcRneOSHPFnE7WSvr-Y59qv9xKIsOA8VUQ&oe=6B195C2D)

In the **Phone Numbers** tab, business customers can see every phone number on the Messaging account. Selecting a number shows its status and verification state, display name and profile information, messaging limits and quality rating, and the Messaging account it belongs to.

In **Message Templates**, business customers can see all templates, create templates in the Marketing, Utility, or Authentication category, edit the content or category of an existing template, check whether a template is approved, pending, or rejected, and open template insights and performance metrics.

Business customers can also update their business profile information, configure payment methods, and set up two-factor authentication.

### Request a template category review

WhatsApp periodically reviews templates to confirm that they are categorized correctly. Business customers are notified before a category changes, and they can appeal the decision in Business Support Home:

1. Sign in to Meta Business Suite with the login URL above.
2. Go to [Business Support Home⁠](https://business.facebook.com/business-support-home/).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *