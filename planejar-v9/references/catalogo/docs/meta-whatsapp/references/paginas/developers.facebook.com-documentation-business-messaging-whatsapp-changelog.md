<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog -->
WhatsApp Business Platform

Changelog

Updated: November 16, 2026

[Get notified](https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog/rss/)

* * *

Changelog (308)

Search Changelog

November 16, 2026

_Embedded Signup_

Added new Embedded Signup error codes with more specific messages for phone number, verification code, and WhatsApp Business app number errors. For example, a number that is already registered on WhatsApp now returns `3441069` or `3441070` instead of `2494064`. Older codes can still appear in some cases. See [Embedded Signup flow errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors).

* * *

November 13, 2026

_WhatsApp Manager_

Added [Localized business verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/localized-business-verification). In a limited test, some businesses registered in mainland China can [verify with Alipay](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/localized-business-verification#alipay-verification-china) in WhatsApp Manager. Solution Partners don’t need to integrate anything or request access.

* * *

November 12, 2026

_Cloud API_, _Webhooks_

Added the optional [`call_permission_mode`](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#call-permission-mode) calling setting to opt in to or out of [quality-based business-initiated calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#quality-based-business-initiated-calling). Read the effective mode through settings GET and receive mode changes through the [`account_settings_update` webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#settings-update-webhooks).

* * *

November 11, 2026

_Cloud API_

Removed the manual onboarding requirement for [Pix with redirect](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix#payment-experiences).

_Embedded Signup_

Added the [display name screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4-public-preview#display-name-screen) to [v4-public-preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4-public-preview) and [v5-public-preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5-public-preview) for all business customers. After business customers select or create their business assets, they enter the display name for their business phone number. The screen is rolling out to v4 and v5 later, so test your integration against the public preview versions now.

* * *

November 10, 2026

_Solution Providers_

Updated [Upgrade to a Technology Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/upgrade-to-tech-partner). Partners now get set up and enroll in Meta Performance Accelerator for Business Messaging and Meta Business Agent in Partnership Home, which replaces the Partner Portal. The eligibility requirements no longer include the average daily calls option, now include Meta Blueprint training, and use new message quality limits in place of the 90% quality rating.

Renamed Solution Partners to Technology Partners with the Reseller add-on in [Get started as a Technology Partner with the Reseller add-on](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/get-started-for-solution-partners).

* * *

November 6, 2026

_Cloud API_

Eligible business phone numbers in specific countries are automatically enrolled in [quality-based business-initiated calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#quality-based-business-initiated-calling) when Calling API is enabled. Existing eligible business phone numbers that already have Calling API enabled are automatically migrated. Quality-based business-initiated calling allows calls without prior approval unless the WhatsApp user has declined permanent call permission or revoked previously granted permission. This calling model supports permanent permissions and tier-based calling limits.

* * *

November 4, 2026

_Cloud API_, _Webhooks_

Updated the [messages webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages) to document the [business-scoped user ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) (BSUID) fields alongside phone number fields. The incoming message references and the [status](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) reference now include `user_id`, `from_user_id`, `recipient_user_id`, `parent_user_id`, and `username` in their syntax, parameters, and examples, and note that `wa_id`, `from`, and `recipient_id` are omitted when a user has adopted a username and their phone number is unavailable. A new [User identifiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages#user-identifiers) section summarizes which fields are included in each case. Use the BSUID to identify users so that your integration can process messages from users whose phone number is unavailable.

BSUID and username fields are also now documented in the following references and guides:

- [Groups](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups) webhooks and API.
- Coexistence webhooks: [smb\_message\_echoes](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/smb_message_echoes), [history](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/history), and [smb\_app\_state\_sync](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/smb_app_state_sync).
- [standby](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby) webhooks.
- Payment status webhooks for [payment gateway](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg) payments include `recipient_user_id` and `recipient_parent_user_id`.
- [Block Users API](https://developers.facebook.com/documentation/business-messaging/whatsapp/block-users), which accepts a BSUID or parent BSUID in `user_id` and returns `user_id`.
- Sending to a BSUID with the `recipient` property, across the message, template, catalog, payments, and Flows guides. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). Authentication templates and marketing messages that use a max price can’t be sent to a BSUID and fail with error code `131062`.

* * *

November 3, 2026

_Conversation Routing_

Added [Create an alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group) to explain how to apply a shared routing configuration to selected phone numbers. Updated [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started) and [Prepare before enabling Meta Business Agent](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent) with the explicit routing setup required when a phone number already has an effective configuration and multiple integrations.

_Cloud API_

Restored default numeric OTP inference and copy code buttons for [Direct Send text authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types/#text-messages), unless inference is disabled for the sending business. Explicit interactive OTP buttons are unchanged.

* * *

November 2, 2026

_Cloud API_

Documented `messaging_account_id` for the Calling API. Include it in the body of [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference) requests (`connect`, `pre_accept`, `accept`, `reject`, and `terminate`) whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number. For SIP, set the new `x-wa-meta-messaging-account-id` [custom SIP header](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#custom-sip-headers) on your INVITE requests for business-initiated calls, on the `200 OK` for user-initiated calls, and on any BYE. See [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api) for when to use it, and [Calling error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#calling-error-codes) and [SIP errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#sip-errors) for the related errors.

* * *

October 30, 2026

_Cloud API_

Added WebP (static only) to the supported image types for [Media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media) and [image messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/image-messages). Static WebP images are transcoded to JPEG when sent. Animated WebP images, files that cannot be decoded, and images over 4,096 pixels on an edge are rejected.

* * *

October 29, 2026

_Marketing campaigns_

Added support for [pausing and resuming marketing campaigns](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-campaigns-in-meta-business-suite/marketing-campaigns/manage-campaigns/#pause-and-resume-a-campaign).

* * *

October 29, 2026

_Cloud API_

Removed the outdated statement that each business phone number can initiate only 10,000 calls per 24 hours from [Business-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#initiate-call). This documentation correction does not change other calling limits.

* * *

October 28, 2026

_Cloud API_

Updated [Set Up a Sandbox Account for Calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sandbox) to state that you must claim your sandbox account with the **Cloud API and Calling** feature, and to add steps for adding your test device’s phone number to the recipient list for your sandbox test phone number before you test messaging and calling. Messages and business-initiated calls to phone numbers that aren’t on the recipient list return error `131030`.

* * *

October 27, 2026

_Cloud API_

Updated [Offsite Pix payments](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix) to describe how an order is marked as paid in each payment experience. With Pix with redirect (`flow_type` set to `APPSWITCH`), WhatsApp marks the order as paid for the buyer once the buyer’s bank completes the payment, so you don’t need to send `captured` for those payments. If the order details message includes the `order` object, WhatsApp also moves the order to `completed`, which is a final status. Payments made with the copied code are marked as paid through your `order_status` message.

_Cloud API_

Deprecated automatic OTP inference and copy code button generation for Direct Send text authentication messages by default. To include a copy code button, use [interactive authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#interactive-authentication-messages) and explicitly provide the OTP in `otp.code`.

_Business Management API_, _Pricing_

Deprecated the `conversation_analytics` field. It will no longer be available beginning November 1, 2026. See [Conversation analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#conversation-analytics).

* * *

October 23, 2026

_Business Management API_

Added the `service_pricing_policy` field to WhatsApp Business accounts. Request it with `GET /<WHATSAPP_BUSINESS_ACCOUNT_ID>?fields=service_pricing_policy`, or for the accounts your business portfolio owns or manages on behalf of your clients with `GET /<BUSINESS_PORTFOLIO_ID>/owned_whatsapp_business_accounts?fields=service_pricing_policy` and `GET /<BUSINESS_PORTFOLIO_ID>/client_whatsapp_business_accounts?fields=service_pricing_policy`, to check which accounts are covered by the [service pricing policy for eligible governments and non-profits](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#service-pricing-policy-for-eligible-governments-and-non-profits).

* * *

October 22, 2026

* * *

October 20, 2026

_Embedded Signup_

- **[v5](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5) and [v5-public-preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-5-public-preview) available.** WhatsApp Business app onboarding is on by default with an opt-out, `sessionInfoVersion` is no longer used, and the session info object adds `messaging_account_ids`, `primary_waac_ids` and `is_on_biz_app`. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions).

* * *

October 19, 2026

_Marketing Messages API for WhatsApp, Pricing_

Increased the maximum number of `bid_country_multiplier_overrides` entries from 50 to 240 per template. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) for details.

* * *

October 16, 2026

_Cloud API_

Updated [Offsite Pix payments](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix) with the Pix with redirect experience for Brazil. Set the optional `flow_type` field inside `pix_dynamic_code` to `APPSWITCH` and the buyer picks their bank inside WhatsApp and authorizes the payment in the bank app, with less manual effort than copying a code. The rest of the order details payload is unchanged, `COPYPASTE` and an absent field keep the existing copy and paste experience, and you continue to confirm the payment and send the `order_status` message yourself. The page also covers client coverage, when buyers use the code instead, and a phased rollout approach for comparing the two experiences on your own traffic. The same `flow_type` field is also documented for [Payment request CTA templates for Brazil](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta).

_Pricing_

Updated [Change billing currency via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) to state that the Currency Migration API only migrates Flows that are used by a template. Flows that are not used by any template are not migrated.

* * *

October 15, 2026

_Cloud API_

Added [Message pacing](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits#message-pacing) to Direct Send: Direct Send messages are subject to business portfolio pacing, and pacing outcomes are reported through status messages webhooks.

* * *

October 15, 2026

_Marketing Messages API for WhatsApp, Pricing_

Added [Max price billing SKU](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/max-price-billing-sku), which describes the November 1 invoice, Pricing Analytics API, Template Analytics API, and pricing webhook identifiers for max price traffic.

* * *

October 15, 2026

_Embedded Signup_

- **v2 and v3 deprecated.** Requests for v2, v3 or their public preview versions, and requests with no `version` or an invalid one, are served as [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4). Features with no v4 equivalent no longer apply. On v4, products such as Marketing Messages Lite are set in your Facebook Login for Business configuration: [create a new configuration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4#use-the-facebook-login-for-business-configuration-to-get-started-with-v4) to see every product you can use.
- **v2 WABA-only sharing** (`featureType: "only_waba_sharing"`) keeps working until November 16, 2026, then is served as v4.

_Pricing_

Updated [Pricing for AI Providers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) to add Türkiye (+90) as an in-scope market effective October 15, 2026. Meta will not charge AI Providers for service messages delivered to users in Türkiye through at least April 11, 2027. The page now clarifies that this pricing policy applies only to service messages, and links to updated AI Provider rate cards.

_Cloud API_, _Groups API_

Added support for [marking group messages as read](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/mark-message-as-read#mark-a-group-message-as-read). Use the same request as for individual messages, with the `message.id` from the messages webhook. Unlike individual messages, marking a group message as read doesn’t mark earlier messages in the group as read, so mark each group message individually.

* * *

October 14, 2026

_Cloud API_

Added interactive one-time password (OTP) support to [Direct Send authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#interactive-authentication-messages). You can now send copy code OTP experiences without pre-creating an authentication template.

Added one-tap autofill and zero-tap OTP experiences to [Direct Send authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#interactive-authentication-messages), with copy code fallback on ineligible devices. Zero-tap requests include a [business affirmation of the applicable terms and user-expectation responsibility](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#zero-tap-terms-acceptance) through `zero_tap_terms_accepted`.

* * *

October 12, 2026

_Cloud API_, _Pricing_, _Webhooks_

Added a `subtype` field to the pricing object of status [messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhooks. Service messages that are free under the [pricing policy for eligible governments and non-profits](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#service-pricing-policy-for-eligible-governments-and-non-profits) have `subtype` set to `paid_exempt`.

## Conversation Routing

_Cloud API_

Added [Routing roles](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/routing-roles/), which documents the Routing Roles API. Send `GET /<PHONE_NUMBER_ID>/routing_roles` to read the Conversation Routing roles your business holds on a phone number, including `calls` when you are the Call primary, and whether the business has granted you standby visibility. Added `calls` to the [role identifiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/#role-identifiers) in the overview.

* * *

October 9, 2026

_Calling API_

Updated [SIP IP addresses](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#ip-addresses) to clarify that an IP allowlist is required for SIP signaling and media. The mutual TLS (mTLS) alternative described for webhooks does not apply to SIP. Firewall rules should match the source IP address of each packet, not addresses in SIP headers such as `Via`. The [Calling FAQ](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq) now links to the SIP IP addresses section for SIP servers and media endpoints.

* * *

October 8, 2026

_Cloud API_

Updated [Direct Send eligibility](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send#eligibility): business portfolios with a messaging limit of 100,000 or unlimited are now generally eligible for Direct Send utility messaging.

* * *

October 8, 2026

# October 8, 2026

Updated: Oct 8, 2026

## Conversation Routing

_Cloud API_

Added error 131070 to [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#errors). This error is returned when an app that is neither the thread owner nor the designated escalation partner attempts to send a Service message, including while the thread is idle.

Clarified that standby visibility, the escalation partner, and thread control require the business to have accepted the Meta Business Agents and Platform Terms of Service. The prerequisite now appears beside the actionable guidance on the [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/), [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/), [Prepare for Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing/), [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/), [Troubleshooting](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting/), and [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) pages, each linking to the canonical [Terms of Service requirement](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#terms-of-service-requirement) section.

* * *

October 7, 2026

_Marketing Messages API for WhatsApp, Pricing_

Updated [WhatsApp Manager experience](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-experience) with open beta availability and the benefits of setting a max price for marketing message templates.

* * *

October 5, 2026

_Marketing Messages API for WhatsApp, Pricing_

Added error code 131065 for max price messages sent to WhatsApp users in countries where max price delivery is unavailable. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing#error-codes).

* * *

October 5, 2026

_Cloud API_

Updated [Payment request CTA templates for Brazil](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/payment-request-cta) to add one-click payment (`offsite_card_pay`) and document the new `currency` and `total_amount` fields. Both fields are required for one-click payment messages, optional for Pix messages (where the amount is shown to the user), and not used for Boleto or Payment Link messages.

## Conversation Routing

_Cloud API_, _Webhooks_

Renamed the Incoming Call entry point to Call across the [Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) documentation, because the Call primary handles both user-initiated and business-initiated calls. On a phone number that has Conversation Routing enabled, only the Call primary can initiate, pre-accept, accept, reject, or terminate calls; other responders receive error code `138038`. See [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/).

* * *

October 2, 2026

_Webhooks_

Added the `phone_number` field to the [account\_update webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update). It identifies the business phone number for events about a single business phone number, such as `ACCOUNT_VIOLATION` and `ACCOUNT_RESTRICTION` events for calling.

* * *

October 1, 2026

_Marketing Messages API for WhatsApp, Pricing_

Updated max price enrollment for Solution Partners for the open beta. You no longer need to explicitly allowlist clients. After your beta agreement is accepted, max price applies only to eligible client-owned accounts that are shared with or managed by your business; unshared and unmanaged client accounts do not have access. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

* * *

September 30, 2026

_Pricing_

Restructured [Pricing on the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) around the rates and policies effective October 1, 2026. The page now opens with a summary table covering every message category, then walks through what Meta charges for, when Meta does not charge, and the ways Meta provides value through the [free entry point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-window-fep), the [free tier of monthly service messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-tier-of-monthly-service-messages), and [volume tiers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#volume-tiers-for-utility-and-authentication-messages). Prior rate and policy updates are now grouped under [Prior updates to pricing and rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#prior-updates-to-pricing-and-rates).

Updated the [rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) with the rates effective October 1, 2026. The rate card table now has a **Launched in 2026?** column showing when each currency became available, and provides list rates (CSV), volume tiers for utility and authentication messages (CSV), and a combined rates and volume tiers (PDF) download for all 16 supported currencies.

Archived the previous version of the page as [Pricing (deprecated)](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/deprecated) for reference. Existing deep links into the pricing page continue to resolve to the corresponding section in the restructured page.

* * *

September 30, 2026

## Conversation Routing

_Cloud API_, _Webhooks_

Added guidance for preparing existing integrations before [enabling Meta Business Agent](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/).

* * *

September 29, 2026

_Pricing_

Updated [Pricing on the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#other-pricing-topics) with the service message pricing policy for eligible governments and non-profits. Starting October 1, 2026 and through December 31, 2027, service messages remain free beyond the monthly free tier only for eligible government and non-profit organizations. Eligible cohorts include government departments and agencies, inter-governmental organizations, and community non-profit organizations. For organizations Meta has already identified as eligible, the policy applies as of 12am by WhatsApp Business account timezone on October 1, 2026.

Also clarified that a [reaction message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types) is the only service message type that continues to not be charged for all businesses as of October 1, 2026, and that reactions do not count toward the 1,000 free monthly service messages per business phone number.

## Conversation Routing

_Cloud API_, _Webhooks_

Added [Prepare before assigning another partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-assigning-a-partner/) to help businesses understand how partner assignment can affect existing integrations and give partners a concise Conversation Routing readiness checklist.

* * *

September 28, 2026

_Pricing_

Updated [Pricing on the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-windows-fep) and [Upcoming pricing updates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages): a free entry point (FEP) window may now remain open for up to 7 days, rather than 72 hours, for conversations started from an ad that clicks to WhatsApp. While the window is open, you can send any type of message to the WhatsApp user at no charge. The [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) that opens when a WhatsApp user messages you is unchanged.

Updated [Pricing for non-template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages#technical-implementation) with Meta Business Agent analytics details. Use the [Business Agent Usage Insights API](https://developers.facebook.com/documentation/meta-business-agent/reference/insights/business-agent-usage-insights) to see billable messages, billed tokens, and charges for your Meta Business Agent account.

* * *

September 25, 2026

# September 25, 2026

Updated: Sep 25, 2026

## Conversation Routing

_Cloud API_

Updated [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control#response): a successful `pass`, `release`, or `take` now returns a `request_id` next to `messaging_product`. Include it when you contact support about a specific call.

* * *

September 24, 2026

_Cloud API_, _Marketing Messages API for WhatsApp_

Added [template message routing guidance](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/route-template-messages) for maintaining an up-to-date template-category mapping, selecting the correct send endpoint, and recovering from category changes.

* * *

September 23, 2026

# September 23, 2026

Updated: Sep 23, 2026

## Conversation Routing

_Cloud API_

Added documentation for Conversation Routing, which controls how inbound messages are routed to partners when more than one partner shares a WhatsApp account.

New pages:

- [Conversation Routing overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview) — key concepts and how routing works.
- [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing) — how the platform determines which partner receives each inbound message.
- [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle) — thread ownership states and transitions.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners) — observe conversations without owning the thread.
- [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started) — configuration paths and setup.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control) — transfer, release, and take thread ownership.
- [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context) — the AI-generated conversation summary delivered on handover and incoming message webhooks.
- [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks) — inbound call webhook routing.
- [Prepare for Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing) — what changes when a second partner is assigned.
- [Troubleshooting](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting) — common issues and FAQ.

* * *

September 23, 2026

_Marketing Messages API for WhatsApp_, _Webhooks_

Added [Tracking landing page view events](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/track-landing-page-views), a webhook reference for the `landing_page_view` action type delivered when a link in a marketing message opens a landing page in the WhatsApp In-App Browser.

* * *

September 22, 2026

_Embedded Signup_, _Webhooks_

Updated [WhatsApp Business app coexistence onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) for the new WhatsApp account model. During onboarding, Meta converts your client’s existing WhatsApp Business account into a backward-compatible Messaging account and shares both your client’s WhatsApp account and converted Messaging account with you. The Messaging account keeps its existing ID, returned in `waba_id`; no partner-specific Messaging account is created.

The Coexistence setup guide now requires you to subscribe to `account_update` so that you receive lifecycle events for both shared accounts. The [`account_update` webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) describes the corresponding payloads.

_Calling API_

Updated [SIP security guidance](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#security) to clarify mutual TLS (mTLS) support. Meta supports mTLS and can present a client certificate when it acts as the TLS client, but does not support mTLS when it acts as the TLS server. Meta’s client certificate has the subject `client.sip.fbclientcerts.com` and is issued by the Meta outbound API certificate authority.

_Cloud API_

Added general availability dates to [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/). Phase 1 rolls out from September 23, 2026 and reaches all businesses by mid-October 2026. Because businesses are migrated in stages, WhatsApp Manager and Meta Business Suite continue to show the previous WhatsApp Business account (WABA) experience for a business until it is migrated, while this documentation describes the new account model for all readers from September 23. Your existing IDs, endpoints, and access tokens keep working throughout the rollout.

* * *

September 17, 2026

_Marketing Messages API for WhatsApp_

Updated [geographic availability of features](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/get-started#geographic-availability-of-features) to add Thailand to the list of countries where delivery optimizations are unavailable.

* * *

September 16, 2026

_Cloud API_

Updated [Calling integration patterns](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/integration-patterns) and the [Calling FAQ](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq) to recommend the new WhatsApp account model for messaging and calling on one phone number, replacing legacy multi-partner approaches.

* * *

September 15, 2026

_Marketing Messages API for WhatsApp, Pricing_

Announced that the max price feature enters Open Beta on October 1, 2026. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) and the linked Highspot explainer for go-to-market details.

* * *

September 15, 2026

_Templates_

Clarified [automatic category updates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#automatic-category-updates). A template whose category was confirmed by a review remains subject to automatic category updates: if the messages the template sends do not meet the template category guidelines, action can still be taken on the template.

_Webhooks_

Added a `context` parameter to the [business\_username\_updates webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business_username_updates-webhook) payload. When Meta revokes a username, `context` is set to `revoked`, which distinguishes a revocation from a username the business changed itself — previously the two payloads were identical. `context` is present only when there is additional context to report, so existing payloads are unaffected. Also corrected the `deleted` and `approved` status descriptions, both of which can now follow a Meta revocation as well as a business-initiated change.

* * *

September 11, 2026

_Pricing_

Published [Calling API rate cards effective October 1, 2026](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing#updates-to-rate-cards) across 16 currencies. On that date, Bangladesh, Iraq, Kazakhstan, Kuwait, Morocco, Nepal, Oman, Sri Lanka and Ukraine move out of their respective “Rest of” pricing region and become standalone on calling rate cards. Calling rates themselves do not change: each of the 9 markets keeps the rate of the region it is leaving.

* * *

September 11, 2026

_Marketing Messages API for WhatsApp, Pricing_

Updated the max price recommendations. Set a template’s `bid_amount` to the highest amount you are willing to pay per 1,000 deliveries, then apply a `per_message_bid_multiplier` of less than 1 to lower the effective max price for individual messages. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing#recommendations).

* * *

September 10, 2026

_Pricing_, _Webhooks_, _Groups API_

Updated [WhatsApp Business Platform pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing), [pricing analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#pricing-analytics), [Groups API pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/pricing), the [status messages webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status), and the [pricing webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/pricing) for the October 1, 2026 service and utility pricing changes, including webhook and analytics values for free-tier and paid messages.

_Cloud API_

Updated the [Orders API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/orders): the `payment_settings``type` field now lists `offsite_card_pay` alongside `pix_dynamic_code`, `payment_link`, and `boleto`. The type was already supported for Brazil order details messages and documented in [One-click payments](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/one-click-payments), but was missing from the reference table.

* * *

September 9, 2026

_Marketing Messages API for WhatsApp, Pricing_

Added [WhatsApp Manager experience](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-experience), a guide to setting and reviewing max price for marketing message templates in WhatsApp Manager.

* * *

September 8, 2026

_Pricing_

Added [Prepaid billing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/prepaid-billing), a new guide for accounts in India that fund messaging with UPI top-ups instead of invoiced billing. It covers how the funds check works, why a send can return `accepted` and still be rejected for insufficient funds on the status webhook, and how to handle error `131042`.

* * *

September 7, 2026

_Marketing Messages API for WhatsApp_

Solution Partners can now allowlist up to 500 end-businesses for the max price feature during the Limited Beta period, increased from 100. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

* * *

September 3, 2026

_Embedded Signup_

Updated [v4 - Cloud API flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow) for the Phone Number First flow. Business customers enter and verify their business phone number at the start of the flow, before they create or select business assets. The rollout is in progress, so some business customers still see the previous screen order. Because the phone number is collected first, Embedded Signup now enters the Coexistence flow automatically when Coexistence is enabled and the number is already in use with the WhatsApp Business app, instead of the business customer selecting the WhatsApp Business app option. The document walks through the Coexistence screens as they appear in this flow.

* * *

August 31, 2026

_Cloud API_

Added a known issue note to [Call recording](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-recording/) and [Call transcription](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-transcription/). When a WhatsApp user changes networks during a call, the recording and the transcript can be cut short. A fix is rolling out, and both pages will be updated when there is more to share.

* * *

August 31, 2026

Marketing Messages

_Marketing Messages API for WhatsApp, Pricing_

You can now switch eligible marketing message templates between rate card pricing and max price without creating a new template. Send `optimization_spec` with `bid_amount` and `bid_strategy` to enable or update max price, or set both fields to `null` to return to rate card pricing. See [Update max price for templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing#update-max-price-for-templates).

* * *

August 29, 2026

_Cloud API_

Clarified when to include `messaging_account_id` in [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/). The guidance is now stated as a single rule — send the parameter whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number in your request — with the previously listed scenarios presented as examples of that rule rather than as the complete set. Added the case of a direct developer that holds several Messaging accounts on its own phone number, and noted that a WhatsApp account is linked to exactly one business phone number, so the phone-number and WhatsApp-account phrasings describe the same condition.

_Cloud API, Solution Partners_

Documented `messaging_account_id` on the pages where you send from a phone number that can carry more than one Messaging account: [Send messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages) and [Multi-Partner Solutions](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions). Each page now states when the parameter is needed and links to the full rule.

_Cloud API, Pricing_

Explained how `messaging_account_id` affects attribution in [Analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics), [WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts), and [Change billing currency or payment method](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency). A message counts toward the analytics and charges of the Messaging account it was sent from, and the parameter is what selects that Messaging account when more than one is reachable.

* * *

August 25, 2026

_Cloud API_

Updated [delete a contact book entry](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#delete-a-contact-book-entry). The endpoint now returns a `200` response with `deleted` set to `false` for any BSUID that has no entry in your contact book, including a BSUID that is unknown, no longer valid, or not associated with your business portfolio. These cases previously returned an error and are no longer distinguishable from one another.

* * *

August 24, 2026

_Cloud API_

Added [check a contact book entry](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) to the contact book. Send a `GET` request to the `/<PHONE_NUMBER_ID>/contact_book` endpoint with a business-scoped user ID (BSUID) to learn whether a phone number is currently stored for that BSUID in your contact book. The response returns a `contacts` array in which each entry carries the `bsuid` you asked about and a boolean `present` flag. The phone number itself is never returned.

* * *

August 18, 2026

_Business Management API_, _Embedded Signup_

Documented that phone number migration isn’t supported for accounts on the new WhatsApp account model. If the destination WhatsApp account doesn’t already own the phone number, the request is rejected, and disconnecting the number from its current account doesn’t make it available. Sharing is unaffected — your client can share the WhatsApp account that owns the number to give you access to it. See [Migrating a business phone number from one Solution Partner to another via Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-phone-numbers-among-solution-partners-via-embedded-signup) and [Migrating a business phone number from one Solution Partner to another programmatically](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-phone-numbers-among-solution-partners-programmatically).

* * *

August 17, 2026

_Webhooks_

Documented `user_id` and `parent_user_id` on the [user\_preferences webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences). Both the `contacts` and `user_preferences` objects now list the user’s business-scoped user ID (BSUID) and, when you have enabled parent BSUIDs, the parent BSUID. `user_id` is omitted when business-scoped user IDs are not enabled for your business, and `parent_user_id` is omitted unless you have enabled parent BSUIDs. `parent_user_id` is included for identification only and is not used to apply preferences.

* * *

August 11, 2026

_Webhooks_

Added a `user_changed_user_id` [system messages webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/system). When a WhatsApp user’s business-scoped user ID (BSUID) changes and no phone number can be shared with you, only the BSUID change is reported: the event is now delivered on the `messages` field as a system message with `system.type` set to `user_changed_user_id`, carrying `system.previous_user_id` and `system.previous_parent_user_id` alongside the new values.

Added `system.previous_user_id` and `system.previous_parent_user_id` to `user_changed_number` [system messages webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/system). A phone number change also regenerates the user’s business-scoped user ID (BSUID), so the previous values are now reported alongside the new ones on both system message types.

Corrected [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids): `user_id_update` is not a subscribable webhook field and does not appear in the App Dashboard. BSUID changes are delivered on the `messages` field as a system message, with `system.type` set to `user_changed_number` when the user changed their phone number.

* * *

August 5, 2026

Marketing Messages

_Marketing Messages API for WhatsApp, Pricing_

You can now control whether the max price template experience appears in WhatsApp Manager for a WhatsApp Business Account. Set `whatsapp_manager_marketing_messages_max_price_enroll_status` to `OPT_IN` to show the experience or `OPT_OUT` to hide it. Non-shared WABAs default to `OPT_IN` and shared WABAs default to `OPT_OUT`. See [Control max price visibility in WhatsApp Manager](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-visibility).

* * *

August 4, 2026

_Cloud API_, _Webhooks_

Added the [Standby Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/standby) page. Learn how your app can passively observe conversation activity — standby inbound messages, message echoes, and status receipts — when Meta Business Agent is the active handler on a WhatsApp Business phone number.

_Business Management API_

Updated [About the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform) for the new account model. The WhatsApp Business account is now two accounts — a WhatsApp account (WAAC) for your business presence and phone numbers, and a Messaging account for templates and billing.

* * *

August 3, 2026

Messages

Webhook Subscriptions

_Cloud API_

Documented incoming [product messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/interactive/) on the interactive messages webhook reference.

* * *

July 31, 2026

_Cloud API_

WhatsApp [Direct Send](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send) utility messaging is now generally available. Authentication messaging with Direct Send remains in beta.

* * *

July 31, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Solution Partners can now allowlist up to 100 end-businesses for the max price feature during the Limited Beta period, increased from 15. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

_Marketing Messages API for WhatsApp, Pricing_

You can now set a per-country max price multiplier on a marketing template. Add the `bid_country_multiplier_overrides` map inside `optimization_spec` to scale a template’s `bid_amount` up or down for specific destination countries — up to 50 countries per template — without creating a separate template for each. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) for details.

* * *

July 30, 2026

_Cloud API_

Added documentation for the [Call on WhatsApp (voice call) button](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types#call-on-whatsapp-voice-call-button) in Direct Send. You can send a utility message with a single voice call button so a WhatsApp user can tap to start a WhatsApp voice call to your business. See [Supported features and limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits) for the updated formats and limits.

* * *

July 20, 2026

_Cloud API_

Added [Request a review of a flagged template](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/integrity-and-content-guidelines#request-a-review-of-a-flagged-template) to the Direct Send integrity and content guidelines. If a Direct Send template is flagged as marketing content in error, you can now request a review directly from WhatsApp Manager or Business Support Home and track it through the review lifecycle.

* * *

July 17, 2026

Marketing Messages

_Marketing Messages API for WhatsApp, Pricing_

You can now duplicate an approved marketing template to run identical content at a different max price. Pass `source_template_id` to the Message Templates API to clone an approved template and override only its name and `optimization_spec`. The duplicate is created in `APPROVED` status without re-review. See [Duplicate a template with a new max price](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/duplicate-templates).

* * *

July 15, 2026

_Embedded Signup_

Added the [Phone Number First flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4-public-preview) to a subset of business customers in the default Embedded Signup flow. This flow has been available in the v2, v3, and v4 public preview versions for the past month; it is now beginning to roll out in the default flow. In this variant, business customers enter and verify their phone number near the start of signup, before they create or select business assets, surfacing phone number eligibility and verification issues earlier.

* * *

July 3, 2026

_In-App Signup_

Updated the [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup) guide with geographic availability. The In-App Signup API is available in all markets except the European Economic Area, United Kingdom, Brazil, Japan, South Korea, Nigeria, South Africa, and Turkey, due to Meta policy and/or local regulation.

* * *

June 30, 2026

_Cloud API_

Added [Call recording](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-recording/) and [Call transcription](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-transcription/), guides for recording your WhatsApp Business Calling API calls and converting them to text. Both work on business-initiated and user-initiated calls and include the required customer announcement.

* * *

June 29, 2026

_Cloud API_

Updated the [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) page:

- Businesses can reserve and adopt a [business username](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#adopt-or-change-a-business-username) starting June 29, 2026 (previously “later in 2026”).
- Sending messages to a BSUID is supported starting July 2026 (previously listed as May 2026).
- The [`REQUEST_CONTACT_INFO` button](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#requesting-phone-numbers-from-users) is available starting early July 2026 (previously listed as early May 2026).
- Clarified that the text field on a `REQUEST_CONTACT_INFO` button is optional and the button label cannot be customized, and removed the hardcoded text field from the template creation example.

* * *

June 28, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

The GET response for listing allowlisted end-businesses now includes `end_business_name`, the display name of each enrolled end-business, so Solution Partners no longer need a separate lookup per ID. The field is `null` when the business can’t be resolved. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

* * *

June 26, 2026

_Cloud API_, _Calling Webhooks_

Added [SIP call webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#sip-call-webhooks) support for SIP-enabled business phone numbers. When SIP is enabled, you can now optionally enable webhook delivery to receive call lifecycle events (`call_created` and `terminate`) for SIP calls. This includes a new `webhook_delivery` field in the SIP settings configuration. The call\_created webhook includes WhatsApp Call ID (WACID) which can be correlated with SIP Call-ID headers.

* * *

June 25, 2026

Calls

_Cloud API_, _Webhooks_

[Voicemail](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#voicemail) for WhatsApp Cloud API Calling is now generally available. You can configure announcement media, `REJECT` and `TIMEOUT` triggers, and receive recorded voicemails through the existing `messages` webhook field as inbound audio messages.

* * *

June 18, 2026

Marketing Messages

_Marketing Messages API for WhatsApp, Pricing_

The `optimization_spec` object replaces `bid_spec` for setting a max price on marketing templates. The `bid_amount` and `bid_strategy` fields are unchanged — only the enclosing object name changes. Update your create, retrieve, and update calls to use `optimization_spec`. Both objects are accepted during the grace period; `bid_spec` is no longer supported after July 31, 2026. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) for details.

* * *

June 17, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Solution Partners can now allowlist up to 15 end-businesses for the max price feature during the Limited Beta period, increased from 5. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

* * *

June 16, 2026

_Cloud API_

Added `messaging_account_id` as the preferred request parameter for specifying the Messaging Account on WhatsApp Business Cloud API messaging and calling endpoints. The previous `paid_messaging_account_id` parameter is now a deprecated, backward-compatible alias; migrate to `messaging_account_id` by December 31, 2026, after which `paid_messaging_account_id` is planned for removal in a future Graph API version. If you supply both parameters, `messaging_account_id` takes precedence and `paid_messaging_account_id` is ignored. See [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) for details.

* * *

June 15, 2026

_Cloud API_

Added [Direct Send](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send) documentation for the open beta. Direct Send lets you send business-initiated utility and authentication messages without pre-creating templates — Meta auto-generates and matches templates behind the scenes. New pages cover getting started, [sending utility and authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/send-utility-and-authentication-messages), [supported message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types), [supported features and limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-features-and-limits), [business-named templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/business-named-templates), [message time-to-live (TTL)](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/configure-message-ttl), [media message headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers), [integrity and content guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/integrity-and-content-guidelines), and the [API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/api-reference).

* * *

June 12, 2026

_Cloud API_, _Webhooks_

Updated the [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#coexistence) page. Added `from_user_id` and `from_parent_user_id` to the coexistence edit and revoke messages webhooks payloads, and added `smb_message_echoes` examples showing messages edited or revoked by the business customer using the WhatsApp Business app.

* * *

June 11, 2026

_Business Management API_

- Corrected the Terms of Service URL required in the `policy.tos` field when you create your first signup with the [In-App Signup API](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup). The approved URL is `https://www.facebook.com/legal/ads-manager-marketing-messages-terms`. Create requests that send a different URL fail with error code `2494177` (`SIGNUP_TOS_URL_NOT_ALLOWED`).
- Updated the [template analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics) and [template group analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-group-analytics) limitations to remove the United Kingdom from the unsupported regions.

* * *

June 10, 2026

_Cloud API_

Updated the [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#adopt-or-change-a-business-username) doc to document the optional `transfer_action` request parameter (`none`, `force_transfer`) on the set-username endpoint, used to transfer a username from another business phone number within the same business portfolio to this phone number, along with the new `147005` “Username transfer required” error code returned when a transfer is required but `transfer_action` was not set to `force_transfer`.

* * *

June 4, 2026

_Business Management API_

- Clarified the [Business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) documentation: deleting a business phone number isn’t supported via the API. Use [WhatsApp Manager⁠](https://business.facebook.com/wa/manage/home/) to delete a business phone number.

* * *

June 3, 2026

_In-App Signup_

Added [In-App Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/in-app-signup), a new guide for creating opt-in deep links that WhatsApp users click to subscribe to your messages. The guide covers creating, retrieving, listing, updating, and disabling signups, error codes, and messaging customer base management.

* * *

June 2, 2026

_Cloud API_

Added [Meta Business Agent](https://developers.facebook.com/documentation/meta-business-agent/get-started) section to the [About the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform) page. Meta Business Agent lets you configure and operate AI-powered agents on WhatsApp, including agent configuration, knowledge management, custom connectors, thread control, and evaluation tools.

_Cloud API_

Published [Updates to WhatsApp Business accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/), [Onboarding changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/), and [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) — three new guides describing the evolving WhatsApp Business account model, including the new WhatsApp Business Account (WAAC) and Messaging Account structure, phased rollout timeline, and the `paid_messaging_account_id` parameter for multi-Messaging Account scenarios.

_Cloud API_

Updated [About the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform/) to reflect new account model terminology, including updated WhatsApp Business Account description and API heading changes.

_Cloud API_, _Message Templates_

Updated the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-archival) to return detailed response objects when archiving or unarchiving templates, instead of `{"success": true}`. Archiving now returns `archived_templates` (successfully archived IDs) and `failed_templates` (per-template error messages). Unarchiving returns `unarchived_templates` and `failed_templates` in the same format. This enables callers to handle partial failures when archiving or unarchiving templates in bulk.

* * *

May 29, 2026

_Cloud API_, _Webhooks_

Added [voicemail configuration and webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#voicemail) to the [Configure Call Settings](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings) page. Voicemail is in alpha — early integration partners can configure announcement media, `REJECT` and `TIMEOUT` triggers, and receive recorded voicemails through the existing `messages` webhook field as inbound audio messages.

* * *

May 28, 2026

_Cloud API_

Updated the [Business Scoped User IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) page. Renamed the contact request interactive message type from `contact_request` to `request_contact_info`. Fixed the parent BSUID endpoint URL to use `api.facebook.com` instead of `graph.facebook.com`.

_Cloud API_, _Webhooks_

Updated the [Calling API reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference#calling-api-webhooks) page. Added BSUID and username fields to calling webhooks: `to_user_id`, `to_parent_user_id`, and `contacts` with `username`, `user_id`, `parent_user_id` for Call Connect and Call Terminate webhooks, and `recipient_user_id` for Call Status webhooks.

* * *

May 27, 2026

_Cloud API_, _Pricing_

Added an ISO Country Code column to the [country calling codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#country-calling-codes) table on the pricing page. The new column displays ISO 3166 Alpha-2 country codes (for example, US, GB, IN) alongside the existing country calling codes, supporting the migration to Business Scoped User ID (BSUID).

* * *

May 26, 2026

_Cloud API_, _Pricing_

Updated the [Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#updates-to-rate-cards) page with upcoming rate card changes effective July 1, 2026 and October 1, 2026, including new markets moving to standalone pricing and rate card updates across 16 currencies. Updated billing localization sections for Brazil and India with migration deadlines and links to the new Currency Migration API.

Added a new [Change billing currency via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/change-billing-currency) page documenting the WABA Currency Migration API, which allows cloning an existing WABA into a new WABA with a different currency or payment method.

Updated the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) page with upcoming rates effective July 1, 2026.

Updated the [Calling API Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) page with upcoming rate cards effective July 1, 2026 across 16 currencies.

* * *

May 18, 2026

_Embedded Signup_

Added [Reconnect offboarded coexistence clients](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/reconnect-offboarded-coexistence-clients), a new guide for coexistence partners. When a coexistence client re-registers their WhatsApp Business app (device switch, reinstall, or re-registration), they see a pre-checked opt-in to reconnect all previously connected Cloud API products. Reonboarding completes automatically in the background within a few minutes.

* * *

May 15, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

The max price feature is now available in Limited Beta. Set a maximum price per marketing message delivery to control costs and optimize delivery — when a max price is set, Meta charges that amount or lower. See [Set a max price for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) for details, including how to create templates with a max price, adjust the price at send time using `per_message_bid_multiplier`, and estimate reach and costs using the Reach Estimation API.

To enroll during the Limited Beta period, sign the beta agreement and (for BSPs) allowlist your end-businesses. See [Enroll in the max price feature](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

Updated [geographic availability of features](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/get-started#geographic-availability-of-features): added Nigeria and South Africa to the EEA restricted-features group, added Venezuela to the sanctioned-regions list, and expanded the Russia section to include Belarus.

* * *

May 14, 2026

_Cloud API_, _Groups API_

Updated [mark messages as read](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/mark-message-as-read) documentation. Businesses can now mark group messages as read using the same [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) endpoint. Unlike individual messages, each group message must be marked as read individually — marking one message does not mark earlier messages in the group as read.

* * *

May 13, 2026

_Cloud API_

Effective June 15, 2026, [Keyboard suggestions](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/keyboard-suggestions) will be enabled by default for all authentication templates. On iOS 26 and later, WhatsApp users will see a native one-tap autofill prompt in the keyboard when they receive an authentication code. No integration changes are required. To opt out before this date, use the **Allow autofill on iOS** toggle in WhatsApp Manager.

* * *

May 12, 2026

_Cloud API_, _Pricing_

Updated the [AI Providers pricing policy](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers) page. Effective May 13, 2026, Meta will no longer charge “AI Providers” for non-template messages delivered to users in EU/EEA markets. Charges for non-template messages delivered to users in Brazil remain in effect. Updated rate card CSV and PDF.

_Cloud API_

Added [WhatsApp Payments Mexico](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-mx/overview) developer documentation for the Global Payments API. The new pages cover sending `order_details` and `order_status` messages and the supported Mexico payment settings: [payment links](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-mx/payment-links), [payment accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-mx/payment-account), and [cash vouchers (OXXO)](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-mx/cash-voucher), as well as [order details templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-mx/orderdetailstemplate).

* * *

May 5, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

The `/marketing_messages` endpoint now supports sending messages using a [Business-Scoped User ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids). Use the new optional `recipient` field to specify a BSUID instead of the `to` field. Responses include a new `contacts.user_id` field when sent by BSUID. See [Sending to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#sending-to-a-bsuid-business-scoped-user-id) for details.

Added [Profile end card](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#profile-end-card) to the list of upcoming [automatic creative optimizations](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#automatic-creative-optimizations).

* * *

April 30, 2026

_Cloud API_

Updated [per-user marketing template message limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits) documentation. Added new retry limits section describing WABA-level enforcement for excessive retry attempts.

Added new [timezone IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/timezone-ids) reference documentation listing all supported timezone identifiers for the WhatsApp Business Platform.

* * *

April 21, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Additional offsite conversion metrics are now available in WhatsApp Manager and in the [Template Analytics API](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics). New metrics include: registrations completed, adds to wishlist, adds of payment info, levels achieved, ratings submitted, tutorials completed, searches, leads, content views, other, and custom events. See [Viewing metrics](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/view-metrics) and [Setting up conversion measurement](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/measure-conversion) for details.

_Marketing Messages API for WhatsApp_

[Automatic creative optimizations](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#automatic-creative-optimizations) are now disabled by default at the Messaging account level. You can opt in via the API or directly in WhatsApp Manager. Updated ACO documentation with refreshed content: added Dynamic CTA and Hyperlink formatting to Coming soon, and updated text formatting description.

* * *

April 20, 2026

_Cloud API_, _Webhooks_

The [account\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook’s `PARTNER_REMOVED` event `disconnection_info` object now supports three additional `reason` values when your client was using both the [WhatsApp Business app and Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users): `ACCOUNT_DISCONNECTED` ( [enforcement](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement) or your client explicitly deleted their WhatsApp account), `CHANGE_NUMBER` (your client changed their phone number), and `USER_RE_REGISTERED` (your client re-registered on a new device). These values are part of a gradual rollout and may not be available to you immediately.

* * *

April 17, 2026

_Cloud API_

Added new error code [`131064`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes#131064). The API returns this error when a WhatsApp Business account has exceeded its messaging limit due to template classification violations. This applies to both template messages and direct send messages. The restriction is automatically lifted after the enforcement period.

* * *

April 15, 2026

_Cloud API_, _Embedded Signup_

WhatsApp Business app phone numbers from Nigeria and South Africa are now supported when [onboarding WhatsApp Business app users](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) via Embedded Signup.

* * *

April 6, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Businesses onboarded to Marketing Messages API for WhatsApp can now [disable marketing messages on Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#disable-marketing-messages-on-cloud-api). When this option is activated, the Cloud API `/messages` endpoint rejects Marketing category templates with error code `131063`. The `/marketing_messages` fallback to Cloud API is also blocked when this setting is enabled.

* * *

April 3, 2026

_Cloud API_, _Webhooks_

The [account\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook’s `PARTNER_REMOVED` event now includes a `disconnection_info` object when your client was using both the [WhatsApp Business app and Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) and the disconnection was due to a business downgrade or device inactivity. The object contains a `reason` field (`BUSINESS_DOWNGRADE`, `PRIMARY_INACTIVITY`, or `COMPANION_INACTIVITY`) and an `initiated_by` field (`USER` or `SYSTEM`). This feature is part of a gradual rollout and may not be available to you immediately.

* * *

April 1, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Added [URL requirements](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/measure-conversion#url-requirements-for-conversion-measurement) and [Android deep link guidance](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/measure-conversion#android-deep-links-for-conversion-measurement) for conversion measurement, including best practices for preserving click IDs through short links, redirects, and deep link intent handling.

* * *

April 1, 2026

_Cloud API_, _Pricing_

Updated [per-message rate cards](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) with rate changes for Saudi Arabia, India, Pakistan, and Turkey. Introduced 8 new billing currencies for both [messaging](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rate-cards-and-volume-tiers) and [calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing#rate-cards-and-volume-tiers): AED, ARS, CLP, COP, MYR, PEN, SAR, and SGD.

* * *

March 27, 2026

_Cloud API_, _Conversational Components_

Removed the `request_welcome` webhook and welcome message feature from [conversational components](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/conversational-components). This feature is no longer supported. The `enable_welcome_message` parameter has been removed from the Conversational Automation API.

* * *

March 2, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Added [upcoming rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#updates-to-rate-cards) for 2026 for the following countries: Argentina (ARS), Australia (AUD), Chile (CLP), Colombia (COP), Euro (EUR), India (INR), Indonesia (IDR), Malaysia (MYR), Mexico (MXN), Peru (PEN), Saudi Arabia (SAR), Singapore (SGD), United Arab Emirates (AED), United Kingdom (GBP), United States (USD).

* * *

March 2, 2026

_Cloud API_, _Marketing Messages API for WhatsApp_, _Pricing_

Added [upcoming rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#upcoming-updates-to-rate-cards) for 2026 for the following countries:

Argentina (ARS), Australia (AUD), Chile (CLP), Colombia (COP), Euro (EUR), India (INR), Indonesia (IDR), Malaysia (MYR), Mexico (MXN), Peru (PEN), Saudi Arabia (SAR), Singapore (SGD), United Arab Emirates (AED), United Kingdom (GBP), United States (USD).

* * *

February 19, 2026

Marketing Messages

_Marketing Messages API for WhatsApp_

Added a new [Automatic Creative Optimization](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#send-marketing-template-messages) type: Auto promotion tag.

* * *

February 19, 2026

Messages

Webhook Subscriptions

_Cloud API_

Added new [unsupported message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported) in the unsupported messages webhook.

* * *

February 4, 2026

Webhook Subscriptions

_Embedded Signup_

Added `account_offboarded` and `account_reconnected` webhooks for [Coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

* * *

February 3, 2026

Official Business Account

_Cloud API_

[Cloud API Groups](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups) are now available to all businesses with an [Official Business Account](https://developers.facebook.com/documentation/business-messaging/whatsapp/official-business-accounts).

* * *

January 29, 2026

Multi-Partner Solutions

Marketing Messages

_Marketing Messages API for WhatsApp_

[Multi-solution conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations) are now available for Marketing Messages API for WhatsApp.

* * *

January 28, 2026

_Cloud API_

Added new [pricing policy for AI Providers](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers).

Effective February 16, 2026, in countries where Meta is legally required to support AI Providers, Meta will charge AI Providers for non-template messages sent to WhatsApp users.

* * *

December 18, 2025

Message Templates

_Business Management API_

Added `hsm_ids` field to DELETE [WhatsApp Business Account > Message Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#delete-version-waba-id-message-templates) endpoint. Accepts an array of up to 100 template IDs to delete in a single request. Cannot be combined with the `name` or `hsm_id` parameters. See [Delete templates by IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-management#delete-templates-by-ids).

* * *

December 8, 2025

Message Templates

_Cloud API, Business Management API_

Added [business portfolio pacing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/portfolio-pacing), a new template message delivery batching mechanism that allows time to gather feedback on any template sent as part of a large-scale messaging campaign.

* * *

December 4, 2025

Marketing Messages

_Marketing Messages API for WhatsApp_

Businesses that use Marketing Messages API for WhatsApp can now [view metrics for quick replies](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/view-metrics).

* * *

December 3, 2025

Marketing Messages

_Cloud API_

[Coupon code templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/coupon-templates) now support codes with up to 20 characters, instead of 15.

* * *

December 1, 2025

Business Encryption

_Cloud API_

Added [No Storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/no-storage), an alternative [Local Storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage) configuration. With No Storage, in-transit data is kept for a shorter period of time, and at-rest data is not persisted.

* * *

November 26, 2025

_Embedded Signup_

Added a note in [embedded signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#how-it-works) indicating users may experience a new completion flow for all versions. A new **View your setup guide** button will take users to a new setup guidance page in the WhatsApp Manager, which will provide next steps on:

- Business verification
- Resolving integrity issues and accessing Business Support Home
- Sending the first message via a partner solution
- Sending business-initiated messages using templates

* * *

November 25, 2025

Messages

Webhook Subscriptions

_Embedded Signup_

The following messages event webhooks are now supported for [Coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#edit) in Embedded Signup:

- [Edit messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#edit)
- [Revoke messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#revoke)

* * *

November 19, 2025

Marketing Messages

_Marketing Messages API for WhatsApp_

[Marketing Messages API for WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) (formerly known as Marketing Messages Lite API) is now generally available.

* * *

November 11, 2025

Beginning in early **December 2025**, we will begin supporting Flows on WhatsApp Web. Users will be able to open, complete, and view Flow responses on WhatsApp Web companions. No action is required, this feature will be enabled automatically.

We are launching Data API version 4.0, which features improvements to the security of the Flows endpoints.

#### WhatsApp Flows Endpoints Security Enhancements (Data API Version 4.0)

To further protect user interactions and ensure requests are genuinely from the intended recipients, we have strengthened the security of WA Flows endpoints. Previously, the system relied on flow tokens as identifiers. While effective, we have added some improvements to the verification process.

We have introduced a robust two-signature authentication mechanism:

1\. **Platform-side Signature Verification**: Our platform now verifies the authorization of requests for specific flow messages. This process is handled entirely by our system and does not require any changes or action from your business.

2\. **Flow Token Signature**: Businesses now have the option to use an extra layer of authentication. This signature is generated by our system and added to the data channel request payload. This signature can be optionally used by businesses to verify that requests originate from users who received the corresponding flow message, helping ensure authenticity and security of data channel endpoints.

#### What Does This Mean for Businesses?

No action required for the platform-side verification; it is managed by us.

Optional enhancement: Businesses can choose to use the flow token signature authentication for added security ( [More details](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#data_exchange_request)).

To enable the improvements, set the `data_api_version` to `4.0` in the Flow JSON.

* * *

November 3, 2025

Messages

Webhook Subscriptions

_Cloud API_

- Updated the [unsupported messages webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported) by adding details about the actual message type.
- Added new `played` [status messages webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status)`status` value, which indicates when a voice message is played by the Whatsapp user.

* * *

November 3, 2025

Webhook Subscriptions

_Cloud API_

Updated the [unsupported message webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/unsupported) by adding details about the actual message type.

Added new [played status message webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) which indicates when a voice messge is played by the Whatsapp user.

* * *

October 31, 2025

Marketing Messages

WhatsApp Business Account

_MM Lite API_

- Added two new [Automatic Creative Optimization types](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#product-extensions): product extensions and text formatting optimization.
- Launched a new endpoint to support [WABA-level opt-out](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#configure-automatic-creative-optimizations--whatsapp-business-account-level-) for automatic creative optimizations.

* * *

October 23, 2025

MM Lite Onboarding

_Embedded Signup_

The following countries/regions are now supported for [Coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users#onboarding-whatsapp-business-app-users--aka--coexistence--) in Embedded Signup:

- Australia
- Japan
- Philippines
- Russia
- South Korea
- Turkey
- European Economic Area (EEA)
- European Union (EU)
- United Kingdom (UK)

* * *

October 20, 2025

Marketing Messages

_MM Lite API_

- [Offsite conversion metrics](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/viewing-metrics) is now available in WhatsApp Business Manager and in the [Template Analytics API](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics).
- Added two new Automatic Creative Optimization features: [Headline extraction](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#headline-extraction) and [Tap-target title extraction](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#tap-target-title-extraction).

* * *

October 20, 2025

Messages

Webhook Subscriptions

_Cloud API_

Ad click IDs will not be included in incoming [text messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/text) webhooks payloads describing an incoming message that originated from a [WhatsApp Status ad placements⁠](https://www.facebook.com/business/help/1074444721456755?id=805840565113559).

* * *

October 17, 2025

Marketing Messages

_MM Lite API_

Added [`marketing_messages_onboarding_status`](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding#if-you-want-to-check-tos-and-intent-request-status-for-the-business-manager) and [`owner_business_info`](https://developers.facebook.com/documentation/business-messaging/whatsapp/docs/whatsapp/marketing-messages-lite-api/onboarding#if-you-want-to-check-tos-and-intent-request-status-for-the-business-manager) fields to check Terms of Service and Intent request status for business manager.

* * *

October 17, 2025

_Embedded Signup_

If you don’t want to configure and host the Embedded Signup [implementation code](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) on your website or customer portal, you can now use [Hosted Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/hosted-es) (“Hosted ES”) instead.

Hosted ES is a pre-configured implementation of Embedded Signup that is hosted by Meta. You can get a link to Hosted ES in the App Dashboard and add it to your website or customer portal. Business customers who click the link will be presented with a webpage with a “Get started” button that launches the Embedded Signup flow:

![](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/557247008_1487309905743315_2332288243528054136_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=JYDMJQ2kuEsQ7kNvwHee-gw&_nc_oc=AdpqyqQFKfnq4avHz1W0cRoezC3IR1Zpp2ITwlCB_B1OWmkv0V6o_t8UWIP2YOQzlZc&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=LPl-FnCBGv1itpy9kDOepQ&_nc_ss=7b289&oh=00_AQTkUZZKZvp_OBzW3jJ8gQSqymoRVcYcV-UpxJwGJzLVAw&oe=6B19398A)

* * *

October 16, 2025

Messages

Webhook Subscriptions

_Cloud API, Business Management API_

- Incoming media messages webhooks ( [image messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/image), [video messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/video), etc.) now include the incoming media asset’s media URL, which is assigned to the `url` property.
- You can now designate an [audio message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages) as a **voice message**. Delivered voice messages appear in the WhatsApp client with a play icon, waveform graphic, profile image, and a microphone icon. If the recipient has enabled [voice message transcripts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F241617298315321%2F&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA), a text transcription of the message can also appear:

![](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/562379210_2249057198900177_5743647093897895635_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TAlLxP5IE08Q7kNvwExO8yW&_nc_oc=AdqJ9KHlxEIs0flY81NsxCLUKX2BdPsHrQzK0YNyFAYxuWLkfHJSmEoK1HjhH7axSbk&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=LPl-FnCBGv1itpy9kDOepQ&_nc_ss=7b289&oh=00_AQSN09sjgVSnGBgPnSqgnbHZnJKHXr7ujMwXdqsXx4-nsQ&oe=6B19408C)

* * *

October 14, 2025

Marketing Messages

_MM Lite API_

The [`product_policy`](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#send-marketing-template-messages) field is now 100% rolled out for businesses customers.

* * *

October 8, 2025

Webhook Subscriptions

WhatsApp Business Account

_Cloud API, Business Management API_

- [Messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits) are now business portfolio-based instead of business phone number-based, and the initial increase via scaling path is now 2,000 instead of 1,000. To support this change, for version 24.0 and newer requests, a new `whatsapp_business_manager_messaging_limit` field has been added, which returns the owning business portfolio’s messaging limit. This field is available on the following endpoints:

  - [GET /<BUSINESS\_PORTFOLIO\_ID>](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business#Reading)
  - [GET /<WHATSAPP\_BUSINESS\_ACCOUNT\_ID>](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api#Reading)
  - [GET /<BUSINESS\_PHONE\_NUMBER\_ID>](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#Reading)
- For version 24.0 and newer requests, the `messaging_limit_tier` on the [GET /<BUSINESS\_PHONE\_NUMBER\_ID>](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#Reading) endpoint now returns the owning business portfolio’s messaging limit.
- For version 24.0 and newer requests, added error code `131059` which is returned when querying the [GET /<WHATSAPP\_BUSINESS\_ACCOUNT\_ID>/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#Reading) endpoint with an invalid [pagination cursor](https://developers.facebook.com/docs/graph-api/results#cursors). If you get this error, retry your request without `before` or `after` cursors. This will generate and return new cursors for paginated responses.
- For version 24.0 and newer requests, the [status messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhook no longer includes the `conversation` object, unless the webhook is for a message sent during an open [Free Entry Point window](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#free-entry-point-windows).

_Embedded Signup_

[Embedded Signup version 4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) is now available. Version 4 provides a simplified onboarding experience and allows you to onboard business customers to multiple products (WhatsApp Cloud API, Marketing Messages Lite API, [Ads that click-to-WhatsApp⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fproducts%2Fads-that-click-to-whatsapp&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) and the [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api)).

* * *

October 8, 2025

MM Lite Onboarding

Marketing Messages

_Embedded Signup_

Embedded Signup version 4 is now available. Version 4 provides a simplified onboarding experience and allows you to onboard business customers to multiple products (WhatsApp Cloud API, Marketing Messages Lite API, Ads that click-to-WhatsApp and the Conversions API). For more information, see the [versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) and [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) page.

_MM Lite_

Updated the [onboarding page](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding#onboarding-business-customers) with an onboarding video tutorial.

* * *

October 6, 2025

_Groups API_

Introducing [WhatsApp Groups API](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups), which enables programmatic creation and management of groups on WhatsApp.

* * *

October 3, 2025

_Solution providers_

[Access verification](https://developers.facebook.com/docs/development/release/access-verification) is no longer required to become a [Tech Provider](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/get-started-for-tech-providers).

* * *

October 1, 2025

_Cloud API, Marketing Messages Lite API, Pricing_

Changed [WhatsApp Business Platform rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates).

- Increased marketing message rates for United Arab Emirates.
- Increased utility and authentication message rates for Colombia.
- Decreased marketing message rates for Mexico.
- Decreased utility and authentication message rates for Saudi Arabia, Argentina, and Egypt.
- Zimbabwe is now mapped to our “Rest of Africa” region vs. “Other.” Messages delivered to WhatsApp users with a +263 country calling code (Zimbabwe) will now be charged “Rest of Africa” rates.

* * *

October 1, 2025

Marketing Messages

_MM Lite API_

Updated the [support page](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/support) with new troubleshooting guides.

* * *

September 29, 2025

MM Lite Onboarding

Marketing Messages

_MM Lite API_

Added a [Coexistence onboarding guide to MM Lite](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/for-solution-providers#onboard-whatsapp-business-app-users--aka--coexistence--). Whatsapp Business users can now onboard with their existing WhatsApp Business app account and phone number.

* * *

September 24, 2025

_Cloud API_

Added [note in the media document](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media) when retrieving a media from a media ID received via webhook, the media ID will only be available to download for 30 days. After October 9th this will only be available for 7 days.

* * *

September 10, 2025

Starting with **10th of September 2025** the Flow version 5.0 is [frozen](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/versioning#states). Please upgrade Flows on this version to the recommended version, to avoid any disruption.

We are releasing the latest Flow JSON version, 7.3, which includes improved Flow JSON validations.

#### Flow JSON Validation Updates

#### Validation for routing model and data model in Flow JSON

The Flow’s routing model's improved validation makes sure only valid routes are used for navigation. We’ve also improved the validation for the screen’s data model. These updates don't change how things work, but they make it easier to spot [errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/reference/error-codes#action-errors) in the Flow JSON.

* * *

September 8, 2025

Call Permissions

_Cloud API_

- Updated [v3 document](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions#version-3) to display an example of the v3 syntax.
- Added [Call Permissions Request](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) type under interactive objects for messages.

* * *

September 3, 2025

Webhook Subscriptions

Marketing Messages

_MM Lite API_

- On September 8th, 2025, we’re launching a new [“MM Lite ToS signed” webhook](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding#receive-mm-lite-terms-of-service-signed-webhook--preferred-), which will be sent whenever a business signs the MM Lite ToS via any method (e.g. Embedded Signup, or in WhatsApp Manager). The webhook will have a more descriptive name than the existing `AD_ACCOUNT_LINKED` webhook. The older webhook will be deprecated by Jan 1, 2026.

- [Conversion metrics](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/viewing-metrics) will now also be available in WhatsApp Manager UI and via the WhatsApp Business Management API. This means that we’re removing the ability to view MM Lite metrics for read-only Ad Accounts in Ads Manager.

- The `/marketing_messages` endpoint will [accept marketing messages for both MM Lite API and Cloud API](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#send-marketing-template-messages).


* * *

August 27, 2025

Messages

Call Permissions

_Embedded Signup_

Updated [v3 document](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions#version-3) to display an example of the v3 syntax.

_Cloud API_

Added [Call Permissions Request](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) type under interactive objects for messages.

* * *

August 22, 2025

Marketing Messages

_MM Lite API_

Added a [features page](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/features) comparing MM Lite and Cloud API features.

MM Lite API [uptime and availability metrics](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/api-status-page) are now live on [metastatus.com⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fmetastatus.com%2Fwhatsapp-business-api%3Ffbclid%3DIwY2xjawM2tbNleHRuA2FlbQIxMQBicmlkETFPWE5PUldSeE95a2tuMnA1AR66setbfmUOYwOMQ3HtM7k277dWGE5sNlomsS6qAp8WTv_DlOf4Y10k6Dhf2w_aem_ieXDJ6jqZJA6QbtWWAA2Dw&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA), providing visibility into service status.

* * *

August 14, 2025

_Embedded Signup_

In September we are simplifying the Embedded Signup flow across all versions. You can preview the simplified flow by configuring Embedded Signup with `v#-public-preview` (e.g. `v3-public-preview`) and launching the flow. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for additional details.

* * *

August 12, 2025

Webhook Subscriptions

MM Lite Onboarding

_Cloud API_

Added `AD_ACCOUNT_LINKED` event to the [`account_update webhook`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update), which triggers when a WABA has onboarded to MM LITE through Embedded Signup or Intent API giving the partner access to its ad accounts.

* * *

August 11, 2025

_Business Management API_

Added [Welcome Message Sequences](https://developers.facebook.com/documentation/business-messaging/whatsapp/ctwa/welcome-message-sequences), which allow you to populate a set of pre-defined text and FAQs or a prefilled message, that can appear in a WhatsApp thread when a user taps a Click-to-WhatsApp ad.

* * *

August 6, 2025

Marketing Messages

_MM Lite API_

Added a [image background generation](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages) field for automatic creative optimization.

* * *

August 4, 2025

_Cloud API_

Added new [whatsapp\_business\_manage\_events](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/app-review) permission to log events.

* * *

July 30, 2025

Message Templates

_Cloud API_

Changed the [Media Card Carousel Template](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/media-card-carousel-templates) requirements so that card body text is no longer mandatory.

* * *

July 25, 2025

Marketing Messages

_MM Lite API_

- Updated [references](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/guides/deep-links#form-fields) to “Mobile App ID” to “Meta App ID” when creating a template to avoid confusion.
- Added a [Template-to-ad-syncing guideline](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/measuring-conversion) for clients to follow to ensure all templates be set up for conversion metrics.

* * *

July 25, 2025

Message Templates

_Cloud API_

Added the [Tap target title URL override](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/tap-target-url-title-override) message template.

* * *

July 22, 2025

Marketing Messages

_MM Lite API_

Local Storage is now available for MM Lite. If you have already enabled [Local Storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage) for the Cloud API, your existing settings are automatically applied to the MM Lite API.

* * *

July 16, 2025

Marketing Messages

_MM Lite API_

Added a troubleshooting guide on how to identify admins of a business portfolio using Meta Business Suite or the API. Both methods return the same results.

- [Meta Business Suite⁠](https://business.facebook.com/): Navigate to the Business Settings to view users with **Full Control** access.
- API: [GET /<WHATSAPP\_BUSINESS\_ACCOUNT\_ID>](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api) and [GET /<BUSINESS\_PORTFOLIO\_ID>/business\_users](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/business_users) endpoints to get a list of business portfolio admins.

* * *

July 15, 2025

Marketing Messages

_MM Lite API_

- Added [`marketing_messages_onboarding_status` field](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding#checking-eligibility-status) which provides more granular eligibility status data. The field will be a replacement for [`marketing_messages_api_status` field](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding#checking-eligibility-status--alternative-) which will be deprecated in version 24.0.
- Fixed the `marketing_messages_lite_api_status` field to correct a bug which was erroneously returning `ELIGIBLE` when it should have returned `ONBOARDED`. This field will be deprecated in version 24.0, so we recommend using the new `marketing_onboarding_status` field instead.
- Changed the `marketing_messages_api_status` field to no longer require one or more registered phone numbers, or one or more MM Lite API-ready templates, in order for `ONBOARDED` to be returned.

* * *

July 15, 2025

Multi-Partner Solutions

Calls

_Cloud API_

[WhatsApp Business Calling API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling) now available.

_WhatsApp Business Platform_

[Multi-solution Conversations is now available in open beta](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-solution-conversations)

Multi-solution Conversations enables businesses to use multiple partners and solutions on the same phone number, enabling a seamless chat thread experience for their customers.

* * *

July 8, 2025

On **9th of September 2025** Flow version 5.0 will [freeze](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/versioning#states). Please upgrade Flows on this version to the recommended version, to avoid any disruption.

This release introduces Flow JSON version 7.2, with improvements to the Flow JSON validations.

#### Component updates

#### Validation for nested expressions in Flow JSON actions

[Nested expressions](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#nested_expressions) used in [actions](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#actions) are now validated to ensure referenced variables in the data model exist.
This doesn’t add any functional change, but makes it easier to spot [errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/reference/error-codes#action-errors) on Flow JSON.

* * *

July 7, 2025

Webhook Subscriptions

WhatsApp Business Profile

_Business Management API_

Added `PROFILE_PICTURE_LOST` as a new `alert_type` to [account\_alerts](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_alerts) webhooks, to notify you when a business phone number’s business profile photo has been deleted.

* * *

July 1, 2025

Marketing Messages

_MM Lite API_

Per-message pricing now applies to MM Lite API! See [Pricing on the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) to learn more.

* * *

July 1, 2025

_Cloud API_

[Per-message pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) is now live.

* * *

June 24, 2025

Marketing Messages

_MM Lite API_

_Permissions_

The [ads\_read](https://developers.facebook.com/docs/permissions#a) permission is now optional for partners. This change impacts the [Intent API](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/for-solution-providers#-recommended--onboard-a-business-to-mm-lite-api-using-the-intent-api) and the [Embedded Signup](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/for-solution-providers#onboard-a-business-to-mm-lite-api-using-embedded-signup) onboarding flows. Prior to this change, partners had to apply for App Review to get advanced access for this new permission, regardless of whether or not their app intended to call the [Insights API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights) for conversion metrics. Now, partners only need to request advanced access for this permission via App Review if their app intends to use the Insights API.

_Automatic Creative Optimizations_

Added [text overlays](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#text-overlays) and [image animation](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#image-animation) Automatic Creative Optimizations. Like other optimizations, these are enabled by default on all templates, but can be disabled upon template creation, or when editing a template.

* * *

June 20, 2025

Marketing Messages

_MM Lite API_

Businesses in Russia who were previously unable to send messages via MM Lite API can now do so. Note that these businesses will not have access to some advanced features, but can still take advantage of all other benefits, such as exclusive [marketing features](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api). For more details, see [Geographic availability of features](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/get-started#russia).

* * *

June 18, 2025

_Embedded Signup_

[Solution Partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview#solution-partners) can now claim [sandbox accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#sandbox-accounts).

* * *

June 13, 2025

Official Business Account

Phone Numbers

_Cloud API_

You can now [request Official Business Account status via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts#requesting-oba-status-via-api) and [edit your display name via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#updating-display-name-via-api). Before you could only do this using WhatsApp Manager.

* * *

June 10, 2025

On **9th of September 2025** Flow version 5.0 will [freeze](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/versioning#states). Please upgrade Flows on this version to the recommended version, to avoid any disruption.

We are releasing the latest Flow JSON version, 7.1, with a new component and several enhancements.

#### Component Updates

#### Update to the ChipsSelector component

- We are updating the ChipsSelector component to align its behaviour with other list selection components (i.e. CheckboxGroup, RadioButtonsGroup and Dropdown). The ChipsSelector component can now:
  - Be used inside If/Switch components

  - Have “on-select-action” and “on-unselect-action” properties defined at its root.

#### [Image Carousel component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#image_carousel)

- The Image Carousel component allows users to slide through multiple images.


* * *

June 10, 2025

Marketing Messages

_MM Lite API_

Added two new Insights API fields so you can [get read rate and click rate benchmarks via API](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/viewing-metrics#benchmark-metrics) instead of only via WhatsApp Manager:

- `marketing_messages_read_rate_benchmark`
- `marketing_messages_click_rate_benchmark`

* * *

June 5, 2025

Webhook Subscriptions

_Embedded Signup_

Embedded Signup now gives business customers the option to have us automatically identify purchase or lead gen events in message threads that originate from ads that click to WhatsApp.

![](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/503425036_1029531339304862_7305936950282438326_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=SqPPGWHWKJEQ7kNvwHbSNWa&_nc_oc=AdqVtB8UxoJpv4Clh4K2RBu-JBZ0zz-0ka63Kkqq6Due9cwJT_DFKF48hmGKG1U1qNk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=LPl-FnCBGv1itpy9kDOepQ&_nc_ss=7b289&oh=00_AQT8_LnVX-hdQu0hG0eaE-cL1pHihzHp_SuQb7RfcADiAQ&oe=6B19288D)

To be notified of these events, you can subscribe to the new new **automatic\_events** webhook, and optionally, report them via Conversions API. See [Automatic Events API](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/automatic-events-api) for more details.

* * *

June 4, 2025

Webhook Subscriptions

Phone Numbers

_Business Management API_

A [phone\_number\_quality\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_quality_update) webhook with `event` set to `THROUGHPUT_UPGRADE` and `current_limit` set to `TIER_UNLIMITED` will now be triggered if your business phone number is upgraded to [higher throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput).

* * *

May 29, 2025

_Cloud API_

Added [error code](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)`132018` for help diagnosing invalid parameters when attempting to send a template message. Applies to version 23.0 and newer versions.

_Embedded Signup_

[Version 3](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions#version-3) is now available. As part of this release, we have introduced versioning that will align with Graph API’s release cadence. The following changes apply to version 3:

- `only_waba_sharing` is no longer a valid `extras.featureType` value, since [bypassing the phone number screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/bypass-phone-addition) is obsolete now that business customers are able to complete the flow with a verified business phone number, unverified number, or no number at all.
- Added `extras.version` which must be set to `3` to enable version 3.
- Added `extras.features` for enabling [Marketing Messages Lite API](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api) and [App-Only Install](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/app-only-install) onboarding.
- Added `extras.features.api_access_only` for enabling App-Only Install onboarding.
- Enabling Marketing Messages Lite API onboarding must now be done through the `extras.features` instead of `extras.featureType`.
- [Session info](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) will be automatically enabled for all users. Partners will still have to add an event listener on the same window to process incoming information.
- `coexistence` is no longer a valid `extras.featureType` value, you must use `whatsapp_business_app_onboarding` to launch the [Whatsapp Business App onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) flow.
- Measurement partners currently cannot use version 3.
- [Pre-filled data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data) will no longer bypass any screens, to provide business customers the opportunity to review and change data.

* * *

May 23, 2025

Marketing Messages

_MM Lite API_

Added [Android deep link](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/guides/deep-links) support.

* * *

May 21, 2025

Marketing Messages

_MM Lite API_

Added an [Error messages](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/viewing-metrics#error-metrics) section to WhatsApp Manager that shows a summary of errors encountered by your templates within a given period of time.

* * *

May 20, 2025

Marketing Messages

_MM Lite API_

Added [new error codes](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/support#error-codes) to help diagnose messaging errors. These will be available with Graph API version 23.0.

- `134100`
- `134101`
- `134102`
- `134103`

* * *

May 5, 2025

MM Lite Onboarding

_Embedded Signup_

Solution providers can now [onboard WhatsApp Business app users](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) who have a WhatsApp Business app phone number with an India country dialing code.

* * *

April 16, 2025

Marketing Messages

_MM Lite API_

_Limited access available for [tracking click events](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/guides/tracking-click-events)._

We are offering a limited roll-out of webhook access to click events on marketing messages sent using MM Lite. [Read the “Tracking click events” page for more information](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/guides/tracking-click-events)

* * *

April 11, 2025

Marketing Messages

_MM Lite API_

_Early access to Automated Creative Optimizations_

We are piloting a new optimization capability exclusive to MM Lite API (not available on Cloud API), which automatically enhances the visual appeal and engagement of marketing messages. Similarly to Advantage+ creative, this capability tests minor variations of your existing image header with different crop orientations or color filters, and automatically selects the variant which is getting the highest click-through rate over time with no input needed from you.

A small group of businesses will be getting early access to this feature starting May 5, with the ability to opt Templates out via the message template API. For more details, see [Automated Creative Optimizations](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/sending-messages#automatic-creative-optimizations).

Please reach out to your partner, if you would like to be included in early access to this feature.

* * *

April 9, 2025

_Template Categorization_

We no longer support the `allow_category_change` property during template creation. Previously, if set to true in a template creation request, this allowed us to update a template’s category to marketing, if we determined marketing to be its category per its content and our guidelines. This is now the default behavior.

* * *

April 8, 2025

Starting **April 8th, 2025** Flow versions 2.1, 3.0, 3.1, and 4.0 are now [frozen](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/versioning#states). Please upgrade Flows on these versions to the recommended version, to avoid any disruption.

#### Message template updates

#### Flows can now be sent with other buttons in message templates

You can now send message templates with a Flow and [other types of buttons as part of the same message](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components#buttons).

An icon can now be selected for different types of Flows, and a default icon will be displayed if none is selected. This will not affect templates that have already been sent.

You can create message templates from [WhatsApp Manager⁠](https://business.facebook.com/latest/whatsapp_manager/) or directly via [API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi).

* * *

April 8, 2025

Messages

_Cloud API_

Added [typing indicators](https://developers.facebook.com/documentation/business-messaging/whatsapp/typing-indicators) so you can let WhatsApp users know that you are preparing a response.

* * *

April 2, 2025

WhatsApp Business Account

_WhatsApp Manager_

Added ability to [create](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts#create-a-waba-via-meta-business-suite) and [share](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts#share-your-waba-with-a-solution-provider) WhatsApp Business Accounts using WhatsApp Manager.

* * *

April 1, 2025

Marketing Messages

_MM Lite API_

_MM lite is now in Open Beta_

With this update, MM lite has:

- **Self-signup for all partners and businesses**. All businesses and solution providers (including Solution Partners, Tech Providers and Tech Partners) can now use self-serve onboarding flows to onboard to MM Lite API. See documentation on [Onboarding](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/onboarding) for more details.
- **Global availability**. MM Lite API is now available in all regions where Cloud API is also available. Note that while the API is available, some geographic variation of features may apply, [see details here](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/get-started#geographic-availability-of-features).

* * *

April 1, 2025

_Pricing_

Lowered [authentication-international pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Nigeria, Pakistan, and South Africa.

* * *

March 31, 2025

_Cloud API, On-Premises API_

Payments API for business portfolios with Singapore addresses is no longer available.

* * *

March 27, 2025

Marketing Messages

Message Templates

_MM Lite API_

_Updates to character and emoji limits in Templates_

This update applies across all Templates on the Business Messaging API, and is not specific to MM Lite API (also applies on Cloud API).

As part of our ongoing efforts to improve the performance and user experience of our messaging platform, we are introducing changes to the body component of marketing templates via Cloud API and MM Lite API. These changes will impact the character limits and emoji usage in the body component, depending on the format and tag of the template.

**Key Updates**:

- Character limits for the body component will vary based on the template format and tag
- The number of emojis allowed in the body component may also be limited.

These updates are designed to enhance the performance and user experience of our messaging platform. While these changes may require some adjustments to your template creation process, they can ultimately lead to better performance and engagement with your customers.

* * *

March 20, 2025

WhatsApp Business Account On-Behalf Requests

_Cloud API_

Added [partner-initiated WABA creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview) to replace the [On-Behalf-Of](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/obo-model-deprecation) (“OBO”) account ownership model, which is [being deprecated](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/obo-model-deprecation). Starting September 30, 2025, WABAs can no longer be onboarded to the OBO model.

* * *

March 11, 2025

Flow JSON version **7.0** is now available with component improvements.

#### Component updates (Flow JSON Version 7.0)

#### New property “label-variant” on TextArea and TextInput

You can now utilize the _label-variant: 'large'_ attribute to display a large label on TextArea or TextInput components. This feature allows the label to be positioned above the input field, accommodating up to 4 lines of text for improved readability and user experience.

#### Update to on-select-action behaviour

In Flow JSON version 6.0, we introduced a breaking change that triggered the on-select-action at the component level when a new screen was rendered. This same functionality is present in Flow JSON versions 6.1, 6.2, and 6.3.

Reversion of this Change: We are reverting this change in Flow JSON version 7.0. From this version onwards, if an on-select-action is present on the component level, it will not be triggered when a new screen is rendered. This behavior is identical to that of Flow JSON versions 5.1 and older.

#### Form validations introduced for init-values and error-messages

We've introduced type checking for _init-values_ and _error-messages_ properties in the Form component. This ensures that values match the expected types where they're used.

For example, a TextInput with input-type="number" will only accept numeric init-values. Non-numeric values will trigger an error message.

* * *

February 27, 2025

Marketing Messages

_App Dashboard_

Added additional tiles to the [App Dashboard](https://developers.facebook.com/apps) \> **WhatsApp** \> **Quickstart** panel to make it easier for you to get started with complementary products that can help you scale business messaging:

- [Marketing Messages Lite API](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api)
- [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api)
- [Marketing API](https://developers.facebook.com/documentation/ads-commerce/marketing-api)

These tiles make it easier to find documentation for these products and automatically add required permissions to an App Review request, which you can review and submit at your convenience.

![](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/485152013_950048063974284_3173044385037889136_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=HEVrSX0P5wYQ7kNvwE8N8jq&_nc_oc=Ado34gLIcueSGHwWVHcROh21MBEe21wGe_dJJtc37taI8FhwZaNT9WxooVeI4BG-DPQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=LPl-FnCBGv1itpy9kDOepQ&_nc_ss=7b289&oh=00_AQTYOIucqh5fllEiNYyWpSLG8Gg8j7JmIlahs6YSgu491w&oe=6B1922CF)

Note that these tiles only appear for products that you are eligible to use.

* * *

February 14, 2025

Message Templates

_Cloud API_

Added new endpoints to support [template groups](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-groups) and [template group analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-group-analytics), which allows you group sets of templates for easier analytic analysis.

- Added [GET /<WABA\_ID>/template\_groups](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/template_groups#Reading)
- Added [POST /<WABA\_ID>/template\_groups](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/template_groups#Creating)
- Added [GET /<WABA\_ID>/template\_group\_analytics](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/template_group_analytics#Reading)
- Added [GET /<TEMPLATE\_GROUP\_ID>](https://developers.facebook.com/docs/graph-api/reference/business-messaging-template-group#Reading)
- Added [POST /<TEMPLATE\_GROUP\_ID>](https://developers.facebook.com/docs/graph-api/reference/business-messaging-template-group#Updating)
- Added [DELETE /<TEMPLATE\_GROUP\_ID>](https://developers.facebook.com/docs/graph-api/reference/business-messaging-template-group#Deleting)

* * *

February 11, 2025

MM Lite Onboarding

_Embedded Signup_

Added ability for solution providers to [onboard WhatsApp Business app users](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) via Embedded Signup (aka “Coexistence”).

* * *

February 1, 2025

_Pricing_

- Lowered [authentication pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.

- Added [authentication-international pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.


* * *

January 23, 2025

_Embedded Signup_

Added ability for business customers of solution providers to claim [“555” business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#555-business-phone-numbers) when onboarding via Embedded Signup.

* * *

January 16, 2025

_Cloud API_

Added the [Block API](https://developers.facebook.com/documentation/business-messaging/whatsapp/block-users) giving businesses the ability to manage unwanted spam by blocking or unblocking specific customer phone numbers.

* * *

January 14, 2025

This release includes the latest Flow JSON version, **6.3**, with a new component and tooling improvements.

#### Component updates (Flow JSON version 6.3)

#### [Chips selector component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#chips_selector)

The Chips Selector component simplifies tasks, such as selecting preferences or time slots, by presenting options in a compact and interactive format.

#### Footer supported with RichText component

The RichText component can now be used in conjunction with the Footer component on the same screen, allowing the Flow to navigate from or end at a screen that includes RichText.

#### Developer tooling improvements

Some Flow APIs have been simplified, making them easier to create and send:

#### Published Flow can be created in a single API call

Two new optional parameters (`flow_json`, `publish`) are now available in the [Create Flow API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#create) call, which allow you to provide the Flow JSON and publish the new Flow immediately. Previously, at least three API calls were required (Create Flow, Update Flow JSON, and Publish Flow).

#### Simplified send Flow API call

The [number of required parameters for sending a Flow has decreased](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#userinitiated). You now only need to specify `flow_message_version`, `flow_cta` and `flow_id/flow_name`. The rest of the parameters are now optional.

#### Simplified creation of message template with a Flow

Similarly, the number of required parameters has decreased for [creation of message template with a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#create-a-message-template-with-a-flow). Only `text`, and flow identifier `flow_id/flow_name/flow_json` need to be provided for Flow `button`. The rest of the parameters are now optional.

* * *

January 7, 2025

Solution Migration

Multi-Partner Solutions

_Multi-Partner Solutions_

- Added ability to migrate business customers off of Multi-Partner Solutions [via Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-customers-off-solutions-via-embedded-signup) and [via Meta Business Suite](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-customers-off-solutions-via-meta-business-suite). Both methods skip business phone number re-verification.
- Added `app_id` parameter to the [POST /<WHATSAPP\_BUSINESS\_ACCOUNT>/set\_solution\_migration\_intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/set-solution-migration-intent-api#Creating) endpoint to allow for migration off of Multi-Partner Solutions.

* * *

December 10, 2024

This release introduces a new Flow JSON version with a new component and several tooling improvements.

#### Component updates (Flow JSON version 6.2)

#### [NavigationList component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#navlist)

The Navigation list offers a user-friendly way to explore multiple options within a Flow. Each list item enables navigation and can display a range of content, including text, images, and tags, making it easy for users to move between different screens in the Flow.

#### Regular expressions supported in TextInput component

Introduced a new pattern property to enable regular expression validation for [text inputs](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#textinput) with input-type as text, password, passcode and number.

#### Developer tooling improvements

This release also adds some features to the API, and makes some of those available on the Builder:

#### Published Flows can be edited from the Builder

All new Flows could be edited from the API since November, and now they can also be edited from the Flows Builder on WhatsApp Manager. This enables changes to be made directly within the same Flow, allowing messages to be sent with the updated content using the same Flow ID, eliminating the need to recreate the Flow.

#### API to migrate (copy) Flows from one WABA to another

Flows can be migrated from one WhatsApp Business account (WABA) to another owned by the same business. Migration doesn't move the source Flows, it creates copies of them with the same names in the destination WABA.
[migration API documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#migrate) and included in [the Flows API Postman collection.⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.postman.com%2Fmeta%2Fwhatsapp-business-platform%2Frequest%2Funjqd6w%2Fmigrate-flows&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)

#### Endpoint encryption examples in C\# & Go

Example code is now available for Flows endpoint [in C# here⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fcsharp%2FFlowsEndpoint&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) and
[in Go here.⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fgo%2Fflows-endpoint&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)

#### Flow previews can be shared from the Builder

A new share button will generate the [preview URL](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#preview) without the need to use the existing API, so it can be shared with other users and embedded as an iframe into other applications.

#### New Flow JSON deprecation webhooks

Introducing [new webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowswebhooks#versionwarning) when the Flow version is about to be [frozen or expired](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/versioning#version-support-and-lifecycle). These warnings will also be visible on the Builder.

* * *

December 10, 2024

_Embedded Signup_

Added [Sandbox accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#sandbox-accounts) for easier testing of the Embedded Signup flow.

* * *

December 1, 2024

Marketing Messages

_MM Lite API_

_USA availability, and checking MM Lite eligibility via API_

Businesses in the USA are now eligible to use the MM Lite API.

In addition, a new MM Lite enrolment parameter allows businesses and partners to programmatically check MM Lite eligibility. See API docs for details.

* * *

November 18, 2024

Marketing Messages

_MM Lite API_

_Reduced sync and async latency_

MM Lite team has quickly responded to feedback on “async” or “delivery” latency. This is defined as the time between an API call being received by MM Lite API, and MM Lite API dispatching a “delivered” webhook, assuming a user is online when the message is sent.

MM Lite previously had a p99 “async” delivery time of 12s, vs. p99 of 5s on Cloud API. This time has now been reduced to 9s. No action is required on a business or partner’s part.

* * *

November 18, 2024

Webhook Subscriptions

Marketing Messages

_Cloud API_

- Added [user preferences for marketing messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits).
- Added [user\_preferences](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences) webhook field for user preferences for marketing messages.
- Added error code `131050` for messages webhooks, indicating message non-delivery due user marketing preferences.

* * *

November 15, 2024

Marketing Messages

_MM Lite API_

_New easier onboarding flow, for partner-managed businesses_

MM Lite is rolling out a new way for partners to guide a business through signing the MM Lite Terms of Service and moving to MM Lite.

In parallel with the Embedded Signup flow already available, a partner will also alternatively be able to initiate the following flow:

1. Call an ‘Intent API’ endpoint to indicate a BMID the partner wishes to assist in migrating to MM Lite. (If a BMID contains any OBO WABAs, these must be migrated to ‘shared’ prior to this event).
2. Admins of that BMID will receive a notification that they have been invited to start sending marketing messages with optimizations via MM Lite. This notification is in Business Manager and via email.
3. Once accepted, and MM Lite setup and Ad account syncing is complete, a webhook will be triggered to the partner and all subscribers indicating that MM Lite onboarding is complete, and including the linked Ad IDs.
4. The partner may now call the “send” endpoint of MM Lite on this business’ behalf, and call an API to fetch an updated token with permission to access the business’ Ad account metrics.

See API docs for details on this new onboarding flow.

* * *

November 13, 2024

WhatsApp Business Account Users

WhatsApp Business Account

_Cloud API_

Added [GET /<SOLUTION\_ID>/access\_token](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-solution/access-token-api#Reading) endpoint for [getting business tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions#getting-customer-business-tokens) of business customers who have onboarded to the platform via a Multi-Partner Solution.

* * *

November 12, 2024

We are releasing 2 new Flow JSON versions, alongside some exciting tooling improvements:

#### Component updates (Flow JSON Version 6.1)

#### [CalendarPicker component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#calendarpicker)

New component that allows users to select a single date or a range of dates from a more user-friendly full calendar view making it easier to navigate dates and visualize date availability.

#### Flow JSON Version 6.0

Version 6.0 introduces three backwards incompatible changes:

String values in component properties can't be empty. Previously values such as “”, “ “, “\\n”, “\\t”, “\\n” were accepted; from version 6.0 these are no longer valid.

Maximum image size for list components (Checkbox Group, Radio Buttons Group, Dropdown) is reduced from 300KB to 100KB.

If on-select-action is present on the component level, it will be triggered when the new screen is rendered, whether via cache or back-and-forth navigation.

This new version is fully available now, and introduces the following new features:

#### [Nested Expressions and string concatenation in component properties](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson\#nested_expressions)

Boolean expressions and string concatenation can now be used in component properties. Expressions can combine static and dynamic data.

#### [New update\_data action](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson\#update-data-action)

A new action has been added to support dynamic updates of the current screen based on user interactions. This action can be used to update elements on the same screen in response to user inputs, handle dynamic data relationships, promote reusable templates, and more.

#### New on-unselect-action property

A new property has been added to several [components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components) that works similarly to the existing on-select-action but will allow changes made by the update\_data operation in the on-select-action to be reverted.

#### OptIn and EmbeddedLink can now open external links

A new action [open\_url](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#open-url-action) can be used in on-click-action to open external links in Flows from EmbeddedLink and OptIn components. These external links will open in the device's default browser.

#### Developer tooling improvements

We are introducing a new page within the Builder, and improvements to the API and onboarding through the UI:

#### Business insights

Statistics on how consumers interact with your Flows can now be found on the builder on published Flows. These metrics help track Flow performance and reveal usage trends, including the count of user interactions with Flows.

#### [Published Flows can now be edited](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/lifecycle)

All new Flows can be edited by updating their metadata or Flow JSON via API, even after they have been published. This enables changes to be made directly within the same Flow, allowing messages to be sent with the updated content using the same Flow ID, eliminating the need to recreate the Flow.

#### Simplified Flows onboarding

All businesses can now start creating and building Flows. To send and publish a Flow, business verification and high message quality are still [required](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted#prerequisites).

* * *

November 12, 2024

Solution Migration

Multi-Partner Solutions

_Cloud API_

Added [POST /<WHATSAPP\_BUSINESS\_ACCOUNT>/set\_solution\_migration\_intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/set-solution-migration-intent-api#Creating) endpoint to enable Tech Providers to [migrate business customers](https://developers.facebook.com/docs/whatsapp/embedded-signup/migrating-customer-assets#switching-solution-partners-with-multi-partner-solutions) from one Solution Partner and Multi-Partner Solution to another Solution Partner and Multi-Partner Solution.

* * *

November 8, 2024

Marketing Messages

_MM Lite API_

_App Conversion reporting now supported_

Businesses can now use MM Lite API to measure when marketing messages lead users to perform app events, such as purchases, searches, or achieving levels in games. See Integrate with App Conversions for details.

* * *

November 5, 2024

Conversational Automation

_Cloud API, Business Management API_

Added [POST /<BUSINESS\_PORTFOLIO\_ID>/self\_certify\_whatsapp\_business](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/self_certify_whatsapp_business#Creating) endpoint for [partner-led business verifiation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification).

* * *

November 1, 2024

_Cloud API, Pricing_

[Service conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#service-conversations) are now free for all businesses, including via AI-enabled conversational experiences.

* * *

November 1, 2024

Marketing Messages

_MM Lite API_

_Metrics in WhatsApp Manager_

To represent this new conversation type, MM Lite API conversations are available in every surface where reporting is offered:

1. Ads Manager UI \[recommended\]
2. Marketing API “Insights API” \[recommended\]
3. WhatsApp Manager UI “WABA Insights” page and “Template Insights” page
4. Business Management API
5. Pricing webhooks

For full details on how to see MM Lite API metrics via API and in pricing webhooks, consult the MM Lite API docs.

- In the Marketing API “Insights API” response, MM Lite events can be return using fields named `marketing_messages_[event]`
- In the Business Management API “Template Analytics” endpoint, MM Lite events can be returned using the query parameter `MARKETING_MESSAGES_LITE_API`
- In the Business Management API “Conversation Analytics” endpoints, MM Lite events can be returned using the `product_type` query parameter \`MARKETING\_LITE’
- In message status webhooks, the `conversation:origin:type` and `pricing:category` fields will show as `marketing_lite`

Businesses can now see MM Lite metrics as “Marketing - lite” in the WhatsApp Manager UI:

![](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/475969840_997283928986096_7019011551543213590_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=VcXRYPcZA7QQ7kNvwH32gsC&_nc_oc=Ado0z7tkZy2CpHjyc2lWQra71sxteB5rNpKWBbrUD3BBori1kK2ktWQ43kYAYPtlits&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=LPl-FnCBGv1itpy9kDOepQ&_nc_ss=7b289&oh=00_AQRSxJNPAKbK9Hhvus9XMs6Adcdl9ysZcQKZxRP12CV6PQ&oe=6B193923)

We recommend you integrate with the Marketing API “Insights API” for MM Lite Metrics, and encourage end businesses to log into Ads Manager UI to see their metrics, instead of using the WhatsApp business surface. Ads Mgr UI and Insights API show conversion metrics that are not available on WhatsApp surfaces, and will continue to support new metrics and features as the primary surface for MM Lite API reporting as the API grows.

API docs for partners have been updated to reflect how to fetch MM Lite metrics via API.

API docs have been updated to reflect how to fetch MM Lite metrics via API, see [Viewing metrics](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/viewing-metrics).

* * *

October 30, 2024

Marketing Messages

Message Templates

_MM Lite API_

_Exclusive feature: TTLs for Marketing messages_

We continue to invest to improve consumer experiences and business outcomes. We are introducing customizable message validity periods (time-to-live or TTL) for marketing messages on MM Lite API, to ensure marketing messages are always timely and relevant for users thus performant for businesses. We are also updating our customizable range for TTL for utility and authentication templates, to provide businesses more control and flexibility.

- Marketing: From 12 hours to 30 days, for businesses on MM Lite API
- Utility: From 30 seconds to 12 hours, for businesses on Cloud API
- Authentication: From 30 seconds to 15 minutes, for businesses on Cloud API or On-Premises API

Businesses can customize the TTL of marketing, utility and authentication templates during template creation via WhatsApp Manager (via pre-set increments) and via API (in 1-second increments). This is reflected in our [dev docs](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#time-to-live--customization-and-defaults) and [Business Help Center⁠](https://www.facebook.com/business/help/1305007343713790).

* * *

October 15, 2024

Marketing Messages

_MM Lite API_

_New rate cards and pricing category for MM Lite_

Marketing message conversations initiated via MM Lite API are counted and billed separately from Marketing message conversations initiated via Cloud API. This includes updates to pricing webhooks. For details, please see [Pricing](https://developers.facebook.com/docs/whatsapp/marketing-messages-lite-api/mm-lite-api-pricing).

* * *

October 11, 2024

Solution Migration

Multi-Partner Solutions

_Business Management API_

Added [**POST /<WHATSAPP\_BUSINESS\_ACCOUNT\_ID>/set\_solution\_migration\_intent**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/set-solution-migration-intent-api#Creating) endpoint for [adding a WABA to an active multi-partner solution](https://developers.facebook.com/docs/whatsapp/embedded-signup/migrating-customer-assets#adding-a-waba-to-a-multi-partner-solution).

* * *

October 8, 2024

We are adding some tooling improvements to both the API and Flows Builder.

#### [Flows can be referenced by name using the API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow\#sending-a-flow)

Flow messages can be sent using the Flow's name instead of its ID, which is useful when you have clones of the same Flow in multiple WhatsApp Business Accounts with different Flow IDs.

You can also create a message template with a Flow using the Flow's name.

#### Flow JSON can be used when creating Message Templates through the API

It is now possible to provide Flow JSON as part of the request payload when [creating Message Templates with a Flow attached](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flows-templates), so you don't need to create and publish a Flow as a previous step.

#### Endpoint setup on Flows builder has a dedicated section

Flows with endpoint can be configured on a dedicated tab at the bottom of the Flows builder. Other endpoint-related features can also be found there, such as snippets and links to the documentation.

* * *

October 2, 2024

Message Templates

Phone Number Registration

_Cloud API_

- Starting with version 21.0 the `package_name` and `signature_hash` parameters must be defined within the `supported_apps` array when creating [one-tap autofill](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/autofill-button-authentication-templates#post-body) and [zero-tap](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/zero-tap-authentication-templates#post-body) authentication templates.
- Starting with version 21.0, to enable [local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage) on a business phone number, the number must be in an unregistered state, and you must use the [**POST /<WHATSAPP\_BUSINESS\_PHONE\_NUMBER>/settings**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/settings-api#Updating) endpoint to enable local storage before registering the number (instead of enabling during registration). To support these changes:

  - Added a `storage_configuration` parameter to the [**POST /<WHATSAPP\_BUSINESS\_PHONE\_NUMBER>/settings**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/settings-api#Updating) endpoint, which can be used to enable or disable local storage.
  - Removed the `data_localization_region` parameter from the [**POST /<WHATSAPP\_BUSINESS\_PHONE\_NUMBER>/register**](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/register-api#Creating) endpoint.

* * *

October 1, 2024

_Cloud API, Pricing_

Updated [pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) in India, Saudi Arabia, the United Arab Emirates, and the United Kingdom.

* * *

September 25, 2024

_Cloud API_

Changed steps in the App Dashboard to make it easier to [become a Tech Provider](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/get-started-for-tech-providers).

* * *

September 24, 2024

Message Templates

_Cloud API_

Added [checkout button templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/checkout-button-templates) (only available to India businesses that use business phone numbers with India country calling codes).

* * *

September 16, 2024

#### New Flow JSON version - 5.1

We are introducing a new Flow JSON version which contains a new component and several enhancements.

#### [RichText component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#richtext)

You can use this component to render text with rich formatting options. The following markdown syntax is supported:

\- Heading and Subheading

\- Text formatting (italic, bold, strikethrough)

\- Basic lists

\- Links

\- Images

\- Tables

#### [TextBody and TextCaption](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components\#text) can use markdown

A new property "markdown" can be used with both components, which allows to use a subset of the RichText capabilities.

#### Flow termination message has a new look

SMBs are now able to view the responses received for Flows completion and download them in CSV format. Consumers will soon also be able to view the information submitted when completing the Flow.

In Flow JSON, [certain fields can now be marked as "sensitive"](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#additional-information-on-sensitive-fields) so that data for those fields is not visible as part of the response details displayed to the user.

#### Developer tooling improvements

We are making it easier to preview Flows and integrate into existing websites.

#### [Web preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi\#preview) now can be used in interactive mode and inside an iframe

The preview URL can be configured with new parameters to make it interactive and show a debug panel. It works with Flows with and without an endpoint.

It can also be embedded as an iframe, so it can be integrated into an existing website.

#### Flows data endpoint improvements

We have increased the payload limit of the Flows data endpoint to 10MB, allowing for the transmission of multiple images to screens using list ( [RadioButtonsGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#radio), [CheckboxGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#checkbox), [Dropdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#drop)) and [RichText](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#richtext) components.

* * *

September 11, 2024

Marketing Messages

_Cloud API_

- Added [single-product message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/spm-template-messages).
- Added [product card carousel templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages).

* * *

September 10, 2024

_Cloud API_

Changed media asset caching behavior from developer definable (via Cache-Control header) to a fixed time period of 10 minutes. You can still force us to fetch assets from your server instead of our cache, however. See [Media Caching](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#media-caching).

* * *

September 6, 2024

Multi-Partner Solutions

WhatsApp Business Account

_Cloud API_

- Added **Messages** [business asset access](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started#business-asset-access) for more granular control of WhatsApp Business Account access.
- Added ability to create [Multi-Partner Solutions via embeddable button](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solution-embedded-creation).

* * *

August 13, 2024

#### New Flow JSON version - 5.0

This release introduces a new Flow JSON version which contains several enhancements. This is the recommended version to use if you are creating a new Flow.

_Upgrading Flows to version 5.0 from 4.0: Version 5.0 introduces a backwards incompatible change:_

- All [DatePicker](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#dp) components now receive and set dates in “YYYY-MM-DD” format, which makes the values unrelated to time zones ( [more details](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#datepicker-from-v5)).

No additional changes are required to port a Flow from version 4.0 to 5.0, which will unlock your access to the following new functionality:

#### Images and colors are now available in Pickers

Added support for displaying images and colors in list components ( [RadioButtonsGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#radio), [CheckboxGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#checkbox), [Dropdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#drop)).

#### [Media upload components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload): Increased limit for the number of media files sent as part of the response message

It is now possible to have up to 10 media files sent as part of the response message, with the combined size of all files up to 100MB.

#### Developer tooling improvements

This release introduces a few improvements to help developers onboard and debug Flows with endpoint.

#### New health status endpoint for Flow Graph API

It is now possible to query flow health status using new health\_status field and get status of Flow health and other related entities like WABA, Business which are involved in message sending ( [more details](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#details)).

#### New templates and development guides

New refined templates are now available in Flows Builder with dedicated development guides and endpoint templates ready to use.

You can find them under the Flow creation screen on WhatsApp Manager, or following the links below:

[Pre-Approved Loan](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/pre-approved-loan)
[Health Insurance](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance)
[Personalised offer](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/personalised-offer)
[Purchased Intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent)

#### Improved error details for Flows with endpoint

More detailed errors when using an endpoint are displayed on draft mode on mobile, and on the Builder in WhatsApp Manager to help with debugging.

* * *

August 1, 2024

_Cloud API, Pricing_

Lowered utility conversation [pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates).

* * *

July 9, 2024

#### Endpoint health check debugger

- You can now check the status of the endpoint of your Flow with this new health check validator, which allows easy troubleshooting of any issues with encryption or health check requests.
- You can find it on the endpoint setup modal within the Flows Builder in WhatsApp Manager.

#### Actions debugger

- A new panel is added to the existing Flows Builder in WhatsApp Manager, which allows viewing the data exchanged between the Flow and the Flow’s endpoint and the data passed between screens when navigating.
- You can find it at the bottom of the editor within the Flows Builder in WhatsApp Manager.

* * *

June 25, 2024

Marketing Messages

_MM Lite API_

_Show MM Lite metrics on the Template Analytics API_

MM Lite metrics are now available from the Template Analytics API endpoint. See documentation for details.

* * *

June 11, 2024

#### New Flow JSON version - 4.0

We are introducing a new Flow JSON version which contains several enhancements (described in detail below). You can now create new Flows with this version to leverage the new functionality.

_Upgrading Flows to version 4.0 from 3.1:_ Version 4.0 introduces two minor backwards incompatible changes, which means you may need to make some tweaks after cloning an existing version 3.1 Flow. Specifically:

All `CheckboxGroup` and `RadioButtonsGroup` components now require a `label` property (previously optional)

The `name` property for all [input and selection components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components) cannot be empty. Previously values such as “”, “ “, “\\n”, “\\t”, “\\n” were accepted; with version 4.0 these are no longer valid.

No additional changes are required to port your version 3.1 Flow to version 4.0, which will unlock your access to the following new functionality:

#### \[Component\] Image and Document upload

New [`PhotoPicker` and `DocumentPicker` components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload). These components allow users to share images and documents, respectively, within a Flow, leveraging the existing and familiar WhatsApp UX.

#### \[Component\] Group components `label` improvements

The `CheckboxGroup` and `RadioButtonsGroup` components now support a higher character limit for the `label` property, and additionally support a new `description` property, which can be used to provide more information to users about the selection options.

#### \[Comoponents\] Conditional Component Rendering

You can now show/hide components, based on user input or Business data, without the need to trigger a `data_exchange` to your Flows Endpoint, by leveraging the `If` and `Switch` Components within the Flow JSON.

#### \[Flow JSON Capabilities\] Global Dynamic Data Access

You can now reference `Form` and dynamic data from any screen in the Flow JSON using [global accessor syntax](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#global-data). This means you no longer need to explicitly propagate data from screen-to-screen.

#### \[Flow JSON Capabilities\] Optional Form

The use of the `Form` component is now [optional](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#forms-and-form-properties). This means that you can access user-entered data without the need to wrap your components inside a `Form` component.

#### Developer Tooling Improvements

We are introducing several improvements to help developers onboard and use Flows.

#### \[Developer Tools\] Improved Flows Preview in the WhatsApp Manager Builder, and in Developer Docs

Better/snappier preview loading and saving performance.

Ability to simulate iOS and dark theme modes.

Mobile-like bottom sheet experience within the Flows Builder editor, which displays Flow JSON error(s).

#### \[Developer Tools\] Update Application linked to a Flow through the Flows API

Added an optional application ID parameter to the [Update Flow API request](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#update).

#### \[Developer Tools\] Send-Time validation of the screen name in "navigate" action

Added validation of the `screen` parameter in the [message payload at Flow message send time](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow) if the action is `navigate`: invalid screens (i.e. screens that are no defined in the Flow JSON, or screens which cannot act as a first screen) will be rejected, and an API error will be returned.

#### Improved Flows experience for users

We are releasing several improvements to the UX of Flows. These changes are not tied to a Flow JSON version; that is, they will apply to any Flows being actively sent.

#### Progress Indicator

We have introduced a new feature to visually inform users about how much progress is left to complete the Flow. This is applicable for any Flows with more than one screen.

#### Text Truncation improvements

Optimized the character limit strategy for [components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components) to maximize the amount of content displayed based on device resolution.

#### Stopping WhatsApp Flows Support on Android OS 5.x.x

As announced in [May](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/changelogs#may-2024-release), we have now stopped support for Flows on Android devices running OS 5.x.x and older. This means that Flow messages sent to users on such devices will not be delivered, and you will receive a [webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#fields) containing a “Message Undeliverable” error. For more details on this error, please refer to the [error codes documentation.](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes#error-codes)

* * *

June 1, 2024

Message Templates

_Cloud API_

- Added ability to set a [custom time-to-live](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#customizing-time-to-live) on utility templates.

_Business Management API_

- Added automatic category updates to correct templates that are miscategorized according to our guidelines.

* * *

May 1, 2024

#### Deprecating `data_channel_uri`

- v18.0 / Forward: New field `endpoint_uri` will be returned.

- v17.0 / Backwards: Old field `data_channel_uri` will be returned.


#### Stopping WhatsApp Flows Support on Android OS 5.x.x

- Starting June 11th, 2024, WhatsApp Flows will only be supported on Android OS 6.0 and newer versions. This means that businesses will no longer be able to send Flow messages to users with Android OS 5.x.x devices and will receive a [webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#fields) containing a “Message Undeliverable” error when trying to do so. For more details on error, please refer to the [error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes#error-codes).
- Additionally, starting from July 9th, 2024, users on Android OS 5.x.x devices will no longer be able to interact with any existing Flow messages.

* * *

April 10, 2024

Webhook Subscriptions

_Cloud API_

- Added [webook callback URL override on business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/override#set-phone-number-alternate-callback).

* * *

April 1, 2024

#### Support the Opt-in component in the Flows UI builder

- Extend the support of the [opt-in component](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted) in the Message Templates in Flows UI editor to allow users to add and modify an additional “Read More” screen.
- This feature enables you to display additional information (for example, terms and conditions) on a separate screen instead of cluttering the main Flow screen. This improves the user experience and simplifies the Flow creation process.

* * *

March 18, 2024

Conversational Automation

_Cloud API_

- Added the [Conversational Components API](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/conversational-components#using-the-api).

* * *

March 1, 2024

#### Flows template gallery

- Adds a [new screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted) for creating flow. The users can now interact with the template before using it for creating a flow.

#### Exposing “UpdatedAt” field

- New field “UpdatedAt” exposed for the [GraphAPI](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi) endpoints.
- The field is updated for every flow when name, status, flow json, etc. changes.
- The field is returned with the GraphAPI endpoint and used on the WA Manager -> Flows page.

#### BugFix- “form\_name” will be removed from business paylaod

- Bug fix for Android implementation where ‘form\_name’ was unintentionally included in payload. If businesses are using this, then they may need to modify server implementations for a more sustainable setup.

* * *

February 13, 2024

Phone Number Registration

_Cloud API_

- Changed business phone number [registration/deregistration](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration) attempt limits to 10 requests per business number in a 72 hour moving window (was a one-week moving window).

* * *

February 6, 2024

Marketing Messages

_Cloud API_, _On-Premises API_

- Added [per-user marketing template message limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits) to help deliver high-quality user experiences.

* * *

February 1, 2024

#### Details page

- Introduce a new details page that provides a clear overview of Flow endpoint performance, with data on availability, latency, requests, and errors.
- This page is available for published Flows with endpoint from the Flows Builder in WhatsApp Manager.

#### Monitoring API

- Introduce a new [Graph API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api) field in WA Flow object named “metric” which allows businesses to retrieve a set of endpoint related metrics.

#### Send flow via WhatsApp Manager

- Introduce a new feature in the Flows Builder that allows Flows to be sent directly via WhatsApp Manager. The functionality works only with phone numbers registered to Cloud API.

#### New flow template: appointment booking template

- Add a new flow JSON template “Book an Appointment” which can be used when creating a flow in Builder. The [flow template can be found here](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted).
- Add an endpoint example in NodeJS that works with the “Book an Appointment” flow JSON end to end. The endpoint code is available on [GitHub⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fnodejs%2Fbook-appointment&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) and [Glitch⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fglitch.com%2Fedit%2F%23!%2Fwhatsapp-flows-appointment&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA).
- Enhance the endpoint example on [GitHub⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fnodejs%2Fbasic&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) and [Glitch⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fglitch.com%2Fedit%2F%23!%2Fwhatsapp-flows-endpoint&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) to include app secret validation, endpoint error codes, script to create public/private keys, and other improvements.

* * *

January 26, 2024

Message Templates

_Cloud API_

- Changed Cloud API template message delivery retry time-to-live from 24 hours to 30 days. You can still [override this value](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates#time-to-live) for authentication templates.
- Changed [`biz_opaque_callback_data`](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) character maximum from 256 to 512.

* * *

January 18, 2024

Conversational Automation

_Cloud API_

- Added [Conversational Components](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/conversational-components).

* * *

January 1, 2024

#### Introduces support for Flow JSON version 3.1

- Adds optional property `success` for [terminal screens](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#screens) to indicate whether terminating on that screen results in a successful flow completion.

- Use the new `endpoint_uri` field instead of the deprecated `data_channel_uri`.


#### API changes

- Make parameter `name` optional for [Update Flow API request](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#update).

* * *

December 18, 2023

Messages

_Cloud API_

- Added [location request messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/location-request-messages).

* * *

December 12, 2023

_Business Management API_

- Added `cta_url_link_tracking_opted_out` field on WhatsApp Message Template node for [enabling/disabling button click tracking](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#disabling-button-click-analytics).
- [Template analytics](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics) now include button clicks in templates categorized as `UTILITY`.

* * *

December 1, 2023

Adds an [end-to-end example](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#implementing-endpoint-for-flows) for an endpoint server in Node.js that can be edited online on Glitch. The source code is also available on [GitHub⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fnodejs%2Fbasic&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA).

#### Introduces support for Flow JSON version 3.0

- Removes the `data_channel_uri` property from Flow JSON
- Introduces ability to specify Flow endpoint via [API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#update) or WhatsApp Manager.

#### WhatsApp Manager changes

- Adds additional filtering options (by ID and status) on the listing page of Flows
- Adds support for [deleting](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted#flows-builder) and deprecating Flows
- Adds the ability to clone Flows

#### Flows in message templates

- Adds support for attaching images when creating and attaching Forms in Message Templates
- Adds new custom form starter template when creating and attaching Forms in Message Templates

#### API changes

- Introduces new [webhook sent at the flow creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowswebhooks#statuschange).
- Deprecates the `data_channel_uri` field in the Get Flow API request and [replaces it with the `endpoint_uri` field](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#details).

* * *

November 20, 2023

Message Templates

_Business Management API_

- Added [console logging](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/error-signals#console-logging) to help with debugging one-tap and zero-tap authentication templates.

* * *

November 14, 2023

Webhook Subscriptions

_Cloud API_

- Added `health_status` field to various nodes for checking [messaging health status](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/health-status).
- Added [`biz_opaque_callback_data` field](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) to free-form messages for including arbitrary strings in [**messages** webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status).

_Embedded Signup_

Embedded Signup can now be used to [migrate customer business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-phone-numbers-among-solution-partners-via-embedded-signup) from one WhatsApp Business Account to another.

* * *

November 3, 2023

Message Templates

_Business Management API_

- [Carousel template](https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates/carousel-templates) creation now requires at least one button.

* * *

October 23, 2023

Message Templates

_Business Management API_, _Cloud API_, _On-Premises API_

- Added [zero-tap authentication messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/zero-tap-authentication-templates).

* * *

October 10, 2023

Messages

Phone Number Registration

_Cloud API_

- [WhatsApp Flows](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows) is now available.
- Added new `data_localization_region` field on [WhatsApp Business Phone Number > Register](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration) endpoint for enabling [local storage](https://developers.facebook.com/documentation/business-messaging/whatsapp/local-storage).
- Added new [click-to-action URL buttons](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#cta-url-buttons) for free-form interactive messages.

* * *

October 4, 2023

Message Templates

_Business Management API_, _Cloud API_, _On-Premises API_

- [Authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates) using the code expiration warning now use the `code_expiration_minutes` value (instead of a default of 10 minutes) to determine if the delivered template message should display an autofill button or copy code button.
- Autofill buttons displayed in a delivered template message will become disabled after the amount of time indicated by the template’s `code_expiration_minutes` value, if present (or after 10 minutes, if not present).

* * *

October 2, 2023

Message Templates

_Cloud API_

- Added new [limited time offer templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/limited-time-offer-templates) and new `limited_time_offer` template component.

* * *

October 1, 2023

Initial release of the WhatsApp Flows.

**Introduces support for Flow JSON version 2.1**

**Introduces support for Data Api version 3.0**

* * *

September 27, 2023

Webhook Subscriptions

_Cloud API_

- Added `ctwa_clid` property to `referral` object in [messages webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages). Indicates the click ID generated when the user taps an ad that clicks to WhatsApp in order to send the message.

* * *

September 18, 2023

Message Templates

_Cloud API_, _On-Premises API_

- Legacy authentication templates (authentication templates without [one-time password buttons](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates)) can continue to be sent, edited, and appealed until April 1, 204 (extended from October 2, 2023).

* * *

September 12, 2023

Phone Number Management

WhatsApp Business Account

Phone Numbers

_Business Management API_

- GET request responses on [authentication templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates) now include `add_security_recommendation` and `code_expiration_minutes` template components in `component` value.
- Added new [WhatsApp Business Account Access](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started#whatsapp-business-account-control) levels for more granular control.
- GET requests on [WhatsApp Business Account > Phone Numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/phone-number-management-api) and [WhatsApp Business Account > Message Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api) now return error code `200` if the user identified by token has not been granted appropriate [WhatsApp Business Account Access](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started#whatsapp-business-account-control).
- Added [Template Migration](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-migration).

_Cloud API_

- Added `throughput` and `platform_type` fields to [WhatsApp Business Phone Numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api).
- Added [Carousel Templates](https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates/carousel-templates).

_Cloud API_, _On-Premises API_

- [Migrating business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/migrating-from-onprem-to-cloud) that have multiconnect running 2 or more shards from On-Premises API to Cloud API automatically upgrades the numbers to higher Cloud API throughput.

* * *

August 28, 2023

_Embedded Signup_

Added a new boolean field, [override\_default\_response\_type](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#launch-method-and-callback-registration). When set to `true`, any response types passed in `response_type` will take precedence over the default types.

* * *

August 15, 2023

_Business Management API_

- Added [`template_analytics`](https://developers.facebook.com/documentation/business-messaging/whatsapp/analytics#template-analytics) (in beta).

* * *

August 9, 2023

_Embedded Signup_

Added [granular business tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) that exist at the client business level as an opt-in feature to help partners improve account security. In addition, we have updated the creation screens for [Pre Filled Data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data).

* * *

August 8, 2023

Pre-Verified Phone Numbers

Phone Number Registration

Pre-Verified Phone Number Sharing

_Cloud API_

- Added Cloud API localized storage status to [WhatsApp Business API Status⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fmetastatus.com%2Fwhatsapp-business-api&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA) page.

_Business Management API_

- Added [copy code button](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components#copy-code-buttons) component for use with [coupon code templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/coupon-templates).
- Increased template [button component](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components#buttons) total limit to 10, quick reply buttons can now be mixed with other button types, and URL button limit increased to 2.
- Added [template bulk management](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates#bulk-management).
- Added [template previews](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates#template-previews) for previewing template text in multiple languages.

_Embedded Signup_

- Added ability to [bypass phone number selection](https://developers.facebook.com/docs/whatsapp/embedded-signup/custom-flows/bypass-phone-selection) in Embedded Signup.
- Added [business phone number programmatic/bulk registration](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/registering-phone-numbers).
- Added [pre-verified business phone numbers bulk registration](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-verified-numbers#registering-pre-verified-numbers-programmatically).
- Added [pre-verified business phone number sharing](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-verified-numbers#sharing-and-unsharing-pre-verified-numbers).

* * *

August 2, 2023

Pre-Verified Phone Numbers

_Business Management API_

[Pre-verified business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-verified-numbers) now have a `VERIFIED` status of 28 days (up from 14).

* * *

July 11, 2023

_Cloud API_

- Scheduling and performing an upgrade to a business phone number’s [throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) no longer requires a live call.
- You can now specify an upgrade time when submitting a Direct Support ticket to request an upgrade to a business phone number’s throughput.
- Downtime for business phone numbers undergoing a throughput upgrade reduced to 5 minutes or less.

* * *

July 7, 2023

Message Templates

_Business Management API_

[Authentication template](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/authentication-templates) copy code button text and autofill button text are now optional upon creation.

* * *

July 6, 2023

_Embedded Signup_

We are [requiring Solution Partners to request the whatsapp\_business\_messaging permission](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#meta-app) to use the API calls on the Cloud API, hosted by Meta. There is now a [permissions acknowledgement screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#permissions-review-screen) businesses must go through in order to complete Embedded Signup.

* * *

June 13, 2023

Messages

Message Templates

_Cloud API_

Added latency to the [WhatsApp Business API Status Page⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fmetastatus.com%2Fwhatsapp-business-api&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA).

_Business Management API_

Added Business Management API [error code `2494100`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) that indicates a business phone number is temporarily in maintenance mode.

_Cloud API_

- Added [identity change check](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) feature.
- Added [catalog messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products#catalog-messages).
- Added [catalog templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-template-messages).

* * *

May 26, 2023

Message Templates

_Cloud API_

Added [error signals](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/error-signals) that can help debug authentication templates with one-time password autofill buttons.

* * *

May 23, 2023

Message Templates

_Cloud API_

- Attempting to send a paused template in a template message using v17 or later now returns [error code `132015`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes#other-errors) instead of `132001`.
- Attempting to send a disabled template in a template message using v17 or later now returns [error code `132016`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes#other-errors) instead of `132001`.

_On-Premises API_

- Attempting to send a paused template in a template message now returns [error code `2061`](https://developers.facebook.com/docs/whatsapp/on-premises/errors).
- Attempting to send a disabled template in a template message now returns [error code `2062`](https://developers.facebook.com/docs/whatsapp/on-premises/errors).

* * *

May 9, 2023

Messages

Message Templates

_Business Management API_

Added [multi-product message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/mpm-template-messages).

_Cloud API_

- Added [Stripe payments](https://developers.facebook.com/docs/whatsapp/cloud-api/payments-api/payments-sg) (Singapore only).
- Added [address messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#address-messages) for requesting customer addresses (Singapore and India only).
- Added [1,000 messages per second](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform#how-to-request-1-000-mps) throughput.

_On-Premises API_

- Added [Stripe payments](https://developers.facebook.com/docs/whatsapp/on-premises/payments-api/payments-sg) (Singapore only).
- Added [address messages](https://developers.facebook.com/docs/whatsapp/api/messages/address-messages) for requesting customer addresses (Singapore and India only).

* * *

May 1, 2023

Webhook Subscriptions

Message Templates

_Business Management API_

- Added new webhooks notifying you of denials of messaging limit increases to the [`account_alerts` webhooks field](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#account-alerts).
- All templates must now be categorized as `AUTHENTICATION`, `MARKETING`, or `UTILITY`.

* * *

April 26, 2023

Message Templates

_Business Management API_

Added `hsm_id` field to DELETE [WhatsApp Business Account > Message Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#Deleting) endpoint. If included, deletes a single template that matches the supplied ID (instead of deleting all templates that match the supplied name).

* * *

April 18, 2023

Phone Numbers

_Cloud API_

Added `last_onboarded_time` to [WhatsApp Business Phone Number](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) node. Indicates when a user created a business phone number on their WhatsApp Business Account by completing the Embedded Signup flow.

* * *

April 17, 2023

Phone Numbers

_Business Management API_

Added `last_onboarded_time` field to the [GET /<WHATSAPP\_BUSINESS\_PHONE\_NUMBER\_ID>](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api#Reading) and [GET <WABA\_ID>/phone\_numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/phone-number-management-api#Reading) endpoints to enable sorting results by when a user last onboarded the [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) flow. If this parameter is not specified, the results are sorted in descending order.

* * *

April 11, 2023

Pre-Verified Phone Numbers

_Cloud API_

Added [WhatsApp Business Phone Number > Business Compliance Info](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account-to-number-current-status/business_compliance_info) endpoint for adding/updating a business phone number’s India-based compliance information.

_Embedded Signup_

- Added the following endpoints to support [pre-verified business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-verified-numbers) for [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) users:

  - [WhatsApp Business Pre-Verified Phone Number](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/business/whatsapp-business-pre-verified-phone-numbers-api)
  - [WhatsApp Business Pre-Verified Phone Number > Request Code](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-pre-verified-phone-number/request-verification-code-api)
  - [WhatsApp Business Pre-Verified Phone Number > Verify Code](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-pre-verified-phone-number/verify-code-api)
  - [Business > Add Phone Numbers](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/add_phone_numbers)
- In Version 2 of the Embedded Signup Flow, you can now [retrieve both the phone number and WABA ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#step-5--optional---get-selected-phone-number-id-and-waba-id-at-the-end-of-the-flow) you selected by specifying the sessionInfoVersion inside the extras object at the end of the flow.

* * *

April 4, 2023

Message Templates

_Business Management AI_, _Cloud API_, _On-Premises API_

- The first template category migration is complete.
- Category validation is now part of the template review process for [newly created templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#create-message-templates). Applies to version v16.0+.
- API responses to [template creation or editing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview) requests now include template status and template category. Applies to all API versions.
- Added `allow_category_change` parameter to [POST WhatsApp Business Account > Message Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#post-version-waba-id-message-templates) endpoint.
- Added `INCORRECT_CATEGORY` as a new rejection `reason` value for [template status webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview).
- Templates that rely on variables now require sample values upon [creation or editing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview). Applies to all versions.
- Added `previous_category` field to [WhatsApp Message Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api).
- Business-initiated conversations are no longer eligible for free tier conversations. If your WhatsApp Business Account relies on the services of a Solution Partner or a Meta partner, you are exempt from these changes until June 1, 2023.

* * *

March 17, 2023

Webhook Subscriptions

Message Templates

_Business Management API_

- Added a new `template_category_update` [webhook subscription field](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#available-subscription-fields). If subscribed to this field, anytime a template’s category changes you will receive a webhook indicating the template’s previous and new category.
- API responses to [template creation and editing requests](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview) now include the template’s status and category.

* * *

March 14, 2023

Messages

Message Templates

_Cloud API_

You can now share location information with users by adding a [Location Header](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components#location-headers) in your template.

_On-Premises API_

Conversely, users can now share their location information with businesses via [Location Request Messages](https://developers.facebook.com/docs/whatsapp/guides/interactive-messages#location-request-messages).

* * *

March 1, 2023

_Cloud API_, _On-Premises API_

Migrating an India-based business phone number from On-Premises API to Cloud API no longer deletes its [online selling compliance data⁠](https://www.facebook.com/business/help/1104628230079278), so you no longer have to manually repopulate this data after migration.

* * *

February 15, 2023

Message Templates

_Business Management API_

Added a new [template comparison](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-comparison) endpoint that allows you to compare template send counts and block ratios.

* * *

February 3, 2023

_Cloud API_, _On-Premises API_

Added a new [WhatsApp Business Phone Number > Commerce Settings](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/phone-number-api) endpoint to enable/disable the shopping cart and product catalog on individual business phone numbers. See [Set Commerce Settings](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/set-commerce-settings) for Cloud API and [Set Commerce Settings](https://developers.facebook.com/docs/whatsapp/on-premises/guides/commerce-guides) for On-Premises API for usage instructions and to learn how these settings can help you sell products and services.

* * *

February 2, 2023

Webhook Subscriptions

Message Templates

_Business Management API_, _Cloud API_

Graph API version 16 is now available. Changes to message template categories, API error responses, and webhooks have been introduced as part of this version.

_Cloud API_

- Templates [created or edited](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview) using v16.0 must now be categorized using one of the following categories; all other categories are no longer supported. Applies to Cloud API v16.0+. Will apply to all versions May 1, 2023. This change has been introduced to support our June 1, 2023 switch to a new conversation-based pricing model.

  - `AUTHENTICATION`
  - `MARKETING`
  - `UTILITY`
- Error subcodes, which are rarely used and should not be relied upon, will no longer be included in v16.0+ error responses. Use `code` and `details` instead.
- Error code 100 (`"code":100`) had multiple unique titles which indicated the nature of a given 100 error. All code 100 errors will now use `Invalid parameter` as their title. Old titles that described the nature of a given code 100 error have been moved to the `details` property. This change is also now reflected in webhooks payloads that describe a code 100 error response.

_Cloud API Webhooks_

- The `errors` object in webhooks triggered by v16.0+ request errors now include `message` and `error_data.details` properties, and `title` values have changed for multiple error codes. Now, `errors` objects have the following structure and data:

```
[\
  {\
    "code": <CODE>,\
    "title" : "<TITLE>",\
    "message": "<MESSAGE>",\
    "error_data": {\
      "details": "<DETAILS>"\
    }\
  },\
  ...\
]
```

- The `title` property value has been updated for the following error codes. Their old values now appear in `error_data.details`.

  - `130470` new title is now `Re-engagement message`
  - `130429` new title is now `Rate limit hit`
  - `131045` new title is now `Incorrect certificate`
  - `131031` new title is now `Business Account locked`
  - `131053` new title is now `Media upload error`
  - `131027` new title is now `Something went wrong`
  - `131042` new title is now `Business eligibility payment issue`
  - `131026` new title is now `Message Undeliverable`
  - `131000` new title is now `Something went wrong`
- The `message` property value is the same as the `title` property value, which indicates the error code’s title.
This property maps to the `message` property in [API error response payloads](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes).
- The `error_data.details` property now includes error code titles from the error codes listed above and describes the underlying cause of the error. This value maps to the `details` property in API error response payloads.

These changes are reflected in the following `errors` properties in error-related webhooks:

- `entry.changes.value.errors`
- `entry.changes.value.messages.errors`
- `entry.changes.value.statuses.errors`

* * *

January 30, 2023

_Cloud API_

Unverified businesses can now initiate up to 250 conversations in a rolling 24-hour period.

* * *

January 10, 2023

_Embedded Signup_

We have started rolling out the [new embedded signup UI](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation).

* * *

December 13, 2022

Phone Numbers

_Cloud API_

Added new optional `phone_number_id` field to the [Media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media) endpoint. If you include this parameter and a business phone number ID, the operation will only be processed if the phone number ID matches the ID of the phone number upon which the media was uploaded.

* * *

December 8, 2022

Messages

Webhook Subscriptions

_Cloud API_

- Cloud API [HTTP media caching](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#media-http-caching) is out of beta and available to everyone.
- Cloud API will now reattempt to deliver failed webhooks notifications for up to 7 days instead of up to 30 days. See [Webhooks Delivery Failure](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#webhook-delivery-failure).

* * *

November 23, 2022

Webhook Subscriptions

_Business Management API_

Added a new [`template_performance_metrics`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#template_performance_metrics) field. Notifies you weekly of all template performance metrics, including messages sent count, messages opened count, and top reasons for blocks.

* * *

November 22, 2022

Webhook Subscriptions

WhatsApp Business Account

Phone Numbers

_Cloud API, Business Management API, Webhooks_

**Webhooks**

New [`account_alerts`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#account_alerts) field:

- Added a new [`account_alerts`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#account_alerts) field. Notifies you of Business, WhatsApp Business Account, and business phone number alerts.

New [`account_update`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#account_update) field values:

- Added a new [`account_update.events`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#account_update) value: `ACCOUNT_DELETED`. Indicates that a phone number has been de-registered or deleted from a WhatsApp Business Account.
- Added a new [`message_template_status_update.events`](https://developers.facebook.com/docs/graph-api/webhooks/reference/whatsapp-business-account#message_template_status_update) value: `PENDING_DELETION`. Indicates a message template has been marked for deletion.

Sample Webhooks notifications that are sent when these new events are triggered:

- `ACCOUNT_DELETED` : [WhatsApp Business Account Deleted](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#WABA-deleted)
- `PENDING_DELETION` : [Template Message Pending Deletion](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#template-msg-pending-delete)

**New WhatsApp Business Account endpoint fields**

Added the following [WhatsApp Business Account](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api) node fields:

- `country` (applies to `v15.0+`)
- `ownership_type` (applies to `v15.0+`)
- `business_verification_status` (applies to all versions)

**New Business portfolio endpoint filters**

Added the following filter options to the [Business Client Whatsapp Business Accounts](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/client_whatsapp_business_accounts) endpoint:

- Filter by WhatsApp Business Account `creation_time` field using `GREATER_THAN`, `LESS_THAN`, or `IN_RANGE` operators.
- Filter by WhatsApp Business Account `ownership_type` using `EQUAL` or `IN` operators.

Added the following filter options to the [Business Owned WhatsApp Business Accounts](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/business/owned_whatsapp_business_accounts) endpoint:

- Filter by WhatsApp Business Account `creation_time` using `GREATER_THAN`, `LESS_THAN`, or `IN_RANGE` operators.
- Filter by WhatsApp Business Account `ownership_type` using `EQUAL` or `IN` operators.
- Filter by WhatsApp Business Account `country` using `EQUAL` or `IN` operators.

Applies to v15.0 and newer.

**New business phone number node fields**

Added the following [WhatsApp Business Phone Number](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) node fields:

- `is_official_business_account`
- `messaging_limit_tier`

In addition, you can filter [WhatsApp Business Account Phone Numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/phone-number-management-api) endpoint by `is_official_business_account`.

Applies to v15.0 and newer.

* * *

November 3, 2022

Messages

_Cloud API_

**Messages Per Second**

Cloud API now supports up to 500 (up from 350) messages per second (mps) of combined text and media messages, by request. See [Throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) for details.

If you already have 350 mps it will be increased to 500 mps automatically. If you already requested 350 mps but the process has not been completed, you will receive 500 mps upon completion.

**Media HTTP Caching**

We are now beta testing Cloud API media HTTP caching. If you are a Solution Partner, see [Media HTTP Caching](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#media-http-caching) to learn how to use headers in your server responses that instruct us to cache your media assets for reuse with future messages.

**Document Captions**

Cloud API now supports captions on documents sent to and received from customers. See **Media Object** in the [Media](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) reference.

* * *

October 25, 2022

Message Templates

_Business Management API_

**Message Template Limit Increased**

WhatsApp Business Accounts can now have up to 6,000 message templates if their parent business has been [verified⁠](https://www.facebook.com/business/help/1095661473946872) and at least one of the parent business’s WhatsApp Business Accounts has a business phone number with an approved [display name⁠](https://www.facebook.com/business/help/338047025165344).

As part of this change, translated versions of a message template now count against a WhatsApp Business Account’s template limit.

* * *

October 20, 2022

_Cloud API_

Businesses in India can now use a credit card to pay for messages sent using the platform. See [Add a Credit Card to Your WhatsApp Business Platform Account⁠](https://www.facebook.com/business/help/488291839463771).

* * *

October 12, 2022

Phone Numbers

_Business Management API_

You can now migrate a business phone number to and from Cloud API WhatsApp Business Accounts. See [Migrate Phone Number to a Different WABA](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-phone-numbers-among-solution-partners-via-embedded-signup#preparing-the-destination-waba).

* * *

October 11, 2022

_On-Premises API_

**v2.43**

- Starting in `v2.43`, there will be changes to the behavior of the [`contacts` endpoint](https://developers.facebook.com/docs/whatsapp/on-premises/reference/contacts)
- [Responses for `status` will change](https://developers.facebook.com/docs/whatsapp/on-premises/reference/contacts#returned-fields). Regardless of whether a user has WhatsApp, it will always return `valid` for `status` in the response and a `wa_id`. There is no guarantee that the returned wa\_id will be valid. These changes are applicable for both direct responses, as well as webhook responses for non-blocking calls
- Ensure your code avoids relying on `status` and `wa_id` returned in the `contacts` node. In addition, [sending a message](https://developers.facebook.com/docs/whatsapp/on-premises/reference/messages) on `v2.39.1` or higher can be completed without calling the `contacts` node
- Ensure your code handles a potential `1013` **User is not valid** error when trying to send a template message, which will be returned if you attempt to send the template message to a phone number without a WhatsApp account
- For non template messages, sending a message to a phone number without a WhatsApp account will return a `470` error

**v2.45, January 10, 2023**

- Starting in `v2.45`, the [optional `cert` parameter](https://developers.facebook.com/docs/whatsapp/multiconnect_mc#parameters) in the `shards` node will become mandatory for all requests. Please update your integration to always include a valid `cert` when calling the `shards` node
- Starting in `v2.41.2`, businesses can use the [`application` node](https://developers.facebook.com/docs/whatsapp/on-premises/reference/settings/app) to filter out sent message statuses they are not interested in through the `message` object within the `webhooks` object. In `v2.45`, `sent_status` will be deprecated, so update your integration to use the [`webhooks` object in the `application` node](https://developers.facebook.com/docs/whatsapp/on-premises/reference/settings/app#webhooks) for all webhook controls
- As of `v2.39.1`, `recipient_id` is available in both the [`statuses` object](https://developers.facebook.com/docs/whatsapp/on-premises/webhooks/outbound#status--message-sent) and in the `message` object. In `v2.45`, `recipient_id` will be removed in the [`statuses` object](https://developers.facebook.com/docs/whatsapp/on-premises/webhooks/outbound#status--message-sent), so update your integration to use `recipient_id` under the `message` object

* * *

October 6, 2022

Webhook Subscriptions

Message Templates

_Cloud API_

- You can now use different callback URLs for each of your WhatsApp Business Accounts without having to create a unique app for each WhatsApp Business Account. See [Overriding the Callback URL](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-webhooks#overriding-the-callback-url) for details.
- All Cloud API endpoints now support version 15 calls.
- Text parameters (`components.parameters.text`) for message templates that only use a body component (`components.type:body`) can now total up to 32,768 characters. See [Parameters object](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api).
- Cloud API now supports up to 350 (up from 250) messages per second (mps) of combined text and media messages, by request. See [Throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput) for details. If you already have 250 mps it will be increased to 350 mps automatically. If you already requested 250 mps but the process has not been completed, you will receive 350 mps upon completion.

_Embedded Signup_

[Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) now supports mobile web browsers. The user interface will automatically optimize for a mobile experience when it detects that the viewer is using a mobile web browser.

* * *

September 30, 2022

_Embedded Signup_

Businesses that have been onboarded by a Solution Partner through the [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) or “On Behalf Of” process can now initiate up to 250 conversations with unique customers in a rolling 24-hour period, immediately.

* * *

September 22, 2022

Messages

WhatsApp Business Profile

_Cloud API_

- Reactions are now supported. See [Send Messages - Reaction Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#reaction-messages) to learn how to send and receive reactions and [Payload Examples - Reaction Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#reaction-messages) for webhook payload notification examples.
- The `about` field on business profiles is now supported. See [Business Profiles](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/business-profiles) for details.

* * *

September 19, 2022

_On-Premises API_

**v2.41.3**

The `v2.41.3` version of our Business API client added a new table index on `message_receipt_log` that could benefit partners with high throughput needs. For instance, this improvement allows partners to send more than 200 messages/second.

* * *

September 7, 2022

_Cloud API_

Latest documentation for requesting migration from 80 messages per second to 250 messages per second of combined sending and receiving of text and media messages is now available. See [Throughput](https://developers.facebook.com/documentation/business-messaging/whatsapp/throughput).

* * *

August 25, 2022

Messages

_Cloud API_

- You can now include animated stickers in outbound, business-initiated messages and receive [message webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages) describing those messages the same way you would if you were sending a non-animated sticker. Refer to the [Message](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) object’s `sticker` property and for animated sticker asset requirements.
- You can now include products and services in messages sent to customers, and customers can add them to shopping carts without having to leave the chat thread. Refer to the [Share Products](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/share-products) guide to learn how to send Single and Multi-Product messages to customers.

* * *

July 21, 2022

Messages

_Cloud API_

- Businesses can now reply to any message in a conversation thread. Replies will include a contextual bubble referencing the replied-to message. Refer to the [Send Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#replies) guide to learn how to reply to a message.
- Cloud API now supports up to 250 messages per second of combined sending and receiving (inclusive of text and media messages), by request. If you are an enterprise partner you can open a [Direct Support⁠](https://business.facebook.com/direct-support) ticket to request 250 MPS throughput by selecting Question Topic: “Cloud API Issues”, Request Type: “Request to migrate to 250 MPS throughput” and filling out the required information.

* * *

June 27, 2022

Webhook Subscriptions

Message Templates

_On-Premises API_

**Best practices for a seamless upgrade to v2.41.2**

In v2.41.2, we are introducing DB schema changes to improve the performance of the system. As a result, upgrades from v2.37.2 and v2.39.x for set ups with large databases which have millions of message and contact entries will take longer than usual.

Generally, perform upgrades during off-peak hours and upgrade lower-throughput setups first.

For large databases, follow these steps:

- Run garbage collection via the [/services/message/gc](https://developers.facebook.com/docs/whatsapp/on-premises/reference/services) endpoint before your upgrade, and ensure it completes successfully
- Please use the [dbupgrade tool](https://developers.facebook.com/docs/whatsapp/on-premises/get-started/installation/dev-multiconnect#for-mysql-database-users-upgrading-to-v2-23-x-and-above) to upgrade the DB schemas prior to the version upgrade.

Once done, you will be able to upgrade API versions with minimal down time. It is strongly recommended to bring the API client down before using the dbupgrade tool.

Ensure the dbupgrade tool completes successfully (exit code 0), and avoid or limit API requests while the upgrade is taking place.

We recommend increasing the query timeout on your database servers to one hour, until the upgrade completes successfully.

**v2.41.2 features and updates**

- Improvements to the latency of the bulk [/contacts](https://developers.facebook.com/docs/whatsapp/on-premises/reference/contacts) endpoint requests and resolution of deadlock issues.
- Improvements to the performance and reliability of the [garbage collection process](https://developers.facebook.com/docs/whatsapp/on-premises/reference/services).
- Businesses now have the ability to enable/disable `delivered` and `read` webhook notifications which gives them greater control over webhook notifications for messages. This can be achieved through the [settings/applications](https://developers.facebook.com/docs/whatsapp/on-premises/reference/settings/app) endpoint.
- `namespace` field is optional for the [template object](https://developers.facebook.com/docs/whatsapp/on-premises/reference/messages#template-object).
- More robust handling of media download errors so businesses should experience less issues downloading media sent by customers.
- Additional reliability and bug fixes within the send message and registration workflows.

* * *

May 19, 2022

Message Templates

_Cloud API_

Starting today, the WhatsApp Business Cloud API is open to all developers building products or services for themselves or their organizations. To get started, [see our guide](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started). If you are interested in offering API access to your customers, please [join our waitlist⁠](https://l.facebook.com/l.php?u=http%3A%2F%2Fbusiness.whatsapp.com%2Flearn-more&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA).

_Business Management API_

The following values for the `category` parameter for the `/WHATSAPP-BUSINESS-ACCOUNT-ID/message_template` endpoint have been deprecated for `v14.0` and later:

- `ACCOUNT_UPDATE`
- `ALERT_UPDATE`
- `APPOINTMENT_UPDATE`
- `AUTO_REPLY`

- `ISSUE_RESOLUTION`
- `PAYMENT_UPDATE`
- `PERSONAL_FINANCE_UPDATE`
- `RESERVATION_UPDATE`

- `SHIPPING_UPDATE`
- `TICKET_UPDATE`
- `TRANSPORTATION_UPDATE`

The following values have been added:

- `TRANSACTIONAL`
- `MARKETING`

* * *

May 10, 2022

_On-Premises API_

**v2.39.4**

This client version contains all features and fixes shipped with `v2.39.1`. Additionally, this release:

- Fixes a bug that prevented video messages from being sent under certain circumstances. _This fix was also included in `v2.39.2`._
- Fixes a bug that prevented businesses from sending messages to a customer, if the customer was the first to initiate an interaction between the two parties on WhatsApp, and that initiation happened more than 7 days ago. This fix was also included in `v2.39.3`.
- Fixes a bug that prevented businesses from receiving disappearing messages from customers. After `v2.39.4` is installed, businesses will get notified they received a disappearing message by a webhooks notification with type set to `"ephemeral"`. Businesses will not be able to see the message’s content.

When we launched `v2.39.3`, the disappearing messages issue was handled by WhatsApp automatically disabling these messages in the chat thread with the client. For `v2.39.4`, we will not do that. With this version, businesses that receive disappearing messages must ask the customer to disable disappearing messages and resend their latest message.

* * *

May 4, 2022

_On-Premises API_

**v2.3.8**

AWS Service Templates and Template URLs:

- Enterprise: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent.yml?versionId=0pACuWHFUL7U1RjxGcTkAsza7rj.\_5tK](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent.yml%3FversionId%3D0pACuWHFUL7U1RjxGcTkAsza7rj._5tK&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- DB: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_db.yml?versionId=4BtYzof0\_z0yl7Pbat9mln8Xj5CYS07Z](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_db.yml%3FversionId%3D4BtYzof0_z0yl7Pbat9mln8Xj5CYS07Z&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Lambda: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_lambda.yml?versionId=o1JUcpuOHKfTU\_hRExFxhib5YCeXeZx.](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_lambda.yml%3FversionId%3Do1JUcpuOHKfTU_hRExFxhib5YCeXeZx.&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Network: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_net.yml?versionId=\_D2yaFcS1zEqRLf23t2Wesnh3M.Qw1UF](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_net.yml%3FversionId%3D_D2yaFcS1zEqRLf23t2Wesnh3M.Qw1UF&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Monitoring: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_monitoring.yml?versionId=H534ejFNiHnMpWyy1ERh3kr9TvM5VtyS](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_monitoring.yml%3FversionId%3DH534ejFNiHnMpWyy1ERh3kr9TvM5VtyS&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)

Changelog:

- Updating AMIs for CentOS 7 machines

* * *

May 3, 2022

_Cloud API_

- Fixed an issue related to disappearing messages from users.
- Better determination of thumbnail quality for media messages.

* * *

April 26, 2022

_On-Premises API_

**v2.3.7**

AWS Service Templates and Template URLs

- Enterprise: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent.yml?versionId=bNECfwPYZZNGlhzkfCyheoQugydIiui4](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent.yml%3FversionId%3DbNECfwPYZZNGlhzkfCyheoQugydIiui4&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- DB: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_db.yml?versionId=RRa0vGtuodHnWNyww8uLyZUAWFOfQ7hN](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_db.yml%3FversionId%3DRRa0vGtuodHnWNyww8uLyZUAWFOfQ7hN&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Lambda: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_lambda.yml?versionId=Sp2BO2LgxkVWH2XTxZ6pgOx3yf1xEqUQ](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_lambda.yml%3FversionId%3DSp2BO2LgxkVWH2XTxZ6pgOx3yf1xEqUQ&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Network: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_net.yml?versionId=uNubDzGLs1WddCGB0EgEa6OMSF1vw4Mn](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_net.yml%3FversionId%3DuNubDzGLs1WddCGB0EgEa6OMSF1vw4Mn&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)
- Monitoring: [https://wa-biz-cfn.s3-us-west-2.amazonaws.com/wa\_ent\_monitoring.yml?versionId=HyC5PA5IZy9d.CFDkNTGDBEyxSHf5gHI](https://l.facebook.com/l.php?u=https%3A%2F%2Fwa-biz-cfn.s3-us-west-2.amazonaws.com%2Fwa_ent_monitoring.yml%3FversionId%3DHyC5PA5IZy9d.CFDkNTGDBEyxSHf5gHI&h=AUCPKV68BDHid1iHKyfl9CUPcqOPuykRfRhNohW8igBgxAN0jc2VL-vCi9W6jWTF4q63evUjFeI7-WRYJyh3Tcg2WtIMELSM6-Bhg2R7tDVGhnEuPoKEnZ7tiKxstlSBdaXFSj5UXPBMBA)

Changelog:

- Moved from using pip to pip3 to install AWS bootstrap scripts.
- Fixed an issue with awscli installation.

* * *

April 14, 2022

_Embedded Signup_

We’re making it easier for businesses and partners to scale on the WhatsApp Business Platform with an improved onboarding experience. Starting May 2, 2022, businesses will be able to message customers immediately after signup and only need to complete Business Verification when they’re ready to scale business-initiated conversations or request to become an Official Business Account.

The changes mean that onboarded businesses will be able to:

- Respond to unlimited customer-initiated conversations.
- Send business-initiated conversations to 50 unique customers in a rolling 24-hour period.

These are the changes being implemented on May 2, 2022:

- WhatsApp Account checks and display name review will no longer be a requirement to get started on the platform. After signup, a compliance check with the WhatsApp Platform Policy Checks will be auto-triggered and will be performed in the background.
- Display name review will be initiated after Business Verification is completed. Businesses should still follow the display name best practice guidelines when adding a new phone number. For more information, see Display Names.
- Business Verification only needs to be completed when businesses are ready to scale business-initiated conversations or request to become an Official Business Account (OBA). For more information, see how to increase limits.
- Since businesses get access to sending messages after sign up, the Unverified Trial Experience will be deprecated.
- Businesses will be able to see the messaging limits in the Overview Dashboard in WhatsApp Manager -after completing the signup process.

The changes listed above have no impact on pricing. See pricing for more details.

* * *

April 5, 2022

Phone Number Verification

Messages

Webhook Subscriptions

Phone Number Registration

_Cloud API_

Starting today, the Cloud API is generally available to all existing Solution Partners and direct clients. Additionally, we’re releasing the following features for Cloud API developers:

- **Messages with Stickers**: Send media messages containing third-party static stickers. See the following documentation for more details: [Reference, Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) and [Reference, Media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media). We support inbound both and outbound stickers. For outbound, we only support static third-party stickers. For inbound, we support all types of stickers.
- **Deregister Phone Number API**: Make `POST` calls to `PHONE_NUMBER_ID/deregister` in order to remove a phone number from the WhatsApp Business API. See [Registration](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration#deregister-phone) for information.
- **New Phone Verification Option**: Verify your business phone number via Graph API calls. See [Phone Numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#verify) for information.
- **New Referral Webhooks**: Receive Webhooks notifications when a user clicks on an ad that clicks to WhatsApp and sends a message to the business. See [Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#received-message-triggered-by-click-to-whatsapp-ads) for information. Be aware that the Cloud API’s webhooks `referral` object is different from the On-Premises API’s `referral` object.

Additionally, we are announcing that App Review is no longer required for first-party developers using the Cloud API. All developers are subject to the [WhatsApp Business Platform messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits#messaging).

* * *

March 26, 2022

_On-Premises API_

**v2.37.2**

This version contains the same features as [`v2.37.1`](https://developers.facebook.com/docs/whatsapp/changelog/archive#wa237), but there’s a different expiration date. `v2.37.2` expires on Sep 22, 2022.

Known Issues:

Some Kubernetes developers may see `CrashLoopBackOff` for their webapp container and their container may fail to start. To fix that, add following line in the Kubernetes deployment `YML` file under webapp configuration:

```
command: ["/opt/whatsapp/bin/wait_on_mysql.sh", "/opt/whatsapp/bin/launch_within_docker.sh"]
```

* * *

March 25, 2022

Webhook Subscriptions

_On-Premises API_

**v2.39.3**

The `v2.39.3` version of our Business API client is available for developers today. The new client includes two fixes and additional logs to support debugging. The two fixes are:

- Fixed a bug that prevented businesses from sending messages to a customer, if the customer was the first to initiate an interaction between the two parties on WhatsApp, and that initiation happened more than 7 days ago.
- Fixed a bug that prevented businesses from receiving disappearing messages from customers. After v2.39.3 is installed, businesses will get notified they received a disappearing message by a webhooks notification. On their end, customers will see a warning saying that the disappearing messages mode has been turned off.

* * *

March 15, 2022

Messages

Webhook Subscriptions

_Cloud API_

**List Messages and Reply Buttons**

Starting today, Cloud API beta users can start sending and list and reply button messages. See the following documentation for more details:

- [Reference, Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)
- Webhooks: [List Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#list-messages) and [Reply Button](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#reply-button)
- [Webhooks, Components](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#interactive-object)

**Preview URL**

Starting today, Cloud API beta users can add a preview URL box to text messages that include a URL. See the following documentation for more details:

- [Reference, Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

**New Documentation Guides**

- [Migrate Between On-Premises and Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/migrating-from-onprem-to-cloud)

* * *

March 4, 2022

_On-Premises API_

**v2.39.2**

We just released the On-Premises API `v2.39.2`. This version fixes a bug that prevented video messages from being sent under certain circumstances.

Known Issues:

- A bug exists that prevents businesses from sending messages to a customer, if the customer was the first to initiate an interaction between the two parties on WhatsApp, and that initiation happened more than 7 days ago.
- A bug exists that prevents businesses from receiving disappearing messages from customers.

* * *

March 1, 2022

Messages

Webhook Subscriptions

_Cloud API_

Cloud API beta users can start sending and receiving video messages. The following documentation provides more information:

- [Media, Upload Media](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media)
- [Supported Media Types](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#supported-media-types)
- [Messages, Examples, Media Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)
- [Webhooks, Components](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#fields)

* * *

February 1, 2022

Messages

_Cloud API_

Starting today, WhatsApp has switched from a notification-based pricing model to a conversation-based pricing model. Businesses are charged per conversation, which includes all messages delivered in a 24 hour session. See [Conversation-Based Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) for information.

- Starting today, Cloud API beta users can start sending and receiving location and contact messages. See the documentation below for more information:
  - Reference, Messages: [Location](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) and [Contacts](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)
  - Webhooks, Examples: [Received Messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#examples--received-messages)
- We now support 80 messages per second peak throughput per phone number. This includes incoming and outgoing messages, as well as text, template and media messages.

_On-Premises API_

**v2.39.1**

The `2.39.1` version of our Business API client is available for developers starting today. The new client includes:

- New field for the Set Shards API.
- New hostname added to network requirements.
- New error code `1031`.
- Deprecations of the `hsm` type and the `webhook_payload_conversation_pricingmodel_disabled` application setting.

**Set Shards API**

Starting with the new API client version, you may provide your phone’s certificate when you are setting up multiconnect. That means that, when calling the /v1/account/shards endpoint, you can add the Base64-encoded certificate in the cert field. See [Scale Your API Client With Multiconnect](https://developers.facebook.com/docs/whatsapp/multiconnect_mc) for information.

**New Hostname**

We have added `graph.whatsapp.com` to the list of WhatsApp server hostnames that the Business API client requires connectivity to. See [Set Up and Debug Your Network, Hostnames](https://developers.facebook.com/docs/whatsapp/guides/network-requirements) for information.

**Error Code Updates**

With `v2.39`, we have added error code `1031`. You will get this error if your account has been locked and can’t send any messages due to an integrity policy violation. See [Error and Status Messages](https://developers.facebook.com/docs/whatsapp/api/errors#error) and [Policy Enforcement](https://developers.facebook.com/documentation/business-messaging/whatsapp/policy-enforcement) for information.

**Deprecations**

- **Messages API**: The `hsm` type has been deprecated with `v2.39`. You should use the `template` type instead.
- **Application Setting**: The application setting `webhook_payload_conversation_pricingmodel_disabled` has been deprecated.

**Known Issues**

Some video messages fail to send under certain circumstances.

* * *

November 15, 2021

Messages

Webhook Subscriptions

_Cloud API_

**Audio Messages**

Starting today, Cloud API beta users can start sending [audio messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) to their customers. For supported audio types, see our [media documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#supported-media-types).

**Webhooks**

We have updated our [webhooks documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview) to clarify the following: **if you receive a message type that is not yet supported by Cloud API, you will be notified via an [unknown message webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview#received-unknown-messages)**. This means that, for the current API beta release, you will get an unknown message webhook if you receive any of the following message types: Media Messages (Video), Contact Messages, Location Messages, Stickers, Stickerpacks.

* * *

October 21, 2021

_Cloud API_

**Feature Availability**

We have updated the [list of features that will be available for the Cloud API Beta release](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform). This is an updated snapshot of the features and their availability:

Available for beta:

- Text Messages
- Text-Based Message Templates
- Media Messages (Images and Documents)
- Media-Based Message Templates (Images and Documents)
- Interactive Message Templates

Not available for beta:

- Media Messages (Audio and Video)
- Media-Based Message Templates (Audio and Video)
- Contact Messages
- Location Messages
- Stickers and Stickerpacks
- List Messages
- Dynamic Reply Buttons
- Multi-Product Messages

Endpoint Availability:

The following endpoints will not be available for the Cloud API Beta release:

- `/PHONE_NUMBER_ID/deregister`
- `/PHONE_NUMBER_ID/application_settings`

Staged Onboarding:

We’ve added specific instructions for each stage of the beta implementation. See more information [here](https://developers.facebook.com/docs/whatsapp/cloud-api/alpha-and-beta-program#staged-onboarding).

Migrating Between On-Premises and Cloud API:

We’ve added instructions to migrate from the Cloud API back to On-Premises, if needed. See more information [here](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform#migration).

Filter

Messages

Webhook Subscriptions

WhatsApp Business Profile

WhatsApp Business Account On-Behalf Requests

Pre-Verified Phone Numbers

Business Encryption

Phone Numbers

Official Business Account

Conversational Automation

Multi-Partner Solutions

Calls

Solution Migration

Call Permissions

Message Templates

Marketing Messages

Phone Number Registration

MM Lite Onboarding

WhatsApp Business Account

WhatsApp Business Account Users

Phone Number Management

Phone Number Verification

Pre-Verified Phone Number Sharing

* * *