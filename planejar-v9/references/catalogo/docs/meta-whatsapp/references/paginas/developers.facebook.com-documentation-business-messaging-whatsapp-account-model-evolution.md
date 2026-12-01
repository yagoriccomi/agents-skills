<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution -->
WhatsApp Business Platform

Was this helpful?

# Updates to WhatsApp Business accounts

Updated: Nov 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution.md)

The WhatsApp Business account is evolving into two unique accounts: one for phone numbers, one for template messages and billing. With the new account model, clients and direct developers can share their phone number with multiple partners, with separate billing for each partner. WhatsApp users see a single trusted contact regardless of how many partners are on the number.

This document is for Solution Partners and direct developers building on the WhatsApp Business Platform. It explains the new account model, what it means for your integration, and how to prepare. All information described in this document is subject to change.

**Rollout in progress** — The new account model becomes generally available on September 23, 2026, and reaches all businesses by mid-October 2026. Businesses are migrated in stages, so not every business moves on the same day.

This documentation describes the new account model for all readers from September 23. Until a business has been migrated, WhatsApp Manager and Meta Business Suite continue to show the previous WhatsApp Business account (WABA) experience for that business, so these pages can be ahead of what you see in those surfaces. Your existing IDs, endpoints, and access tokens keep working throughout the rollout — see [What stays the same](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution#what-stays-the-same).

## Why this is changing

Today, the WABA bundles phone numbers, templates, billing, webhooks, and partner access into a single entity. As a result, working with multiple partners requires a separate phone number for each partner. This means clients appear as multiple contacts in a WhatsApp user’s chat list — one for each phone number — which creates a fragmented experience for WhatsApp users and reflects poorly on the client’s brand. The new model addresses these limitations by separating business identity from template messages and billing.

The new account model benefits both partners and direct developers:

**For partners:**

- **Onboard clients faster** — Onboard clients with existing API integrations more easily. No migration, no number provisioning, no downtime.
- **Grow your client base** — Clients currently sharing a phone number with an agency or a direct API integration can now add you as a partner on the same number. That means more opportunities to expand your customer base beyond first-time WhatsApp Business Platform users.
- **Win through specialization** — Position your platform for specific use cases — marketing, service, authentication, commerce, or calling — to stand out in the ecosystem while other partners handle the rest. Clients using multiple messaging use cases see 2x improvement in customer lifetime value and [20–30% higher engagement⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fresources%2Fresource-library%2Fbcg-leading-in-the-age-of-messaging&h=AUCkDLUS-l5SsQMOUDhbztqeIoN6nZddsX-K7jTrDVuGcA44YZAGedHYzJTTXYFUq1aHZul-qhApahOk09xfg6R8zCKLLvJfU49rbMSTB2MoYn-RtD0O0ZXuhiB4e3qR4w_0glA-l9e9Fg). More use cases per client means more billable conversations flowing through your platform.
- **Flexible billing currencies** — Clients can maintain a single phone number while using different billing currencies for different markets. Each currency gets its own Messaging account, eliminating the need for separate phone numbers per currency. This requires implementing `messaging_account_id` support. See [Messaging](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) for details.

**For direct developers:**

- **Add partners without losing your number** — Share your phone number with a partner to outsource specific use cases (for example, marketing messages) while keeping your direct integration for everything else.
- **Isolated billing** — Each integration gets its own Messaging account, so billing stays separate between your direct integration and any partners you work with.

![Before and after comparison of the WhatsApp Business account model, showing how a single WABA splits into a WhatsApp account (WAAC) for phone numbers and a Messaging account for templates and billing.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/686954085_1496158012242848_1081377968281458077_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=2RsH4BtxxF8Q7kNvwGDXkGl&_nc_oc=AdoThK1KkcV1nirhSadvbu66ce363kJyAKv9MbueZOp_7aJBO0Eou8jttBtlJxVW0ro&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=klLvvS8XdX-ZVWLu4qj75w&_nc_ss=7b289&oh=00_AQR_736OAdVg0JT-kvWyPqI2rrgVBbw_b5P8nV43qNtbJw&oe=6B1944A8)

Each of these benefits is made possible because the new model separates a business’s identity (phone numbers) from template messages and billing. One trusted phone number works across all integrations, and each integration gets its own isolated templates, billing, and analytics.

## New account model

The legacy WhatsApp Business account (WABA) is becoming two distinct accounts. If you have an existing integration, the simplest way to understand the change:

- **WhatsApp account (WAAC)** — a container to hold a single business phone number and in the future a single business username. Your existing phone numbers will be moved into WhatsApp accounts automatically at **Phase 1 — General availability**. WhatsApp accounts have their own IDs, but these are not available until **Phase 2 — New Graph API version**. Your existing phone number IDs continue to work with all APIs, but, starting with **Phase 3 — Mandatory transition**, all APIs that target the business phone number ID in the URL path (including the Messages API and Marketing Messages API) must target the WhatsApp account ID (WAAC ID) instead.
- **Messaging account** — a container for your templates, billing, and webhook subscriptions. Your existing WhatsApp Business account (WABA) transfers to your Messaging account (same ID) at **Phase 1 — General availability**.

Your existing IDs and API calls continue to work. Meta handles the account migration automatically as part of the **Phase 1 — General availability** launch.

![Before and after comparison showing how one phone number per integration changes to one phone number for multiple integrations with separate billing.](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/685141556_1494398499085466_5622832639066726899_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=DwimbymjiNgQ7kNvwErM6OI&_nc_oc=Adr6N8OBJYATXV1RzDvxlPE1yLmaqTzWqCR0Alf0BQnfbeUr3WBkFa6LY2xcd5PHsKQ&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=klLvvS8XdX-ZVWLu4qj75w&_nc_ss=7b289&oh=00_AQRqb2NqkSsLli2DPBc4tWR4iKEMWlLlB7eJGsrBJqQLug&oe=6B194093)

### WhatsApp account (WAAC)

The WhatsApp account represents a business’s identity (what WhatsApp users see and interact with in the WhatsApp app). It contains:

- **Phone numbers** — the business’s registered WhatsApp numbers
- **Business usernames** — unique identifiers that will supplement phone numbers as an alternate way for WhatsApp users to reach a business (future capability)
- **Business profile information**
- **Product catalogs**

A WAAC is always owned by the client or direct developer and can be shared across direct integrations and multiple partners. When a client shares their WAAC with you, you gain access to the phone number it contains.

Since each WAAC contains a single phone number, multiple WAACs can be linked together in a WAAC hierarchy — a primary WAAC with linked WAACs (sometimes called a “phone set”) — allowing clients to manage a collection of phone numbers as a group. When a client shares a primary WAAC with you, you get access to all linked WAACs and their phone numbers in the set.

Note that the WhatsApp account (WAAC) is referred to as “WhatsApp Business Account” in the Terms of Service.

### Messaging account

The Messaging account handles template messages and billing. It contains:

- **Message templates**
- **Billing and payment methods** (attached via Meta Business Suite or an API call)

A Messaging account can be owned by the client or by a partner. Each partner working with a client gets their own Messaging account, which ensures complete isolation of templates, billing, and metrics between partners. Existing WABA IDs remain the same and denote Messaging account IDs.

A business phone number can be associated with multiple Messaging accounts. See [Messaging](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) for details on how billing is resolved when multiple Messaging accounts share a phone number.

**Template isolation**: Templates belong to the Messaging account in which they were created and are not shared across Messaging accounts. If you need the same template in multiple Messaging accounts, you must create it in each Messaging account separately or use the Template Migration API to copy templates between Messaging accounts. When templates are migrated to a new Messaging account, their quality ratings and messaging tier reset to baseline, requiring a ramp-up period of approximately 2–4 weeks.

**Billing isolation**: Each Messaging account has its own payment method, completely independent from other Messaging accounts and from ad accounts. If you attach your credit line to a client owned Messaging account, that Messaging account cannot be shared with another partner.

**Faster partner integration**: Because the new model decouples phone numbers from Messaging accounts, clients can add or change partners without migrating their phone number. Existing conversations are uninterrupted when new partners are added. The phone number migration process that previously acted as a natural switching barrier no longer applies. If you extend credit lines, factor this change into your risk management.

Note that Messaging account is referred to as “Messaging Account” in the Terms of Service.

## What stays the same

Most of the platform surface you use today is unchanged:

- **Cloud API endpoints** — same paths, payloads, and request/response formats
- **Business Management API** — all WhatsApp Business account endpoints continue to work
- **Marketing Messages API** — same endpoints and behavior for WhatsApp marketing messages
- **Phone number IDs** — your existing IDs continue to work
- **Access tokens** — same authentication model
- **Template workflows** — create, edit, delete, and submit for review work the same way
- **Pricing** — conversation-based billing is unaffected
- **Messages API** — the `POST /<BUSINESS_PHONE_NUMBER_ID>/messages` endpoint continues to work the same way
- **Phone number registration** — same process. Re-registering an already-registered phone number succeeds without resetting the PIN
- **Phone number deregistration** — no changes at this time. Any partner can deregister a phone number
- **Webhook subscriptions** — you continue to [subscribe](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/subscribed-apps-api) to the `whatsapp_business_account` topic using your Messaging account ID (WABA ID)
- **Business verification** — same process
- **Display names, quality ratings, and messaging limits** — unchanged
- **Throughput** — remains at the phone number level. When multiple partners share a phone number, they share the phone number’s throughput capacity
- **Messaging limits** — remain at the business portfolio level. When multiple partners share a phone number, the messaging limit (unique users per 24-hour period) is shared across all partners on that number

## What changes

### Account structure

Your existing WABA is transparently migrated into a WAAC hierarchy (holding phone numbers and usernames) and a Messaging account hierarchy (holding template messages and billing). This migration preserves all your data — phone numbers, templates, business profiles, and payment methods carry over without disruption. Existing clients do not need to re-onboard; Meta handles the migration automatically.

This migration applies to all WhatsApp Business accounts (WABAs), including accounts owned by direct developers, and accounts owned by businesses that use the WhatsApp Business app and have been onboarded by a partner to Cloud API (coexistence businesses). Existing WhatsApp Business app phone numbers using coexistence are migrated into the new account model, and new WhatsApp Business app phone numbers onboard directly into the new model.

After migration, [Meta Business Suite⁠](https://business.facebook.com/) displays two separate tabs: **WhatsApp Accounts** (phone numbers/usernames) and **Messaging Accounts** (template messages and billing), replacing the current single WABA view.

![Meta Business Suite showing separate WhatsApp Accounts and Messaging Accounts tabs under the Accounts menu.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/683554068_1494398492418800_6020081029566706225_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=DAV9LrlTW9YQ7kNvwFqzqcZ&_nc_oc=AdoeaYzyoTvhgF3t3g9Swif3d4ry61e-BszCzI-DdiieTuOb0AgHdJkIJZY4TAt14ek&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=klLvvS8XdX-ZVWLu4qj75w&_nc_ss=7b289&oh=00_AQQ17r5YF6GccHY46po9Ykfths37RhRiVanVHS8GVjG7Vw&oe=6B1943BC)

When you are removed from a Messaging account, an [`account_update`](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook is sent to notify your app. Email notifications are also sent, though improvements to notification reliability are ongoing.

#### Where assets live after migration

| Asset | Before (WABA) | After (new model) |
| --- | --- | --- |
| Phone numbers | Under WABA | Under WAAC |
| Message templates | Under WABA | Under Messaging account (per-partner) |
| Billing and payment methods | Under WABA | Under Messaging account |
| Conversation history | Under phone number | Under WAAC / phone number (unchanged) |
| Quality rating | Under phone number | Under WAAC / phone number (unchanged) |
| Business verification | Under Business Portfolio | Under Business Portfolio (unchanged) |
| Access tokens | Under app + WABA | Under app + Messaging account (same tokens work) |
| Webhook subscriptions | Under WABA | Under Messaging account |

#### Billing in multi-partner setups

Each partner is billed through their own Messaging account, regardless of which partner is handling the conversation. When you send a message, the charge goes to the Messaging account associated with your app. Delivery receipts return to the sending app regardless of which Messaging account was charged.

### Embedded Signup

Updated Embedded Signup flows automatically create a separate Messaging account per partner and return the ID in the existing WABA ID field — no changes to your existing integration needed. For details on phased rollout and new callback fields, see [Onboarding changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/).

### Registration

Clients may onboard your platform using a phone number already registered and shared with another partner. The re-registration call will silently pass for the pre-registered number and will return an API response clearly denoting when the PIN is not reset. Partners can change the display name without knowing the PIN.

### 2FA PIN

Meta is deprecating the 6-digit two-factor authentication (2FA) PIN for eligible Cloud API phone numbers, [currently set on the business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/two-step-verification/). Eligibility rolls out gradually with **Phase 1 — General availability**, so keep your current behavior for phone numbers that are not yet eligible.

- **WhatsApp Manager** — the **Two-step verification** tab, where this PIN is managed today, no longer appears for eligible phone numbers. If the tab is absent, the change has already been applied and there is no PIN to create, reset, or disable.
- **Registration** — Meta no longer uses the supplied PIN to validate registration, clears any residual PIN state, and does not create a new PIN. Continue sending a valid 6-digit `pin` parameter in your `POST /<BUSINESS_PHONE_NUMBER_ID>/register` calls until a separate API contract change is announced.

Everything else stays the same: phone number ownership verification through OTP, access token and permission enforcement, account authorization checks, cross-account phone number protections, registration rate limits, and 2FA in the WhatsApp and WhatsApp Business apps.

### Phone number migration

Migrating a business phone number from one Solution Partner to another is not supported in the new account model. A WhatsApp account (WAAC) can be shared with more than one partner, so a client who wants to work with you shares their existing WAAC instead. The number does not move, conversations are uninterrupted, and there is no migration to perform.

Sharing is additive. Whether your client keeps their previous partner on the number or removes them later is their decision, and neither is a prerequisite for onboarding you.

Moving between Multi-Partner Solutions is unaffected. A client can take on a new solution while keeping their WhatsApp account shared with the previous one, and offboard from it whenever they choose.

#### Move numbers within your business

To regroup phone numbers within a business portfolio, link and unlink WhatsApp accounts in Meta Business Suite instead of migrating the number. The number stays connected and keeps its conversations.

In [Meta Business Suite⁠](https://business.facebook.com/), go to **Settings** \> **Accounts** \> **WhatsApp Accounts**, select the primary WhatsApp account, and open the **Linked WhatsApp accounts** tab:

- **Unlink a number** — select **Unlink number** on a linked number to move it into its own WhatsApp account hierarchy, or directly into another hierarchy in the same business portfolio.
- **Link a number** — select **Link WhatsApp account** \> **Existing WhatsApp account** to add a number the business already owns to this hierarchy.

Keep in mind:

- Both hierarchies must belong to the same business portfolio. A number can’t be moved to another business portfolio.
- Partners with access to a hierarchy have access to every number in it, so moving a number changes which partners can use it.
- A number that isn’t part of a hierarchy can’t be linked while it’s shared with a partner or has its own Messaging accounts. Meta Business Suite shows the reason when you select the number.
- You need permission to manage phone numbers on every hierarchy involved, and the number must be connected.
- Linking and unlinking are rolling out gradually and may not be available to every business yet.

### Messaging account parameter

A `messaging_account_id` parameter becomes available on Messages API calls. Include it whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number in your request — that is the case in which Meta cannot determine which Messaging account to bill and attribute the message to. It is optional at **Phase 1 — General availability** and required in multi-Messaging account scenarios starting with **Phase 2 — New Graph API version**. The parameter `paid_messaging_account_id` is supported as a deprecated, backward-compatible alias; migrate to `messaging_account_id` by December 31, 2026, after which it is planned for removal in a future Graph API version. For details on when it is required, precedence when both parameters are supplied, multi-Messaging account scenarios, and sample requests, see [Messaging](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/).

The Calling API also accepts the parameter, and SIP calls take the Messaging account as the `x-wa-meta-messaging-account-id` header. The phases above apply to the Messages API only. See [Calling API](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api).

### WhatsApp account (WAAC) ID

Starting with **Phase 2 — New Graph API version**, a new WhatsApp account ID is introduced alongside the existing phone number ID:

- WhatsApp account IDs and phone number IDs have a 1:1 relationship, but are different values
- All existing phone-number-level APIs continue to work with phone number IDs
- New APIs support both WhatsApp account IDs and phone number IDs
- New API endpoints at the WhatsApp account level become available with **Phase 2 — New Graph API version** alongside existing phone-number-level endpoints

### New APIs

New endpoints for managing WhatsApp accounts and Messaging accounts will be available starting with **Phase 2 — New Graph API version**. Details will follow as the endpoints are finalized.

Template management endpoints (`GET/POST/DELETE /<WABA_ID>/message_templates`) remain on the Messaging account and do not change.

## Rollout timeline

Use this table to plan integration work. The migration is backward-compatible at Phase 1; mandatory cutover is at Phase 3. Phase 1 is delivered as a staged rollout, so a given business reaches it on a different day than another.

| Phase | Timing | What ships | What you need to do |
| --- | --- | --- | --- |
| **Phase 1 — General availability** | Rolling out from September 23, 2026, reaching all businesses by mid-October 2026 | **Meta handles the account migration automatically** <br>- Embedded Signup creates a separate Messaging account per partner automatically whenever a client completes the onboarding flow<br>- Meta Business Suite shows WhatsApp Accounts and Messaging Accounts tabs, instead of a single WhatsApp Accounts tab<br>- The 2FA PIN is deprecated for eligible Cloud API phone numbers, rolling out gradually by business cohort<br>**Your existing IDs and API calls continue to work** <br>- Messaging accounts keep WABA IDs, and now contain only templates, payment settings, analytics, and webhook subscriptions info<br>- WAACs created (but IDs are still unavailable)<br>- The optional `messaging_account_id` parameter is available on Messages API (`paid_messaging_account_id` is supported as a deprecated, backward-compatible alias) | No code changes required, except for [multiple Messaging account scenarios](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/#multiple-messaging-account-scenarios). |
| **Phase 2 — New Graph API version** | H1 2027 | - Newest Messages API version requires `messaging_account_id` for multi-Messaging account setups<br>- Older Messages API versions still accept calls without it. Meta attempts to resolve the Messaging account from your app's association<br>- New Graph API endpoints for managing WAACs and Messaging accounts<br>- New `whatsapp_account` webhook topic<br>- Separate app permissions for WAAC and Messaging account scopes<br>- Distinct WAAC ID returned alongside phone number ID<br>- Embedded Signup returns WAAC ID alongside the ID of the phone number it contains upon successful completion | - If your access token has messaging access to more than one Messaging account on the same phone number, adopt the new Messages API version and start sending `messaging_account_id`<br>- Optionally, subscribe to the new webhook topic and adopt the new endpoints if you need finer-grained control |
| **Phase 3 — Mandatory transition** | H1 2028 | - All Messages API versions require `messaging_account_id` for multi-Messaging account setups<br>- All APIs that target a phone number ID in the endpoint path, or accept a phone number ID as a query parameter, must use WAAC IDs instead | Plan engineering work in 2027 to be on the new APIs before this date. |

## Learn more

- [Onboarding changes](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/onboarding/) — how client onboarding changes with the new account model
- [Managing messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging/) — how the new account model affects messaging
- [WhatsApp accounts and Messaging accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/whatsapp-business-accounts) — current account documentation
- [Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview) — current webhook documentation
- [About the WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform) — platform overview

## Support

- You can reach out to any of the [standard support channels](https://developers.facebook.com/documentation/business-messaging/whatsapp/support); for API integrations, please raise a Direct support ticket with question type, **New Account Model on WhatsApp Business Platform**.
- You can contact your Partner Manager with any concerns.

## Document changelog

| Date | Change |
| --- | --- |
| May 1, 2026 | Document released |
| August 17, 2026 | Added 2FA PIN deprecation for eligible Cloud API phone numbers |
| September 10, 2026 | Added Support section |
| September 22, 2026 | Added general availability dates and a note on the staged rollout |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *