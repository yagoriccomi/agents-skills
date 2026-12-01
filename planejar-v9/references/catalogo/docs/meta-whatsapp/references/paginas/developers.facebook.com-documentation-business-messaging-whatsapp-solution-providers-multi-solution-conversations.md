<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations -->
WhatsApp Business Platform

Was this helpful?

# How to use Multi-Solution Conversations (MSC)

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations.md)

**Multi-Solution Conversations isn’t part of the new WhatsApp account model.**

The new account model replaces it. Your client shares their WhatsApp account, which holds their business phone number, with each partner they work with, and each partner has its own Messaging account.

This page describes the previous model. See [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution) for how the new one works.

## Overview

Multi-Solution Conversations allows businesses to use multiple partners and solutions **on the same phone number**, creating a seamless chat thread experience for their customers.

![Diagram showing Multi-Solution Conversations concept](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/514415965_1411106036830432_6948086596070603950_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Sbs8IdvjtTkQ7kNvwH8vjnw&_nc_oc=AdrfIK0D3TJYv-ywOVPI_3FxXn8v2n59eg5lyNCrMn4Gu0wmlQIJhytfU46ZdTGXZas&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQS9oaLSR7QDJGrj6Hywl4gNZ_Afykhv77ojaC7xe_qs7w&oe=6B18AE3A)

## Requirements

- This feature is currently in a closed beta. Please reach out to your partner manager for more details.
- Your business portfolio must have an [increased messaging limit](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits#increasing-your-limit).
- Businesses with banned or restricted WhatsApp Business accounts (WABA) are not eligible. Use the [Business Support Home⁠](https://business.facebook.com/business-support-home/) to address restrictions.

## Features

- **Simple end-business onboarding via Embedded Sign-up:** Partners can onboard businesses easily through [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations#onboarding-for-msc--embedded-signup-flow-).
- **Payment and template isolation per partner:** Each partner has their own WhatsApp Business Account, their own templates, and their own billing and metrics.

## Limitations

Since this feature is still in beta, some functionality may not work as expected. See [Beta Product Testing Terms⁠](https://www.facebook.com/legal/BetaProductTestingTerms).

## How Multi-Solution Conversations work

![Diagram showing how MSC creates a new WABA shared with each partner](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/577460481_2092717124880571_7578694447380220573_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=jMFpaGdPMDUQ7kNvwHEwK7T&_nc_oc=Adqm0OVJYRnjIofldVa7FqK6P026GTmRpzWNC5AXhiOPkvsZoQNijxAC7zMNXqD4Wwk&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQQtWvh7v3QNwVDyfGekLtnNNp8TfeWo6VwOaaDwRtSWBg&oe=6B18BF26)

The chart above illustrates a new WABA shared with each integrated partner, and assets separated per WABA.

1. Your client shares all phone numbers associated with their WhatsApp Business Account (WABA) to you through the [Embedded Signup flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations#onboarding-for-msc--embedded-signup-flow-).
2. The system creates and shares a new WABA with you.
3. You now have messaging or calling access to the business phone numbers shared with you and can message or manage calls on behalf of your client.

### Supported APIs and usage

Businesses can use a single phone number across one or multiple partners across the following APIs and uses:

- [Messaging via WhatsApp Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages)
- [Calling via WhatsApp Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling)
- [Click-to-WhatsApp Ads via Ads Manager⁠](https://www.facebook.com/business/help/447934475640650?id=371525583593535)

## Additional limitations

**MSC does not currently support:**

- Conversation routing and management: currently, all parties the phone number is shared with receive incoming webhooks. Businesses must work with partners to manage response handling.
- WhatsApp Business app phone numbers
- Phone numbers using the Groups API
- WABA created through Embedded Signup which are used on Ads Manager for Marketing Messages
- [Measurement Partner onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/measurement-partners)

### General limitations

- Only 5 partners or solutions can be enabled per each end-business WhatsApp Business Account (WABA).
- Only 1 partner can attach a catalog to the shared phone number(s) between partners.

### Phone number sharing limitations

Your client cannot share a phone number with the same partner more than once via different WABAs.

For example, your client has a phone number linked to WABA 1 and then shares WABA 1 with Partner 1. If you have the same phone number linked to WABA 2, you cannot also share WABA 2 with Partner 1. If you try to share the phone number, you may receive an error.

## How messaging, calling, and account management works when using MSC

Use the following table to understand how different features and APIs work when using MSC as a partner or business.

### Onboarding

**Value:** Use an existing phone number across multiple partners and solutions.

| Business Experience | Partner Experience |
| --- | --- |
| Your client onboards an existing phone with more than one partner via [Embedded Signup.](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations#onboarding-for-msc--embedded-signup-flow-) | Partners can see the new WABA shared with them within Meta Business Suite settings. |

### Account management

**Value:** Account management as usual

| Business Experience | Partner Experience |
| --- | --- |
| You can perform account management operations via the usual pathways (WhatsApp Manager, API, and so on) based on permissions granted. |

### API usage

**Value:** Enable messaging and calling functions across multiple partners on a single phone number

| Feature | Business Experience | Partner Experience |
| --- | --- | --- |
| - Cloud API Messaging<br>- Marketing Messages API for WhatsApp | Not applicable | - **Send messages:** All partners can send messages via API on the shared phone number(s).<br>  <br>- **Receive messages:** All partners will receive all incoming webhooks on the shared phone number(s). |
| [Cloud API Calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling) | Not applicable | Partners onboarded to the Calling API can make [business-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls), and receive [user-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls).<br>[Learn more about the WhatsApp Business Calling API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling) |
| [Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#create-and-manage-templates) | Not applicable | Partners can create templates as usual by using the new WABA, either through the API or WhatsApp Manager.<br>[Learn how to create and manage message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#create-and-manage-templates) |
| Conversation Routing and Management | Currently, all parties the phone number is shared with receive incoming webhooks.<br>Businesses must work with partners to manage response handling. | Currently, all parties the phone number is shared with receive incoming webhooks.<br>Businesses must work with partners to manage response handling. |

### Billing

**Value:** Simplified, siloed billing ownership per WABA

| Business Experience | Partner Experience |
| --- | --- |
| Businesses can add a payment method to any of the WABAs created and shared with partners. | Partners add their own payment methods to the WABA shared with them, the same as they do today.<br>Each partner is billed only for the messages sent through their app.<br>[Per-message pricing applies.](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#per-message-pricing) |

### Asset management

**Value:** Simplified, siloed asset management per WABA

| Feature | Business Experience | Partner Experience |
| --- | --- | --- |
| Templates | Your client can create and see templates on all WABAs shared with partners. | Partners can only create templates on the WABAs that are shared with them.<br>Partners are not able to see other Partners’ templates. |
| Phone numbers | Phone numbers are a shared resource.<br>Whether the end business or partner adds the phone number, it will be visible to all in WhatsApp Manager. Any new phone numbers added to WABAs using MSC are shared with all partners with access to these MSC WABAs. |

### Offboarding

**Value:** Your client has full control of what partners, assets, and accounts they retain.

| Role/Asset | Business Experience | Partner Experience | Partner Experience |
| --- | --- | --- | --- |
| WABA | Your client can delete the WABA. | Partners cannot delete the WABA shared with them. |  |
| Phone number | Both you and your client can delete a phone number. |  |
| Partner | Your client can remove you. | Not applicable. |  |

## How violations and bans work with MSC

- **Phone number violations**
  - Phone number violations will ban all WABAs across all partners, associated with the phone number.
- **Template violations**
  - Template violations will only apply to the violating WABA.
- **Business portfolio violations**
  - Any bans on the business portfolio will ban all WABAs associated with the phone number.

[Decision appeals](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement#appeals) continue to function as they do today.

## Onboarding for MSC (Embedded Signup flow)

Only available to businesses with a messaging limit of at least 1,000 business-initiated conversations in a rolling 24 hour period.

Once a business meets the eligibility requirements, the MSC flow for Embedded Signup is automatically displayed in the Embedded Signup flow ( [v2 and above](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions#version-2)). Partners don’t need to configure anything in Embedded Signup for this to work.

When businesses sign up to a partner through Embedded Signup, they see the flow below and can choose to share their existing business phone numbers. This onboards them to MSC. Embedded Signup has two experiences, and a given business may see either one randomly. Both experiences are described below.

**Once your client completes the Embedded Signup flow, you do not need to re-register with your client.**

### Embedded Signup flow for businesses (experience 1)

The **Notes** column calls out any MSC-specific notes for each screen.

| Screen | Notes |
| --- | --- |
| [Authentication screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#authentication-screen) | No changes |
| [Authorization screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#authorization-screen) | No changes |
| [Business Asset Selection Screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#business-asset-creation-screen) | Here, you can select a WhatsApp Business account that is already shared with other partner(s). |
| [Phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen) | Select ‘Use a new or existing WhatsApp number’, then click on the dropdown ‘Add a new WhatsApp number’, then select existing WhatsApp Business Account you want to share with current partner. |
| [Permissions review screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#permissions-review-screen) | No changes |
| [Success screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#success-screen) | No changes |

### Embedded Signup flow for businesses (experience 2)

Businesses onboard to MSC by using the Embedded Signup flow. Note that these screenshots may differ as the product evolves.

Step 1: Select the business portfolio.

![Business portfolio selection screen in Embedded Signup](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561250684_1339317894593528_7901913241321161228_n.jpg?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=epdYSHOZJGEQ7kNvwHLNLNr&_nc_oc=AdrJug9Q0egzUWqlO7hLpyxTLzDULHI8DJNIDAxV5ufWaLTcX_n7hnEIhj44KN04t8E&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQQ6pwCFv0UfoHKZT--aa7MFAEzXfp5SJkatP0Sp7_AsyA&oe=6B18A355)

Step 2: Select **Share existing WhatsApp phone numbers**.

![Share existing WhatsApp phone numbers option in Embedded Signup](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/560932723_1339318257926825_6933311255214552210_n.jpg?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=pEPb_V8uhJAQ7kNvwF9-axc&_nc_oc=Adp_fKLS8JgFxit-wRtoOepnBb9lcaNy49ZDT8L5JjwS00yBaWJ1do7e3z6woJbouvc&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQRDm63kJlJoLQXArx02-FGOxHCaG6-mzH12joB52IWsyA&oe=6B18BB82)

Step 3: Your client selects the WABA with the phone number(s) they would like to share. Note that these numbers are only selectable if they have not been shared already with this partner.

![WABA selection screen showing phone numbers to share](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/561279123_1339318087926842_185158341832098536_n.jpg?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=YkWdH-NMEi4Q7kNvwFqMb4x&_nc_oc=Adr7Dn7GAvpE4fZw9e2p6j8KzWAys4Ha9czu9-1Q74bDU5zgp0zSSNiAoXZhZJ945sE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQRgsySrP_wMMAnhZMtqWXfBzSA9WEP82mUJQnWm2zqVsA&oe=6B18BA34)

Step 4: Create a name for the new WhatsApp Business Account being created.

![WhatsApp Business Account naming screen](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561245087_1339318197926831_5102266886972443478_n.jpg?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7EMGTd6paYwQ7kNvwGW5o8h&_nc_oc=AdpJ2u2dk6rnBC8IFtV9UxlTmjwVcEVE_kACSOsjuUawsPwFc-l9GV33Xe6o4wo44_o&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQSjVw8z-4RdMq5xU0uYyX6dYz7uNxOpXX9ap9xEKjvy0A&oe=6B18AFC6)

Step 5: Verify permission information.

![Permissions verification screen in Embedded Signup](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/563466403_1339318091260175_1784292960435920523_n.jpg?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=VLSvahQQ4OYQ7kNvwFCC25v&_nc_oc=AdpI13PFEsyqelVX9TdhHS9ypbRkIrvb6-9xbL3MVNKjTC-8pFYJsMqoHIlEyarr9BE&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQR0-pFRFlVZer_mS6Rkj_ZivYnfGAxZRHfwYIBgZE9TYg&oe=6B18C791)

Step 6: Verify signup information and finish.

![Signup verification and completion screen](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561627451_1339318034593514_8661379492656270102_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Zq8oi39Rbe4Q7kNvwFoXeuU&_nc_oc=AdpZVENFd-7IT9N-IM5vpeOrd4AtyfxXg_HZGPVPK-nj9TyVkSUdD8lBfhvUqFy8Ubs&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=sBfFOkwF0uvfSHhKYu1jQw&_nc_ss=7b289&oh=00_AQTkh0i24g9DCtETVCepFJnLdf_5-miAV4ERVxsQV1mLaw&oe=6B18BD9F)

## Troubleshooting

**The “Share existing WhatsApp phone numbers” option is greyed out**

This can happen for several reasons:

1. Your client already has a solution with the partner they are trying to share the number with.
2. Your client has exceeded the 5 partner maximum for the number.
3. The phone number is not eligible to send 1k messages yet.
4. The phone number has not been registered.

**What can I do if the business phone number goes offline?**

Rarely, a phone number can go offline. To solve this issue, try the following:

1. Register the phone number again: Your client should search each of their WABA activity logs to find which partner registered the phone number first. Then, that partner can register the phone number again.
2. Turn off 2-factor authentication (optional): If your client cannot obtain which partner originally registered the phone number, they can shut off two-factor authentication and have another partner register the number again. [Learn how to disable 2FA on a phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#disabling-two-step-verification).

## Frequently asked questions

**How do I get support?**

For support concerning Multi-Solutions Conversations, choose the **WABiz: Onboarding** topic when opening a [Direct Support⁠](https://business.facebook.com/direct-support/) ticket.

**How can I offboard from MSC?**

To offboard from MSC:

1. Migrate templates (Optional): If there are newly created templates on an MSC-created WABA, migrate them before offboarding. \[Learn how to migrate templates here.\]
2. Submit a WhatsApp support ticket: Use the request type “Embedded Signup - MSC Offboarding” and include the WABA you would like to retain.

**Is MSC supported for Tech Providers, Tech Partners, and Multi-Partner Solutions?**

Yes.

**Will a partner be able to see how many partners a client is using and the specific services/capabilities each partner provides?**

No.

**Does every partner need to register a given business phone number to onboard it to MSC?**

No, only one partner needs to register it. Once the number has been registered, it is ready to be used with new partners without the need to re-register it.

**What happens if a business tries to onboard without having previously registered their phone number(s)?**

An error will be displayed in Embedded Signup, prompting the business to register their number(s).

**If multiple partners respond to messages within the same conversation window, who will be charged?**

[Per-message pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#per-message-pricing) applies.

**What happens if two partners send messages at the same time? Will I get billed twice?**

[Per-message pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#per-message-pricing) applies.

**When will MSC become generally available?**

Mid-2026.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *