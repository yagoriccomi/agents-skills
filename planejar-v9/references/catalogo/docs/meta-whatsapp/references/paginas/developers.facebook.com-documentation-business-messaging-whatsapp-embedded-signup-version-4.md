<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4 -->
WhatsApp Business Platform

Was this helpful?

# Version 4

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

Release date: October 8, 2025. This page is updated as additional products become supported.

To upgrade to the v4 experience, you need to create a new [Facebook Login for Business Configuration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation/#step-2-create-a-facebook-login-for-business-configuration), and select your desired products. Selecting the products will automatically set you to v4.

See [screenshots](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4#use-the-facebook-login-for-business-configuration-to-get-started-with-v4) below.

## Overview of v4 changes

- v4 uses the Phone Number First flow. Business customers enter and verify their business phone number at the start of the flow, before they create or select business assets. This surfaces phone number eligibility and verification issues earlier. See [v4 - Cloud API flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow).
- Simplified onboarding experience for businesses:
  - You can onboard businesses to more business messaging in a single flow ( [see supported products](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4#supported-products)).
  - Asset selection, business information, and permissions are each consolidated onto a single page.
  - Asset admins can share assets from other business portfolios.
  - The flow auto-links phone numbers to Facebook Pages when onboarding to ads that click to WhatsApp via the Marketing API.
  - Value proposition and Terms of Service are clearly presented.
- The [Facebook Login for Business Configuration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4#use-the-facebook-login-for-business-configuration-to-get-started-with-v4) is used to define which products to add into your onboarding flow.

## Learn more

- [v4 - Cloud API flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow)

## Supported products

v4 supports additional business messaging products, enabling businesses to set up and manage multiple communication channels from a single platform:

- **Conversions API (WhatsApp, Instagram, Messenger)**: Track and optimize messaging interactions by selecting the messaging platform you want to monitor, enabling enhanced measurement and optimization.
- **Click to WhatsApp Ads (CTWA)**: Create ads that direct users to initiate WhatsApp conversations with your business.
- **Click to Messenger Ads (CTM)**: Run advertising campaigns that start conversations with users on Facebook Messenger.
- **Click to Direct Ads (CTD)**: Launch Instagram ad campaigns that drive users to direct messaging conversations on Instagram Direct.

## All other supported products

v4 continues to support existing business messaging products, allowing businesses to manage their established communication channels.

- **Cloud API**: Integrate and manage WhatsApp messaging at scale, enabling businesses to send and receive messages, automate workflows, and access advanced messaging features.
- **Marketing Messages API for WhatsApp**: Use this API to manage optimized marketing messaging, providing tools for message analytics, and enhanced customer engagement.
- **WhatsApp Business app user onboarding**: Onboarding WhatsApp Business app users continues to be supported through the [`featureType` parameter](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#step-2-customize-embedded-signup).
- **Partner-led Business Verification (PLBV) support**: [PLBV](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) enables partners to verify businesses after onboarding via Embedded Signup. If you are considering this option, ensure you are an approved Select Solution or Premier Solution Partner, and [approved for access⁠](https://www.facebook.com/business/help/1091073752691122).
- **Automatic Events API**: [Automatic Events API](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/automatic-events-api) notifies your application about key events that occur through Click-to-WhatsApp ads.

## Use the Facebook Login for Business configuration to get started with v4

v4 enables you to easily set up and change which products you want to include in your onboarding flow:

Step 1: Navigate to [App Dashboard](https://developers.facebook.com/apps) \> **Facebook Login for Business** \> **Configurations** to create a new configuration.

Step 2: Select **Embedded Signup** as the login variation.

![Create a Configuration wizard on the Login variation step with WhatsApp Embedded Signup selected](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/588554056_1899889040926861_7735493385836726995_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8Dd8TYWmI3MQ7kNvwGVAaIu&_nc_oc=AdoiSIX6wfNI_MPTmcbmDhbeeB81hHcc_a4NImhx_2uNeATd-Gs2YPBUxT9XoGQICjs&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=Ccy35bRMzhelMh7h3J4hQQ&_nc_ss=7b289&oh=00_AQRJB8QQXKYq-EDWzFzrIXOPv0c2TRCIlX6wsBTJxhL5zw&oe=6B198076)

Step 3: Select which products you want to include in your onboarding flow. Selecting more than one product is optional.

![Create a Configuration Products step with Cloud API, Marketing Messages, Click to WhatsApp Ads, and Conversions API selected](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/589045267_1817285795585343_2603642295217157227_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8u9TbLbD1gAQ7kNvwEMdbuw&_nc_oc=Adqc4wDYXBIwDDx2aw-Rk0nYv5jpV_GHDnV_5vaAxLrLooX9WYZihX_66qXF8zOsikY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=Ccy35bRMzhelMh7h3J4hQQ&_nc_ss=7b289&oh=00_AQQ4QTWCYBg8e6SQuv4gFa0d-vFkrbqStUj_9gO-F6I9iQ&oe=6B1960BD)

Step 4: Copy the configuration id to use inside the Facebook Login SDK.

![Configuration successfully created dialog showing the Configuration ID with a Copy button](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/588573995_1434645688667306_4273697828818050269_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=6OxH7Lu0kScQ7kNvwFHTcEn&_nc_oc=Ado6tMZjzMXRkcVmWf5Vo6512qSBJhBkK3P7F2b4PK_U5sq7SnT84ULFxn4oKnrv368&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=Ccy35bRMzhelMh7h3J4hQQ&_nc_ss=7b289&oh=00_AQS--sjxoGGMaoAupWISKJQoipjYH4hGYYtvOB2ON-Z8Gw&oe=6B197204)

## Required assets and permissions

When you select products for v4, the flow automatically selects all necessary permissions and assets. You will need advanced access for all permissions automatically selected in the flow. If needed, you can select additional assets and permissions. The table below is a reference on what assets and permissions you need depending on what product you would like to offer.

| Product | Required assets | Required permissions (Advanced Access) |
| --- | --- | --- |
| [Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform#whatsapp-cloud-api) | WhatsApp account (WAAC)<br>Messaging account | whatsapp\_business\_management<br>whatsapp\_business\_messaging |
| [Click to WhatsApp (CTWA on Marketing API)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-whatsapp) | WhatsApp account (WAAC)<br>Facebook Pages<br>Ad accounts | ads\_read<br>ads\_management<br>pages\_manage\_ads<br>pages\_read\_engagement<br>pages\_show\_list |
| [Click to Messenger (CTM on MAPI)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-messenger) | Facebook Pages<br>Ad accounts | ads\_management<br>pages\_manage\_ads<br>pages\_read\_engagement<br>pages\_show\_list |
| [Click to Instagram (CTD on MAPI)](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-instagram) | Facebook Pages<br>Ad accounts<br>Instagram accounts | ads\_management<br>pages\_manage\_ads<br>pages\_read\_engagement<br>pages\_show\_list |
| [Marketing Messages API for WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) | WhatsApp account (WAAC)<br>Messaging account | whatsapp\_business\_management<br>whatsapp\_business\_messaging |
| [Conversions API for CTWA](https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging#ads-that-click-to-whatsapp) | WhatsApp account (WAAC) | whatsapp\_business\_manage\_events |
| [Conversions API for CTM](https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging#ads-that-click-to-messenger) | Facebook Pages | page\_events |
| [Conversions API for CTD](https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging#ads-that-click-to-instagram-direct) | Instagram accounts | instagram\_manage\_events |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *