<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent -->
WhatsApp Business Platform

Was this helpful?

# Prepare before enabling Meta Business Agent

Updated: Nov 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent.md)

Use this guide before enabling Meta Business Agent on a business phone number that already has another integration.

> **Important:** If an effective routing configuration already exists and more than one partner or direct integration remains, you must choose the routing configuration in Meta Business Suite. An enablement attempt that requires this choice does not replace your existing routing. Confirm that the affected integrations are ready before saving any changes.

## What changes when you enable Meta Business Agent

Setting up Meta Business Agent or using the Agent Test API does not change live message routing. The routing change occurs when Meta Business Agent is enabled for live conversations.

Where automatic routing setup is allowed when you enable Meta Business Agent:

- Meta Business Agent becomes the primary responder for new conversations on the messaging entry points.
- Previous primary responders move to standby and receive conversation traffic on the `standby` webhook field instead of the `messages` webhook field when they do not own the thread.
- Incoming-call routing is preserved and remains separate from messaging thread ownership.
- If no routing configuration exists, enabling the agent can create one. If phone-number-specific routing is enabled, the selected phone number joins a configuration initialized from the account default.

For Meta Business Agent setup and rollout guidance, see the [Meta Business Agent quickstart](https://developers.facebook.com/documentation/meta-business-agent/quickstart/).

If routing must be configured explicitly, you choose the messaging entry points that Meta Business Agent handles, the escalation partner, and standby visibility. Follow [Routing setup required](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#routing-setup-required).

## Before enabling the agent

1. [Open Conversation routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#open-conversation-routing) in the WhatsApp account’s details in Meta Business Suite. Determine whether the selected phone number uses the account-default configuration or a phone-number-specific configuration.
2. Identify every partner and direct integration in the affected scope. An account-default configuration applies to every phone number without a phone-number-specific override.
3. Send the responsible partners and developers the [integration readiness resources](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#integration-readiness-resources).
4. Ask them to confirm that their integrations can receive the webhook fields and handle the ownership changes required for their roles.
5. Enable Meta Business Agent only after every affected integration has confirmed readiness.
6. After enabling the agent, review the account-default and phone-number-specific configurations that apply, then test message delivery and handoff behavior.

For agent onboarding, audience settings, and allowlisted testing, see [Get started with Meta Business Agent](https://developers.facebook.com/documentation/meta-business-agent/get-started/) and [Test your agent](https://developers.facebook.com/documentation/meta-business-agent/test-your-agent/).

## Open Conversation routing

In [Meta Business Suite⁠](https://business.facebook.com/), select the business portfolio that owns the WhatsApp account and open **Settings**. Conversation routing is a tab in the WhatsApp account’s details, not a top-level Meta Business Suite tab.

1. Under **Business assets** (or **Accounts**), select **WhatsApp accounts**.
2. Select the WhatsApp account by its phone number and display name.
3. In the account details tab strip, open **More** if **Conversation routing** is not visible.
4. Select **Conversation routing**.
5. Under **Message routing**, select **Manage** to open **Configure conversation routing**, the account-default editor. To change only selected numbers, use the [alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#choose-the-routing-scope) instead.

![Meta Business Suite Settings with numbered highlights on WhatsApp accounts, the selected account, More, Conversation routing, and Manage.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/906900140_1668321525026495_221056054613119316_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=lL3S7bPGyjgQ7kNvwGfXFiL&_nc_oc=Ado2VI1CzY4FAMYvTpO-n9cm_2JN-Pn3CwpJk-5eo2M71YveHjnF_RcgRwXXxKFc_tY&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=6C0wK7zDQkmFAbjvMPJ9Uw&_nc_ss=7b289&oh=00_AQSrc5KN7vydQVKItcdz9d8_fMaT4a-ia1ZOrUZhyzYmRQ&oe=6B1703FC)

## Routing setup required

If enabling the agent returns **Conversation routing setup required**, an effective routing configuration already exists and multiple integrations require an explicit routing choice. The error links to this page. WhatsApp Manager can instead open **Conversation Routing** directly when you turn on **Allow AI agent to respond**.

Complete the routing choice in Meta Business Suite. Creating a configuration and repeating the same enablement request is not sufficient: select Meta Business Agent as a primary responder in the configuration that applies to the intended phone numbers.

### Prepare Meta Business Agent

Complete [Meta Business Agent setup](https://developers.facebook.com/documentation/meta-business-agent/get-started/) for each intended number, including onboarding, terms acceptance, knowledge, and instructions. Set the audience and billing as described in [Test your agent](https://developers.facebook.com/documentation/meta-business-agent/test-your-agent/) and [Set up billing](https://developers.facebook.com/documentation/meta-business-agent/get-started/#set-up-billing).

Confirm that the affected integrations are ready using the [integration readiness resources](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/#integration-readiness-resources).

### Choose the routing scope

- **Selected numbers:** In **Conversation routing**, select **Create** in the **Alternate Routing group** section if no group exists, or **Manage** to edit the existing group. Follow [Create an alternate routing group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/#create-the-group). Select only the numbers that should use Meta Business Agent. Numbers outside the group retain the account default.
- **All numbers, or a single-number account:** Edit the account routing using [Path E in Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#path-e-review-or-edit-in-conversation-routing). A single-number account does not show **Alternate Routing group**. Selecting every number in an alternate group instead [replaces the account routing and removes the group](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/#apply-to-all).

### Assign the agent and verify enablement

In the routing dialog for your chosen scope:

1. For each messaging entry point the agent should handle, select **Business Agent**, the option for Meta Business Agent. Keep another integration selected on any messaging entry point it should continue to handle.
2. Under **Calls with customers**, retain the intended call responder. This selector does not offer Meta Business Agent; call routing is separate from messaging thread ownership.
3. Under **Thread control**, select an escalation partner if your integration needs one.
4. Under **Conversation visibility**, grant standby access only to integrations that need it.
5. For the account default, select **Apply**. For an alternate routing group, complete the [group procedure](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/#create-the-group). Review any routing-change warning before confirming.
6. Start a new or idle conversation through a messaging entry point assigned to Meta Business Agent and verify that it responds as expected. See [Test your agent](https://developers.facebook.com/documentation/meta-business-agent/test-your-agent/).

![Configure conversation routing with Business Agent selected for four messaging entry points, Best Price Shop retained for calls, Helpful Support BSP selected for Thread control, and Conversation visibility highlighted.](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/907585041_1668321418359839_7738865684854270371_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=mV9T8_OuW6oQ7kNvwEb2aox&_nc_oc=AdpmT3uEH6ybQDXqY043xEDMFxzWzY3_J5Y6MCiDRs_A9riJK7-SYuFUiUYq4Tca7NY&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=6C0wK7zDQkmFAbjvMPJ9Uw&_nc_ss=7b289&oh=00_AQSFICps1VKuC9ijWA_w1BGEeIJwJcMvJaEcOlEI17D5vA&oe=6B1715D8)

If the agent does not respond as expected, review its setup, eligibility, terms, audience, and billing. See [Meta Business Agent troubleshooting](https://developers.facebook.com/documentation/meta-business-agent/troubleshooting/).

## Integration readiness resources

Share these resources with each partner or developer responsible for an existing integration:

- [Prepare for Conversation Routing](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing/) explains how routed message delivery differs from single-responder delivery and how to prepare an integration before routing applies.
- [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/) explains how to subscribe to standby webhooks, request standby visibility, and process conversations the integration does not own.
- [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) explains how to subscribe to ownership events, track thread ownership, and implement the actions required for the integration’s role.

If more than one integration handles calling for the WhatsApp account, also review [Calling webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/calling-webhooks/) because call routing and webhook delivery are separate from messaging thread ownership.

Ask each responsible partner or developer to review the applicable resources and confirm readiness before you enable Meta Business Agent.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *