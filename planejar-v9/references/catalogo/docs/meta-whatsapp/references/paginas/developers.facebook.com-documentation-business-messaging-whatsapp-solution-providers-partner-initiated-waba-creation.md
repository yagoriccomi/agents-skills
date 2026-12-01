<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation -->
WhatsApp Business Platform

Was this helpful?

# Partner-initiated Messaging account creation

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation.md)

If you are a Solution Partner and you don’t want to onboard a client with [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview), you can use Meta Business Suite to initiate WhatsApp account creation for a client. This generates an account creation request which your client can review in Meta Business Suite. The client can then accept the request (or decline it) and optionally add a business phone number.

If accepted, the client’s WhatsApp account and your Messaging account will be created, and ownership of the WhatsApp account will be assigned to the client. You will also be given access to the WhatsApp account and the Messaging account based on the permissions you defined when you initiated the request. You can then use your [system token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) to add a business phone number to the client’s Messaging account (if they opted not to create one) and share your credit line with the client, which completes the onboarding process.

Note that if you use this method to create a WhatsApp account for a client, and the client accepts it, you must use your system token when accessing the client’s WhatsApp account and Messaging account (a [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens) will not work), and you must use the API to share your credit line with the client (it cannot be shared as part of the initiation or acceptance process).

## Initiating WhatsApp account creation

1. Access [Meta Business Suite⁠](https://business.facebook.com/).
2. If you have multiple business portfolios, select the appropriate portfolio using the dropdown menu at the top-left of the page.
3. Navigate to the **Settings** (gear icon) > **Accounts** \> **WhatsApp accounts** panel.
4. Click the blue **Add** dropdown button and select **Request a new WhatsApp Business account for a client**.
5. Complete the flow, filling out each field as appropriate.
6. Navigate to the **Settings** \> **Requests** \> **Other requests** panel and click the **Sent** tab and verify that your invitation has been sent to the client.
7. Instruct the client to accept the request. See [Client instructions](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation/#client-instructions) below for content you can send them.

## Onboarding clients

1. Listen for an **account\_update** webhook with the `event` property set to `PARTNER_ADDED` or `PARTNER_APP_INSTALLED`, or look for a developer notification or developer alert, indicating that the client has accepted your request.
2. If the client accepted your request, navigate to the **Settings** (gear icon) > **Accounts** \> **WhatsApp accounts** panel and confirm that you see the client’s WhatsApp account in the list of WhatsApp accounts.
3. If the WhatsApp account doesn’t have a business phone number, click the three-dot menu to the far right of the WhatsApp account’s name, select **Add phone number**, and complete the flow. Alternatively, you can [add a phone number programmatically](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/registering-phone-numbers) using the API.
4. [Share your credit line](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/share-and-revoke-credit-lines#alternate-method-for-sharing-your-credit-line) with the client.

This completes the onboarding process. You can now use your system token to provide WhatsApp messaging services to the client.

## Client instructions

Once you have confirmed that the invitation has been sent, instruct the client to review and accept the request in the Meta Business Suite. Invitations that have not been accepted within 90 days will be canceled automatically.

You can send them the following instructions:

1. _Access Meta Business Suite at [https://business.facebook.com⁠](https://business.facebook.com/)._
2. _If you have multiple business portfolios, select the appropriate portfolio using the dropdown menu at the top-left of the page._
3. _Navigate to the **Settings** (gear icon) > **Requests** \> **Other Requests** panel and click the **Received** tab._
4. _Locate the invitation and review its contents (or decline the invitation)._
5. _Add and verify a business phone number (optional)._
6. _Confirm the invitation._
7. _Navigate to the **Accounts** \> **WhatsApp account** panel and confirm that your WhatsApp account and Messaging account have been created and shared with your Solution Partner._

## Adding phone numbers

Once the client has shared their WhatsApp account and Messaging account with you, you can register a business phone number for the client in one of two ways:

- **Via WhatsApp Manager**: Navigate to the [**WhatsApp Manager** ⁠](https://business.facebook.com/latest/whatsapp_manager/) \> **Overview** panel and locate the WhatsApp account in the WhatsApp account section. Click the three-dot menu to the far right of the WhatsApp account’s name, click **Add phone number**, and complete the flow.
- **Via API**: See [Registering business phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/registering-phone-numbers).

Alternatively, you can instruct the client to add a number on their own using the WhatsApp Manager.

### Canceling invitations

To cancel an invitation that has not been accepted yet, navigate to the **Settings** (gear icon) > **Requests** panel and click the **Sent** tab. Locate the invitation and click its **Cancel** button.

### Payment methods

Clients cannot add their own payment method to a Messaging account created via the partner-initiated account creation process. You must use the API to [share your credit line](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/share-and-revoke-credit-lines#alternate-method-for-sharing-your-credit-line) with any client who accepts your creation request.

### Multi-Partner Solutions

If you are part of a [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions) (“MPS”), you can share a WhatsApp account and Messaging account created through the partner-initiated account creation process with other MPS participants after you have successfully [onboarded the client](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation/#onboarding-clients).

To share the WhatsApp account and Messaging account with other MPS participants, you have two options:

- **Recommended**: direct the client to your (or your partner’s) MPS-configured implementation of Embedded Signup, and instruct them to complete the flow using their existing WhatsApp account name, business portfolio, and business phone number.
- Use the API to [add the Messaging account to your MPS](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/adding-waba-to-mps).

## Account Sharing model

With the Account Sharing model, a client creates and grants access to their WhatsApp account and Messaging account to a partner using Embedded Signup.

When a client successfully completes a partner’s Embedded Signup flow, a WhatsApp account and a Messaging account are created under the client’s business portfolio (and are thus owned by the client) and a webhook is triggered, notifying the partner. The partner can then use the contents of the webhook and the client’s [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens) to onboard the client and provide message services via the API.

## Onboarding clients to the Account Sharing model

To onboard a client to the Account Sharing model, you must use Embedded Signup. See the [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) documentation to learn how to implement Embedded Signup, and how to onboard clients as a Solution Partner.

## On-Behalf-Of model

The On-Behalf-Of account ownership model has been deprecated and is no longer possible. See [On-Behalf-Of account ownership model deprecation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/obo-model-deprecation) for details.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *