<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/custom-flows -->
WhatsApp Business Platform

Was this helpful?

# Customizing the default flow

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/custom-flows.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

This document provides an overview of the ways you can customize Embedded Signup’s default flow. You can use these options to present different versions of the flow to your business customers.

## Onboard WhatsApp Business app users

You can configure Embedded Signup to [allow business customers to onboard using their existing WhatsApp Business app account and phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users):

![Embedded Signup Select your setup screen with options to connect an existing WhatsApp Business app account or start with a new phone number](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/477341352_1809983926468415_3794578338113490554_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8nngqKoBTdsQ7kNvwH_2VJf&_nc_oc=AdoO75nmIuvgXBPpmDZiCvSEsPvb-emmdgd7jLkitO2NrUUGycyKptoIpFxUaIndhNg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=o8F6Df2Ga84hqadYNnvR8Q&_nc_ss=7b289&oh=00_AQQdjhS91JWCBd8FTum7SFtmdWJ10CZn5yPJwxkoTgv88w&oe=6B18A21B)

After a business customer completes onboarding with this option, they can use your app to message WhatsApp users at scale. They can also continue to send messages on a one-to-one basis using the WhatsApp Business app.

## Pre-filling screens

You can pre-fill many of Embedded Signup’s default flow screens with a business customer’s business data. [Pre-filling screens](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data) can reduce the amount of input and interaction your business customers need, and shorten the flow.

![Embedded Signup Review your business details screen with pre-filled business name, phone number, email, website, and country fields](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/465727373_1573223883300812_8312998736298536563_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=soOMK8RY5pIQ7kNvwHNs7KN&_nc_oc=AdoEwBahWlBuEqNjs_BmBE-ObhL5pCxYWv9ICsOZ7GwKNoGrQqr2hZ28Pzt8gh_zkpQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=o8F6Df2Ga84hqadYNnvR8Q&_nc_ss=7b289&oh=00_AQR8q_Dsstd1jECfUY6r2ee12EFYtHFaBQJrDjHrkyexag&oe=6B18A047)

## Bypassing phone number addition and verification

You can customize Embedded Signup to entirely [skip the phone number addition and verification screens](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/bypass-phone-addition). Skipping these screens can be useful if you don’t want business customers to have to enter a phone number, retrieve the verification code, and verify it.

![Embedded Signup Add a phone number for WhatsApp screen with a phone number field and Text message or Phone call verification options](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/464076811_858112679765152_5952854678961541773_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=XAfGu3pUQH8Q7kNvwFyX6BL&_nc_oc=AdqbUahT1zPa8FoB2ARr8ncli4dmzVbWheilYXJqs6IJGCQ-4jWUEJw8fVC2zNCJe4M&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=o8F6Df2Ga84hqadYNnvR8Q&_nc_ss=7b289&oh=00_AQQe_lsW1b-JML-cIU-mwY-OrLlMhmVr-_ikjKdhg-XXWA&oe=6B18970E)

![Embedded Signup Verify your phone number screen with a six-digit verification code entry and a Code sent successfully confirmation](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/464106774_850690680604728_8102449662662242044_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=3JbricWnU3oQ7kNvwF4HiLp&_nc_oc=AdoIvaoea_iQ1eNw19Z2YO8GgxWbd0pQ6Rh96yxgH2WJw8mFBF7gTfQjd9tS_pflKHY&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=o8F6Df2Ga84hqadYNnvR8Q&_nc_ss=7b289&oh=00_AQSbwJGnZN6FJwn0If-3V_Oa-Dw0fILpj-1NdMNgCfFf7w&oe=6B18BEC7)

## App-only install

By default, Embedded Signup returns tokens that your app can use to access assets owned by business customers onboarded through the flow. [App-only install](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/app-only-install) is a way to configure Embedded Signup so that only business tokens can access those assets. This does not affect the flow itself, only which tokens your app must use.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *