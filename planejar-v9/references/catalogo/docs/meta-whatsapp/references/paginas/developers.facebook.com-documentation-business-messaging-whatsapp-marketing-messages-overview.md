<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview -->
WhatsApp Business Platform

Was this helpful?

# Marketing Messages API for WhatsApp

Updated: Oct 13, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview.md)

## What is the Marketing Messages API for WhatsApp

MM API for WhatsApp is an API for sending marketing messages on WhatsApp that optimizes delivery to reach more of the people most likely to find your messages relevant.

## Key benefits

- **Boost business results**: With our automatic delivery optimizations, you can reach more of the people who will find your messages valuable, which drove more reads and clicks in testing.1

- **Rich ROI insights**: Measurement insights tell you:

  - _Performance benchmarks_, to understand how your message performed compared to similar businesses
  - _Tailored recommendations_, to improve campaign performance
- **Enhance customer experience and engagement**: MM API for WhatsApp helps deliver more relevant and timely marketing messages to WhatsApp users with features like:

  - Automatic creative optimizations (in testing), to apply creative treatments like image animation and filtering for more engaging messages.
  - Richer media formats, like GIFs.
  - Message time-to-live expiration dates, to avoid delayed message delivery for time-sensitive campaigns.
- **Upgrade from Cloud API easily, with consistent reliability and security**: MM API for WhatsApp offers a similar technical schema and the same billing model as Cloud API, and you can use existing phone numbers and MM templates.

For a full list of features and a comparison of the features exclusively available for marketing messages sent via MM API for WhatsApp that are not available on Cloud API, see [Features](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/features).

## Sunsetting support for marketing messages on Cloud API on October 13, 2027

Cloud API will stop supporting marketing messages on **October 13, 2027**. From that date, all WhatsApp marketing message API delivery consolidates on the **Marketing Messages API for WhatsApp**, our next-generation marketing solution built to deliver the right message to more of the right people.

MM API for WhatsApp offers richer features to drive better outcomes for both businesses and people. Your other messaging is unaffected. Service, authentication, and utility messages will continue to be supported on the Cloud API.

_Geographic restrictions apply to some optimization features. See [geographic availability of features](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/get-started#geographic-availability-of-features)._

![Timeline showing the Marketing Messages API for WhatsApp general availability launch on November 19, 2025; the Cloud API marketing messages sunset announcement on October 13, 2026; the restriction for new accounts on April 13, 2027; and the Cloud API marketing messages sunset on October 13, 2027](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/845426219_1637441198114528_1236139422728289347_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=E-6VcSLe928Q7kNvwGZQywR&_nc_oc=AdqCF0Z9REcAHwbPwZvyMb62SH3WJFXf9eZRQz2DyJHFh5ALwwYOOSsQjVVzKGaUCPA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=a16Ng3jJ_156yYpykvjWig&_nc_ss=7b289&oh=00_AQTRy8TKWZ6VY-7lLWKbbyt90lgeXPA6en0gvH1vG2_eJw&oe=6B191991)

## Timeline

- **November 19, 2025**. After months of open beta, Marketing Messages API for WhatsApp goes live to general availability.
- **October 13, 2026**. Global announcement of sunsetting support for marketing messages on Cloud API.
- **April 13, 2027**. Any new Messaging account created on or after this date will not be able to send marketing messages via Cloud API. They can continue to send marketing messages via Marketing Messages API for WhatsApp. Any Messaging accounts created before this date can continue to send marketing messages on Cloud API until October 13, 2027. This milestone is six months before the global sunset to ensure new businesses do not accidentally use the legacy product offering.
- **October 13, 2027**. Global sunset of support for marketing messages on Cloud API. After this date, sending marketing messages on Cloud API will produce an error. Marketing messages can continue to be sent on the next-generation successor API, Marketing Messages API for WhatsApp, or from other surfaces where marketing messages are supported.

**If you haven’t already migrated, here’s what we recommend you do next:**

- **Accept the Marketing Messages API for WhatsApp terms.**
- **Confirm your integration is live** on the Marketing Messages API for WhatsApp endpoint. Most integrations may take about two weeks.
- **Check your reclassified traffic.** Utility messages reclassified as marketing must route to MM API for WhatsApp. Your integration should recognize the classification and route accordingly. See [template message routing guidance](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/route-template-messages) for more detail.

## Footnotes

1. Meta conducted an AB test with approximately 12 million delivered marketing messages sent by advertisers in India between January 1, 2025, and January 31, 2025. The test compared MM API for WhatsApp optimized delivery to standard Cloud API delivery for high engagement messages only (for example, messages with more reads, clicks, and so on) and the analysis consisted of a t-test at a 95% confidence level.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *