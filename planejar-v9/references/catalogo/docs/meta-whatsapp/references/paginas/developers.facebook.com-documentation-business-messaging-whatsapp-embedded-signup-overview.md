<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview -->
WhatsApp Business Platform

Was this helpful?

# Embedded Signup

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

**The account model is evolving.** The **WhatsApp Business Account (WABA)** is splitting into a **WhatsApp account (WAAC)** for phone numbers and business identity and a **Messaging account** for templates, billing, and webhook subscriptions. Your existing IDs and API calls continue to work — existing `waba_id` values are unchanged and now denote Messaging account IDs, and Meta migrates existing clients automatically. See [Account Model Evolution](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/) and [Onboarding changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/). This feature is currently in beta and subject to change.

Embedded Signup is an authentication and authorization interface that is compatible with desktop and mobile. Your business customers use it to generate the assets you need to onboard them to the WhatsApp Business Platform.

The Embedded Signup flow performs three tasks. The flow gathers business-related information from your business customers. It automatically generates all WhatsApp assets that the platform needs. It then grants your app access to these assets, so you can provide your business customers with WhatsApp messaging services.

## How it works

Embedded Signup uses the Facebook Login for Business product and our JavaScript SDK. Once configured, you can add a link or button to your website or portal that launches the flow.

When business customers click the link or button, Embedded Signup opens a new window where they can:

- authenticate their identity using their Facebook or Meta Business Credentials
- accept terms of service for Cloud API, WhatsApp Business, Meta, Marketing Messages API for WhatsApp, and Meta Business Tool Terms
- review the WhatsApp products you requested and accept their terms of service
- grant your app access to their WhatsApp assets
- select an existing business portfolio or create a new one
- select an existing WhatsApp account (WAAC) or create a new one
- enter and verify their business phone number (their own, or one you have provided)
- enter a display name that can appear in place of their number in the WhatsApp client

![Facebook Login for Business window opening the Embedded Signup flow with a Seamlessly connect your account onboarding screen](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/531995822_1112262264200439_63249353490863536_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=aQEpTwsHnrcQ7kNvwG9sWFh&_nc_oc=Adq397nayZ9m_SYrX2msLPRfWSqDM2AfdnG8K27sINN6bui697pKvqBvZ7MDVeCwnwA&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=0-3k3UaJbSZ10XxoKXu2QA&_nc_ss=7b289&oh=00_AQSII-lh8l5tvjwn8zD9cDOmwb0ONHk9n5MeEUeo6fIoQA&oe=6B195340)

Upon successful completion, Embedded Signup returns the customer’s `waba_id`, `phone_number_id`, and an exchangeable token code to the window that spawned the flow. Under the new account model, the standard Cloud API flow associates a WhatsApp account — new or existing — with the phone number and creates a per-partner Messaging account for your integration. WhatsApp Business app [coexistence onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) is an exception: Meta converts the existing WhatsApp Business account into a backward-compatible Messaging account and shares it with you instead of creating a partner-specific Messaging account. In both flows, `waba_id` denotes the Messaging account ID, but its value and format are unchanged — no code changes required. You must send this data to your server and use it in a server-to-server call to:

- exchange the code for a customer-scoped business token
- register the customer’s business phone number for Cloud API use when using standard Cloud API onboarding; as before, skip this step for coexistence because the phone number is already registered
- subscribe your app to webhooks on the customer’s Messaging account
- share your credit line with the customer (Solution Partners only)

See the [Coexistence post-flow steps](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#onboarding-business-customers) for the complete onboarding procedure.

When these steps are complete, the customer’s next action depends on your partner status. If you are a Solution Partner or are partnered with one, the customer can begin using your or your partner’s app for messaging immediately. If you are not a Solution Partner, or not partnered with one, the customer must first attach a payment method to their Messaging account before they can begin messaging.

Meta is testing a new experience in the Embedded Signup flow for all versions. The flow itself is unchanged, but after completion, you see a new **Continue to feature setup** button. Clicking the **Continue to feature setup** button takes you to a new setup guidance page in WhatsApp Manager, which offers next steps on:

- Business verification
- Resolving integrity issues and accessing Business Support Home
- Sending the first message via a partner solution
- Sending business-initiated messages using templates

## Asset ownership

Business customers onboarded via Embedded Signup own all of their WhatsApp assets, which they can use with other Meta solutions such as [Ads that Click to WhatsApp⁠](https://www.facebook.com/business/help/447934475640650).

Business customers also have full access to [WhatsApp Manager⁠](https://business.facebook.com/wa/manage/), which they can use to access their assets. Note that you cannot restrict this access in any way. Refer to the [list of available assets](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4).

## Limitations

### Onboarding limits

By default, you can onboard up to 10 new WhatsApp accounts in a rolling 7-day window. Each account a business customer shares with you counts, so one customer who shares 3 accounts uses 3. Only newly onboarded customers count against this limit. You can see your current onboarded customer count in the **WhatsApp Manager** \> **Partner overview** panel. You will be notified by email if you approach this limit.

If you complete Business Verification, App Review, and Access Verification, your limit is automatically increased to 200 new WhatsApp accounts in a rolling 7-day window. If you need to onboard more than 200 WhatsApp accounts per week, apply to become a [Meta Business Partner⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fpartners%2Fbecome-a-partner&h=AUBlNsyrGm2uIat0ZcZIaSaJmOAIbEs9Jc3TKEbeNOuaYulhoLvVDTg33a8WtaRPFc7ozK0vO28whAKJN4w640NX4btPydFf12zR-YgPqPuu9U5d8kaug0BACDNyW14K0oXQCf2yEhIt3A).

**Note:** Existing WhatsApp accounts that were originally created via the developer app can appear in the Embedded Signup flow. A business phone number that is already on one of these accounts may not be eligible for onboarding.

### Business customer messaging limits

Business customers onboarded via Embedded Signup start with [messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits), which can be increased through API usage.

### Business customer phone number limits

- Business phone numbers can only be registered for use with Cloud API.
- Business phone numbers already in use with the [WhatsApp Business app⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fbusiness-app&h=AUBlNsyrGm2uIat0ZcZIaSaJmOAIbEs9Jc3TKEbeNOuaYulhoLvVDTg33a8WtaRPFc7ozK0vO28whAKJN4w640NX4btPydFf12zR-YgPqPuu9U5d8kaug0BACDNyW14K0oXQCf2yEhIt3A) are supported, but require you customize the flow to enable [WhatsApp Business app user onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).
- Business customers onboarded via Embedded Signup start with [messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits).

## Cloud API flow

The default implementation of Embedded Signup presents your business customers with a series of onboarding screens. See [Cloud API Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow) for descriptions of each screen.

Note that if you know information about your customer’s business, you can [inject this data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data), which can significantly reduce the number of screens that your customers have to interact with.

## Access tokens

Embedded Signup generates [business tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). When a business customer completes the Embedded Signup flow, Embedded Signup returns an exchangeable token code. The JavaScript SDK passes it to your [`FB.login` callback](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#response-callback) as `response.authResponse.code`. You must exchange this code for a business token using a server-to-server call.

If you are a Tech Provider, you will use business tokens exclusively.

If you are a Solution Partner, you will use your [system user access token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) (“system token”) to share your credit line with onboarded business customers, and business tokens for everything else. To share your credit line, the system user who the token represents must meet two requirements. The system user must have granted your app the **business\_management** permission. The system user must also have an **Admin** or **Financial Editor** role on your business portfolio.

## Permissions

Embedded Signup can be configured to support business messaging products for your customers. If you are only interested in the Cloud API flow you need:

- **whatsapp\_business\_management** — necessary if your app needs access to onboarded customer WhatsApp Business account settings and message templates.
- **whatsapp\_business\_messaging** — necessary if your app needs access to onboarded customer business phone number settings, or if your app will be used by customers to send and receive messages.

![Create a Configuration Permissions step with whatsapp_business_management and whatsapp_business_messaging selected in the permissions dropdown](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/557723935_1324509125987117_1998262003463700459_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=wCJklE8oqTIQ7kNvwHiWJOa&_nc_oc=AdpRjZARbZdK68dBehFtBQZQyW2eDHTJ60LjEeVEKjyiKJJkGnkW9F8ZUqpeYac2OIE&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=0-3k3UaJbSZ10XxoKXu2QA&_nc_ss=7b289&oh=00_AQTBkl9LZwmkqOqOx7FdYWqoQ6Qo086ptE1bJg7uL0t_Uw&oe=6B19521F)

You can specify which permissions your app needs during the [implementation](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) process.

Note that while your app is in development mode, these permissions will appear in Embedded Signup’s [authorization screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#authorization-screen) to anyone who has an **admin**, **developer**, or **tester** role on your app. However, once you switch your app to live mode, only permissions that have been approved for advanced access through the [App Review](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/app-review) process will appear in the flow.

## Billing

Before business customers onboarded through Embedded Signup can send messages, billing must be set up. Billing lives on the Messaging account, so each partner on a phone number bills separately. The requirements depend on your partner type.

### Solution Partners

If you are a Solution Partner, you must already have a [line of credit⁠](https://www.facebook.com/business/help/1684730811624773?id=2129163877102343) and have accepted the Credit Allocation API terms in the **Business Settings** \> **Payments** panel in the Meta Business Suite. In addition, you must share your line of credit with any customers as part of the onboarding process.

### Tech Providers and Tech Partners

If you are a Tech Provider or Tech Partner, your onboarded business customers must add a payment method to their Messaging account. They can do this by following the steps described in our [Add a credit card to your WhatsApp Business Platform account⁠](https://www.facebook.com/business/help/488291839463771) Help Center article.

## Sandbox accounts

You can test the Embedded Signup flow using your own Facebook account, but testing this way can result in additional business portfolios, WABAs, and business phone numbers. If you don’t want to add test data to your Facebook account, you can claim a sandbox test account instead, and use it to simulate a business customer completing the flow.

When you complete the flow using the sandbox account, the sandbox account’s [WABA ID, business phone number ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener), and an [exchangeable token code](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#response-callback) will be returned, just as if it were a real customer completing the flow.

### Sandbox account limitations

- Sandbox accounts are valid for 90 days, after which they are deleted automatically. To test again, claim a new sandbox account.
- You can have only one sandbox account at a time. To claim another, delete your current sandbox account first.
- The sandbox account cannot be used to create additional sandbox business portfolios, Messaging accounts, WhatsApp accounts, or business phone numbers; the assets are generated automatically and will appear in the Embedded Signup flow.
- The sandbox account is associated with the developer who claimed it. In order for the sandbox account’s assets to appear in the Embedded Signup flow, that developer must be signed into their Meta developer account.
- You can open the sandbox account’s business portfolio from the sandbox account card on the **Partner Tools** page, using the **View in Business Settings** link.
- You can exchange the returned token code for the sandbox account’s business token and use it to get data on the account’s `waba_id`. You can also send test messages from the sandbox business phone number through Cloud API to up to 5 recipients from the sandbox account card.

### Claiming sandbox accounts

To claim your sandbox account:

1. Navigate to the [App Dashboard](https://developers.facebook.com/apps) \> **WhatsApp** \> **Quickstart** panel.
2. In the **Access Partner Tools** card, click **go to the Partner Tools page**.
3. Click the **Claim sandbox account** button.

![Claim a sandbox account panel describing sandbox WhatsApp Business account testing with a Claim sandbox account button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/513080744_1153803566552470_4289383978669775503_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=__MirrSCEzYQ7kNvwEBTGRf&_nc_oc=Adr_dq4CVlR34kGpK7QIpgAS_j8moJWHsCG_WLndGwUEvbfvy1SrHlRUwzErihgMQ7o&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=0-3k3UaJbSZ10XxoKXu2QA&_nc_ss=7b289&oh=00_AQRfgDT3T0w9EbYJK3G8AszV9wal9YJzan56lWbsfd3eaw&oe=6B197753)

### Deleting sandbox accounts

Meta is releasing sandbox account deletion gradually over several weeks, starting June 25, 2025.

If you are done testing and want to remove the test data created during testing, you can delete your sandbox account. Deleting a sandbox account is irreversible and removes all associated test data. If you accidentally delete your sandbox account but need to test again, you must claim a new one.

To delete your sandbox account:

1. Navigate to the [App Dashboard](https://developers.facebook.com/apps) \> **WhatsApp** \> **Quickstart** panel.
2. In the **Access Partner Tools** card, click **go to the Partner Tools page**, then locate your sandbox account.
3. Click your sandbox account’s **Delete now** link.

![Test integrations panel showing a claimed Sandbox WhatsApp Business account with View account and Delete account buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/511293188_1404444270796306_3723440624353556557_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=WO7jLCwf9dIQ7kNvwFdyGbp&_nc_oc=AdoCE6BEpBSOjt9nUa0r8DYC_GIYNOCVwpyYMh8nhyeFeDmY_hoab5dqCf8658hsCv4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=0-3k3UaJbSZ10XxoKXu2QA&_nc_ss=7b289&oh=00_AQQysFQKKNJkh2N8n3WE8sAIInTasW-Wj_uoE0TEjun3WA&oe=6B1966AC)

## 555 business phone numbers

Business customers can claim up to two 555 business phone numbers. These numbers behave the same way as standard business phone numbers (subject to pricing rules, impacted by quality ratings, and so on), but until their display names are approved, they can send only 5 messages in a rolling 24-hour window. In addition, 555 numbers:

- Have a US country calling code (+1)
- Have a 555 area code
- Are verified automatically
- Cannot be migrated to another WhatsApp account, or used outside of the WhatsApp Business platform

If your business customers are eligible for 555 numbers, the [phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen) will automatically give them the option to choose a 555 number:

![Embedded Signup phone number addition screen with Add a new number selected and phone number and verification method options](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/557624038_1991414544970922_7818680630707794930_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=0jMkQyMTgE8Q7kNvwEAgX0i&_nc_oc=AdqYhJKOCu3glUORMNOiDepCvKNTcwfs5CwL63U-RKdgiaqLejFP6BcnPmaCC9Ibmlk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=0-3k3UaJbSZ10XxoKXu2QA&_nc_ss=7b289&oh=00_AQSlAPOIBpPrOWTAQ8lmcGWJCzKoixhLH1DaNC7yvR83yg&oe=6B198560)

## WhatsApp asset migration

Embedded Signup can be used to migrate onboarded business customer assets in several ways. See [Migrating business customer assets](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support#migrating-business-customer-assets).

## App Review

You will not be able to onboard business customers until your app has been approved for **advanced access** for each of the permissions it requires.

See [App Review](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/app-review) to learn more about App Review and what you must provide in order to complete the process successfully.

## Embedded Signup integration helper

The Embedded Signup Integration Helper is a setup and testing tool within the App Dashboard. The tool allows you to:

- launch Embedded Signup in various flow configurations
- see data that gets returned when a business customer completes the flow
- generate implementation code and onboarding queries, which you can copy and paste into your website, business customer portal, and server
- send API queries to endpoints you will need to use when onboarding customers who complete the flow

You can access the integration helper by navigating to **App Dashboard** \> **WhatsApp** \> **Embedded Signup Builder**.

**Note:** The Embedded Signup Integration Helper is available to apps that have the Facebook Login for Business product and are owned by a business that has accepted the Tech Provider terms or is a Solution Partner. It does not depend on app type.

## Webhooks

As part of the Embedded Signup onboarding process, you must subscribe your app to webhooks on the Messaging account of each business customer who completes the flow.

Meta triggers webhooks and sends them to the callback URL configured on your app, according to the webhook fields you have subscribed to. This means that all webhooks for all of your onboarded business customers will be sent to your app’s callback URL. However, you can override the callback URL on an individual Messaging account or business phone number. See [Webhook Overrides](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/override) to learn how to do this.

## Localization

The Embedded Signup flow is available in 30 languages. The localized flow is automatically triggered based on the language that the business customer uses Facebook in.

Arabic, Czech, Danish, Greek, English (UK), Spanish (Spain), Spanish, Finnish, French (France), Hebrew, Hindi, Hungarian, Indonesian, Italian, Japanese, Korean, Norwegian (bokmal), Dutch, Polish, Portuguese (Brazil), Portuguese (Portugal), Romanian, Russian, Swedish, Thai, Turkish, Vietnamese, Simplified Chinese (China), Traditional Chinese (Hong Kong), Traditional Chinese (Taiwan).

## Next steps

Learn how to [implement Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) into your website or portal.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *