<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started -->
WhatsApp Business Platform

Was this helpful?

# Get started with Conversation Routing

Updated: Nov 3, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started.md)

A routing configuration can be created through several paths — some initiated by a partner, some triggered automatically. This page covers each path, what it produces, and how the business reviews and finalizes the configuration.

## Before you begin

You need:

- End-business access to manage the WhatsApp account
- At least one connected responder — a partner, a direct integration, or a first-party app
- An understanding of [entry points](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) and [thread ownership](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/)

### Terms of Service requirement

Standby visibility, the escalation partner, and thread control all require the business to have signed the **[Meta Business Agents and Platform Terms of Service⁠](https://www.facebook.com/legal/3774714022740775)**. Until the business accepts those terms:

- Conversation Routing in Meta Business Suite shows only the entry points. There is no standby visibility or escalation partner to select.
- Inbound messages still route to the configured primary responder for the entry point, so basic routing works.
- Standby and thread control are not available. You cannot observe threads you do not own, and you cannot pass or take thread ownership.

> **Important:** Only the business can accept these terms — you cannot accept them on its behalf. If standby visibility or the escalation partner is missing from the business’s Conversation Routing settings, confirm the terms have been signed before investigating anything else.

### Configuration scope

The business can configure routing at two levels:

- **Account default configuration** — applies to every phone number on the account.
- **Phone-number-specific configuration** — overrides the account default for named phone numbers. This is how different routing behavior can be set for some numbers but not others.

In Meta Business Suite, use an **Alternate Routing group** to share different settings across selected numbers. In that section, select **Create** if no group exists, or **Manage** to edit the existing group. Follow [Create an alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/) for the complete procedure, including how to apply the settings to all numbers.

## Understand the routing settings

The Conversation Routing configuration groups its controls into message routing, thread control, and conversation visibility.

![Meta Business Suite's Manage conversation routing dialog showing five message-routing entry points, one thread-control selection, and one conversation-visibility selection.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/800996462_1618086403383341_2820966533635219587_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=XNRNoskgMakQ7kNvwHggxmE&_nc_oc=Ado15-HWmu5UTDaPEEonU7uAQcaD9izzxSBbhlACaLTd-TjhYGjQneEDKdY0AWF-6u0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=vkvxP_Tds0AlY_c0vOInfw&_nc_ss=7b289&oh=00_AQRqtdoG1JUAfJyEYXSV6aPMkKZMzhKN8eelb9Vh8X1sHA&oe=6B186728)

_The Conversation Routing settings group message routing, thread control, and conversation visibility._

### Message routing

For each entry point, the business selects a primary responder. For messaging entry points, that responder receives the message when the thread is idle. For the Call entry point, labeled **Calls with customers** in Meta Business Suite, that responder handles both user-initiated and business-initiated calls, independently of messaging thread ownership.

| Setting | Entry point | What it routes |
| --- | --- | --- |
| Customer sends a message | Service | A message with no qualifying marketing or utility message in the preceding 24 hours, or a reply to a service message. This is the default entry point. |
| Customer replies to click-to-WhatsApp ad | Click to WhatsApp (CTWA) | A message from a WhatsApp user who arrived through a Click to WhatsApp ad. |
| Customer replies to a utility message | Utility Response | A reply to a utility message template, or an inbound message when the business’s last outbound message in the preceding 24 hours was a utility message template. |
| Customer replies to a marketing message | Marketing Message Response | A reply to a marketing message template, or an inbound message when the business’s last outbound message in the preceding 24 hours was a marketing message template. |
| Calls with customers | Call | A user-initiated call, a business-initiated call, or a reply to a call permission request. This routes the call webhooks only and does not change the messaging thread owner. |

For the complete entry-point derivation and routing order, see [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/).

### Thread control

The business can select at most one **escalation partner**. This partner can take control of a thread from its current owner, either explicitly through the Thread Control API or implicitly by sending a Service message. An untargeted `pass` also transfers control to the escalation partner. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).

### Conversation visibility

The business can grant selected partners **standby visibility**. A standby partner receives copies of inbound messages, outbound-message echoes, and message-status receipts on threads it does not own. Standby is off by default and does not grant permission to reply; the partner must receive or take control first. Without standby visibility, an eligible partner may receive an AI-generated summary when it becomes a responder, but it does not receive the full standby feed. See [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) and [Conversation context](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/conversation-context/).

## Choose the configuration path

| Path | When it runs | Initial result | What the business does next |
| --- | --- | --- | --- |
| A: Embedded Signup | A partner is onboarded through Embedded Signup | Safe default from existing responders | Review in Conversation Routing |
| B: Assign a partner | The business grants a routing-relevant partner access in Meta Business Suite | Safe default from existing responders | Review in Conversation Routing |
| C: WhatsApp account linking | A WhatsApp account is linked to a Messaging account | Seeds the single available partner as primary | Review in Conversation Routing |
| D: Enable a Business Agent | The business enables a Business Agent on a phone number | Automatic setup where allowed; an existing config with multiple integrations requires an explicit routing choice | Follow the MBA preparation guide and review in Conversation Routing |
| E: Review or edit directly | The business opens Conversation Routing in Meta Business Suite | No automatic changes | Configure entry points, escalation, and standby |

## Path A: Embedded Signup

When a partner is onboarded through Embedded Signup:

- If no configuration exists and the account is eligible, a safe default is created from the responders already on the account. See [How automatically-created defaults behave](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#how-automatically-created-defaults-behave).
- An existing configuration is never overwritten.
- After signup, the business should open Conversation Routing in Meta Business Suite and review the result.

## Path B: Assign a partner in Meta Business Suite

When the business grants a routing-relevant partner access from the WhatsApp Accounts page:

- A safe default is created on the same terms as [Path A](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#path-a-embedded-signup) — only where no configuration exists and the account is eligible.
- Agency-only access does not change routing.
- An existing configuration is never overwritten.
- The business should review the selected primary, escalation partner, and standby visibility.

## Path C: WhatsApp account linking

This path runs automatically for an eligible direct-integrator account when a WhatsApp account is linked to its Messaging account:

- Runs only when no configuration exists and exactly one routing-relevant partner is available.
- Seeds that partner as primary for all entry points and as escalation partner.
- No separate developer action is required; the business should review the generated configuration in Meta Business Suite.

## Path D: Enable a Business Agent

When the business enables a Business Agent on a phone number:

- Enabling the agent can create the default routing skeleton when none exists.
- Where automatic setup is allowed, the agent becomes the sole primary for messaging entry points and previous primary destinations move to standby. Call entry point routing is preserved.
- If an effective routing configuration already exists and more than one partner or direct integration remains, enablement requires the business to choose routing explicitly in Meta Business Suite. The rejected enablement does not replace the existing configuration.

For that explicit choice, follow [Prepare before enabling Meta Business Agent](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#routing-setup-required). Create or edit an [alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/) when only selected numbers should use the new settings.

## Path E: Review or edit in Conversation Routing

The business can open Conversation Routing directly in Meta Business Suite at any time to:

- Select the account default configuration or a phone-number-specific override.
- Map the five entry points: Service, Click to WhatsApp, Utility Response, Marketing Message Response, and Call.
- Select the escalation partner.
- Grant standby visibility explicitly — standby is off by default.
- Save and review before production traffic.

> **Important:** Configuration is UI-only. There is no public API for configuring Conversation Routing.

For different settings on selected phone numbers, create or edit a group by following [Create an alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/).

## How automatically-created defaults behave

When a configuration is created automatically through paths A through C:

- Existing routing configurations are preserved — the platform never overwrites a configuration that is already in place.
- The onboarding partner is not automatically allowed to replace the current responder.
- Eligible listener apps and Business Agents may be placed in standby.
- The business remains responsible for reviewing and changing the default.

For Path D, automatic agent setup is subject to the existing routing configuration and integration count. Accounts that require an explicit routing choice must be configured in Meta Business Suite before the agent can respond. See [Prepare before enabling Meta Business Agent](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/).

## When a partner is removed

- If fewer than two responders remain, the routing configuration is deleted, Conversation Routing is disabled, and delivery returns to the default behavior in which every connected responder receives everything.
- Otherwise, the removed partner is dropped from primary, standby, and escalation while routing stays enabled.

> **Warning:** No replacement primary or escalation partner is selected automatically. The business must review and reassign affected routes immediately after removing a partner.

## Finish setup

After a configuration exists — whether created automatically or manually — confirm that:

1. The expected primary, escalation partner, and standby destinations are correct.
2. Participating apps are already subscribed to the webhook fields required for their role:
   - Subscribe to `messaging_handovers` to receive ownership-change events. See [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/).
   - Subscribe to `standby` if your app is a standby partner. See [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/).
3. Your integration handles the events described in [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) and does not assume that receiving a message means you may reply.

## Troubleshooting onboarding

| Symptom | Likely cause |
| --- | --- |
| No configuration was created through paths A through C | A configuration already exists — these paths never overwrite one — or the account has only one responder. |
| Assign Partner did not affect routing | The relationship may be agency-only or non-routing. |
| Business Agent is not shown as primary | Check that terms are accepted, the agent is eligible, and phone settings are correct. |
| An existing integration lost traffic | Review primary and standby assignments in Conversation Routing. |
| A removed partner left an empty route | Select a replacement primary or escalation partner in Conversation Routing. |

## See also

- [Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/overview/) — key concepts and how routing works.
- [Entry points and routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/entry-points-and-routing/) — the five entry points and how they are resolved.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) — observe conversations you do not own.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) — transfer conversation ownership between responders.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *