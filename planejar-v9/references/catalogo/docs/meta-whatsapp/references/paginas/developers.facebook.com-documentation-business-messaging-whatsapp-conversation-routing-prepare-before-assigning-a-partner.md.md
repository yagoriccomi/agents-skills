<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-assigning-a-partner.md -->
```
# Prepare before assigning another partner

Use this guide before assigning another partner to a WhatsApp account that already has one or more integrations. If you administer the WhatsApp account, review the possible impact first, then share the [integration readiness resources](#integration-readiness-resources) with the partners and developers responsible for the affected integrations.

> **Important:** First, check Conversation Routing in Meta Business Suite. If no routing configuration exists, assigning another partner can create the initial configuration and change message delivery for existing integrations. Confirm that every existing integration is ready before continuing.

## For businesses that own the WhatsApp account

Assigning another partner through Embedded Signup or Meta Business Suite can create an initial Conversation Routing configuration when the account is eligible and does not already have one. An existing routing configuration is not overwritten. Agency-only access does not change routing.

When a routing configuration applies, normal incoming-message delivery no longer goes to every connected integration. The platform selects a primary responder based on how each conversation starts. An existing integration that is not selected as the primary may:

- Stop receiving incoming messages through its normal integration.
- Receive standby copies only if standby visibility is granted and the integration is prepared to process them.
- Have some replies rejected when it does not own the conversation.

The impact may appear gradually. Saving a routing configuration does not transfer conversations that already have an owner. The new configuration applies when a conversation becomes idle or an event causes it to be routed again.

### Which integrations may be affected

Any integration using a business phone number in the WhatsApp account may be affected, including:

- An integration managed by an existing partner.
- An integration your business manages directly.
- A technology provider's integration connected through another provider.
- An automated customer-service integration that sends replies.

The type of partner does not determine which integration becomes primary. Review the actual routing configuration instead of assuming which integration will continue receiving messages.

### Before continuing

1. Open Conversation Routing in Meta Business Suite and check whether a routing configuration already exists.
2. If no routing configuration exists:
   - Identify every partner and direct integration across all business phone numbers in the WhatsApp account. An account-default routing configuration applies to every phone number unless a phone-number-specific configuration overrides it.
   - Send the responsible partners and developers the [integration readiness resources](#integration-readiness-resources), and ask them to confirm that their integrations are ready for Conversation Routing.
   - Assign the partner only after every existing integration has confirmed readiness.
3. If a routing configuration already exists, assigning another partner does not overwrite it, and the existing routing roles remain unchanged.
4. After assigning the partner, review the account-default configuration and any phone-number-specific configurations, including the primary responder, standby visibility, and escalation partner, in Conversation Routing in Meta Business Suite. See [Get started with Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/).

If an integration is not ready when the initial routing configuration will be created, coordinate the required changes before assigning the partner. When a routing configuration already exists, coordinate with the affected partners before changing their routing roles later.

## Integration readiness resources {#integration-readiness-resources}

Share these resources with each partner or developer responsible for an existing integration:

- [Prepare for Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing/) explains how routed message delivery differs from single-responder delivery and how to prepare an integration before routing applies.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) explains how to subscribe to standby webhooks, request standby visibility, and process conversations the integration does not own.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) explains how to subscribe to ownership events, track thread ownership, and implement the actions required for the integration's role.

If your integration handles calling for the WhatsApp account, also review [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/) because call routing and webhook delivery are separate from messaging thread ownership.

Ask each responsible partner or developer to review the applicable resources and confirm readiness before you continue with an assignment that creates the initial routing configuration.
```