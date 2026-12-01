<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/localized-business-verification -->
WhatsApp Business Platform

Was this helpful?

# Localized business verification

Updated: Nov 11, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/localized-business-verification.md)

Localized business verification lets businesses registered in supported countries and regions verify through a trusted local provider instead of uploading documents and waiting for a review. It counts as [business verification⁠](https://www.facebook.com/business/help/2058515294227817), one of the [scaling paths](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits#scaling-paths) for raising a business portfolio’s messaging limit. Document-based business verification remains available to every business.

As a Solution Partner, you don’t need to integrate anything or request access. This document describes which businesses see each option, what your clients see, and answers to common questions.

| Country or region | Provider | Where | Availability |
| --- | --- | --- | --- |
| Mainland China | [Alipay](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/localized-business-verification/#alipay-verification-china) | WhatsApp Manager | Limited test |

## Alipay verification (China)

Alipay verification in WhatsApp Manager is a limited test. Only some eligible businesses see it, and the test may change or end at any time.

Businesses registered in mainland China can verify their business with Alipay directly in WhatsApp Manager. The business’s legal representative confirms their identity in Alipay, and verification usually completes within minutes instead of days.

### How the test works

Meta randomly assigns eligible businesses to a test group or a control group. Only businesses in the test group see Alipay in WhatsApp Manager. Businesses in the control group see the existing business verification options. You can’t request access for a client or move a client to the test group.

### Requirements

A business sees the Alipay option only if all of the following are true:

- Its business portfolio’s country is set to China.
- Its business portfolio is not already verified.
- It is in the test group.

To complete verification, your client also needs:

- Its 18-character Unified Social Credit Code (business registration number).
- The legal representative’s full name and Chinese national ID number, exactly as registered.
- The legal representative, to scan an Alipay QR code on their own phone, in Alipay.
- Someone who can manage the business portfolio’s settings, such as an admin with full control, to start verification in WhatsApp Manager.

Alipay verifies the business portfolio that owns the WhatsApp account.

### Where businesses see the option

Businesses in the test group can start Alipay verification from the **Overview** and **Messaging limits** tabs in WhatsApp Manager. They may also receive an email from Meta that links to Alipay verification.

On the **Overview** tab, the Business Status section shows a “Verify your business with Alipay” card. If messaging is restricted until the business completes verification, a “Restore messaging by using Alipay to verify your business” banner also appears at the top of the tab.

![WhatsApp Manager Overview page with China selected as the market and a Verify your business with Alipay card with a Start verification button under Business Status](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/904610741_1667605421764772_4251697825154830960_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=bgyiH_GPm4YQ7kNvwFIX6vx&_nc_oc=AdpsLZyARZ7NN00kwee4UKCripRdN8UeRf5bhl8eX67dk468XmpyVCW2rBBynviRIDE&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=y5SJLv9wF4Cp6OfNuTaEgg&_nc_ss=7b289&oh=00_AQSCJAQg2WMjP6lepfghr2ADqNuKGNgr9bGMU0b8M5hquA&oe=6B18D7BB)

On **Account tools** \> **Messaging limits**, a “Verify your business with Alipay” card appears while the business portfolio’s messaging limit is 250.

![WhatsApp Manager Messaging limits page at the 250 limit, with a Verify your business with Alipay card offering Verify with Alipay and Verify another way](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/904540824_1667605368431444_5352238685490442241_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=kg5e0pOUWZwQ7kNvwEDZIde&_nc_oc=Adqlm2CXCUIg_sm21ek4Ph33TeryG5xrM7qPuUJedhi8xYz1HO7B_80Kvj5ifmFzTmU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=y5SJLv9wF4Cp6OfNuTaEgg&_nc_ss=7b289&oh=00_AQQSQj2qoFJhTAl8biunDB-AkVFqVgbYvGO9sAFF5tTDNA&oe=6B18ACEF)

### Verify with Alipay

Your client completes verification in three steps.

#### Step 1: Enter business details

- Select **Start verification** on the **Overview** tab, or **Verify with Alipay** on the **Messaging limits** tab.
- Enter the Unified Social Credit Code, the legal representative’s name, and their ID number. These are checked against the Chinese business registry, so they must match the registration exactly.
- Select **Verify with Alipay**. To verify with documents instead, select **Verify another way**, which opens business verification in Security Center.

![Business verification dialog with fields for Unified Social Credit Code, Legal representative name, and Legal representative ID number, and Verify another way and Verify with Alipay buttons](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/904777512_1667605428431438_629216941543438284_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=6AJgYKuRsO8Q7kNvwFT6Dqd&_nc_oc=AdpEaMwybMNVQlgJqUk-fg4p4pMIH12GKv5WoNyohI6Hcvxxrm2pIS_8lyQI4rKrR3A&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=y5SJLv9wF4Cp6OfNuTaEgg&_nc_ss=7b289&oh=00_AQRsnLSBdiZOxaSyd6Vz-tTsKcyLuRroYRH8PBQ-7Eh7Uw&oe=6B18C05D)

#### Step 2: Confirm identity in Alipay

- Select **Scan to verify**. An Alipay page with a QR code opens in a new browser tab.
- The legal representative scans the QR code on their own phone, in Alipay, and completes identity verification.
- When Alipay confirms their identity, WhatsApp Manager shows that the legal representative’s Alipay account is verified.
- If verification fails, go back, correct the details, and try again, or verify with documents in Security Center.

![Business verification dialog titled Confirm identity in Alipay, with a Scan to verify button, a waiting indicator, and Back and Next buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/905457529_1667605425098105_5126400064589684319_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=-0JiJ1QloA0Q7kNvwFQ9FM7&_nc_oc=Adq1lfDmy0r8WCepcPxCFj6bnbDthUXFT9pl1jQ5la1xzFpHgOLqBkfMlUVfidZ8BwU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=y5SJLv9wF4Cp6OfNuTaEgg&_nc_ss=7b289&oh=00_AQR-3OM93U5G_8iaFbOsge1usoglz6-dnvj7NmrlTaeisA&oe=6B18A6DB)

#### Step 3: Verified

WhatsApp Manager confirms that the business is verified. The messaging limit increases once the WhatsApp account is updated.

![Dialog reading Your business is verified, with the verification date, a note that the messaging limit will increase once the WhatsApp account is updated, and a Done button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/903177675_1667605431764771_564325626244934178_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=aETKkOpyeU0Q7kNvwGyqiCr&_nc_oc=AdowMiiSETyfQgdXLbvAFCYiEtVbT8rsZQhZAXD7YlhD7GKmEWLERV8FkHmbrgc1yQ0&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=y5SJLv9wF4Cp6OfNuTaEgg&_nc_ss=7b289&oh=00_AQTufm0mw76EDtKufE5o5nUAHJDsA-pNiKf-3x6gqBDtpQ&oe=6B18BF11)

### FAQ

**Does Alipay verification replace document-based business verification?**

No. It’s a faster option for eligible businesses in the test group. Any business can still verify with documents.

**Why doesn’t my client see the Alipay option?**

Meta assigns eligible businesses to the test group at random, so a business in the control group doesn’t see the option. The option is also hidden when:

- The business portfolio’s country isn’t set to China.
- The business portfolio is already verified.
- The person signed in can’t manage the business portfolio’s settings.
- On the **Messaging limits** tab, the messaging limit is above 250.

**Can I turn on Alipay verification for a client, or start it through the API?**

No. Meta assigns businesses to the test at random, and there is no API for Alipay verification in WhatsApp Manager.

**My client already verified with Alipay for ads. Do they need to verify again?**

Yes. Alipay verification for ads doesn’t verify your client’s business for WhatsApp.

**Does Alipay verification cost anything?**

No.

**What information does Alipay verification collect?**

Your client’s Unified Social Credit Code and the legal representative’s full name and national ID number. Meta shares these with Alipay to perform the identity check. The legal representative completes identity verification entirely within Alipay. See the [Meta Privacy Policy⁠](https://www.facebook.com/privacy/policy/).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *