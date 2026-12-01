<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/upcoming-messaging-limits-changes -->
WhatsApp Business Platform

Was this helpful?

# Upcoming changes to messaging limits

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/upcoming-messaging-limits-changes.md)

The changes described in this document are now live, and are only here for reference purposes. Our [Messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) document has been updated to reflect these changes.

We currently calculate and set messaging limits on a per-number basis. **Starting October 7, 2025**, we will instead calculate and set messaging limits on a business portfolio basis, and all business phone numbers within each portfolio will share them.

Existing business portfolios will have their messaging limit set to the highest limit of any phone number within their portfolio (for example, if a portfolio has a phone number with a limit of 100K and other phone numbers with lower limits, the portfolio’s limit will be set to 100K).

These portfolio-based limit changes will result in:

- **Faster access to higher limits**, with upgrades within 6 hours (compared to the current 24 hours) and immediate access to the portfolio’s limits for newly registered numbers.
- **Greater flexibility**, allowing you to have as many phones as needed without requiring additional phones to access higher limits, since all phones share the portfolio’s limit.
- **Reduced administrative burden and operational costs**, by minimizing the need for unnecessary phone numbers.

## Changes

|  | Before October 7, 2025 | Starting October 7, 2025 |
| --- | --- | --- |
| **Where are limits set?** | On individual business phone numbers.<br>For example, phone number A could have a limit of 10K but phone number B could have a limit of 100K. | On individual business portfolios.<br>For example, a portfolio with two business phone numbers could have a limit of 100K, and both phone numbers share the 100K limit. |
| **Starting limit for newly created business portfolios** | Not applicable | 250 |
| **Starting limit for a newly registered number** | 250 | Shares the messaging limit set on the business portfolio. |
| **Limit upon becoming eligible for automatic scaling** | 1,000 | 2,000 |
| **Time to increase limit via automatic scaling** | We increase the limit 24 hours after you meet the criteria. | Limit increased 6 hours after meeting criteria. |
| **Phone number quality states** | The **Flagged** [phone number quality⁠](https://www.facebook.com/business/help/896873687365001) state is possible.<br>If your business phone number quality rating has been set to **Flagged** for the last 7 days, we will decrease its limit by one level, immediately. | The **Flagged** [phone number quality⁠](https://www.facebook.com/business/help/896873687365001) state is no longer possible.<br>If your business phone number quality rating drops, its messaging limit will not be downgraded. |
| **Automatic scaling criteria** | - Your business phone number is connected<br>- Your business phone number quality rating is **Medium** or **High**<br>- In the last 7 days, your business has utilized at least half of your current messaging limit | - You are sending [high-quality messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-quality) across all of your business phone numbers and templates.<br>- In the last 7 days, your business has utilized at least half of your current messaging limit |
| **Webhooks** | [business\_capability\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/business_capability_update) webhook:<br>- `max_daily_conversation_per_phone` value indicates business phone numbers’ messaging limit.<br>[phone\_number\_quality\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_quality_update) webhook:<br>- `current_limit` value indicates business phone numbers’ messaging limit or [throughput level](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput). | [business\_capability\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/business_capability_update) webhook:<br>- The webhook will include a new `max_daily_conversations_per_business` parameter, which indicates the business portfolio’s messaging limit (`2000`, `10000`, `100000`, or `UNLIMITED`).<br>- The existing `max_daily_conversation_per_phone` parameter will now indicate the business portfolio’s messaging limit (values same as above). We will remove this parameter in February 2026.<br>[phone\_number\_quality\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_quality_update) webhook:<br>- The webhook will include a new `max_daily_conversations_per_business` parameter that describes the portfolio’s messaging limit (values same as above).<br>- The existing `current_limit` value will now indicate the business portfolio’s messaging limit or the business phone number’s [throughput level](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput). The parameter will be removed in February 2026. |
| **Throughput eligibility requirements** | For a business phone number to become eligible for [1,000 messages per second](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput):<br>- The business phone number must be able to initiate an [unlimited number of messages in a rolling 24-hour period](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits).<br>- The business phone number must have a **Medium** [quality rating⁠](https://www.facebook.com/business/help/896873687365001) or higher. | For a business phone number to become eligible for [1,000 messages per second](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput):<br>- The business portfolio associated with the phone number must have an unlimited messaging limit.<br>- The business phone number must be used to message 100K or more unique WhatsApp user phone numbers, outside of a [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows), within a moving 24-hour period.<br>- The business phone number must have a **Medium** [quality rating⁠](https://www.facebook.com/business/help/896873687365001) or higher.<br>If you meet our eligibility requirements, we will automatically upgrade your business phone number to 1,000 messages per second within 12 hours. |
| **Endpoints** | To get a business phone number’s current messaging limit, request the `messaging_limit_tier` field on the [business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#get-version-phone-number-id). | To get a business portfolio’s current messaging limit, request the (new) `whatsapp_business_manager_messaging_limit` field on the [business portfolio](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business#Reading), or a [WhatsApp Business account](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api#get-version-waba-id) or [business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#get-version-phone-number-id) within the portfolio.<br>You can request this field directly on any of these resources, or indirectly using field expansion with any endpoints that return business portfolios, WhatsApp Business accounts, or business phone numbers. |

## WhatsApp Manager changes

Starting October 7, 2025, the [WhatsApp Manager⁠](https://business.facebook.com/wa/manage/home/) \> **Overview** panel’s **Limits** section will be updated to reflect portfolio-based limits and scaling information:

![WhatsApp Manager Overview panel showing portfolio-based limits and scaling information](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/535511614_796668959479707_3472246252312886870_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=zelkNNb8gxoQ7kNvwFJLWcQ&_nc_oc=AdqyDre-RESpmUbvRr7tx4B0qj-hrnSJ0zZrASp_dhjsBdzeoZeBrtWorGlRIabHMHk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=okIWMqOEBD7JzyQRSnoVNg&_nc_ss=7b289&oh=00_AQQ9s4mKKoRUT9RPTjI1iqhMKKhMCbvMxhd0bnOFliY5KQ&oe=6B18489D)

In addition, a new **Messaging Limits** panel will be added to WhatsApp Manager, displaying your business portfolio’s current limit and scaling information:

![WhatsApp Manager Messaging Limits panel showing current portfolio limit and scaling status](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/535132607_2167690997071606_2519788358245522587_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=yqtSwyEQMM4Q7kNvwFDQUtS&_nc_oc=AdrRPK6BIyI2kO8IpBeocVfSLrgKvL6IIu9wNGYYcBKZe-Muw9u8vECUrUiHG7VvtfI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=okIWMqOEBD7JzyQRSnoVNg&_nc_ss=7b289&oh=00_AQT7Duew3fo0f_Wf0ST68Omy12l_1Qyb9aOaOY6c8KuLvg&oe=6B182E19)

## Upcoming change support

If you are an Enterprise Developer and run into any issues or have technical questions related to changes mentioned in Messaging limits, [open a Direct Support ticket](https://developers.facebook.com/documentation/business-messaging/whatsapp/support#enterprise-developer-support), using **Topic: “WABiz: Account & WABA”** and **Request Type: “Messaging Limits”**. If you have multiple Meta business accounts, be sure to select the appropriate account.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *