<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sandbox -->
WhatsApp Business Platform

Was this helpful?

# Set Up a Sandbox Account for Calling

Updated: Oct 28, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sandbox.md)

Sandbox accounts are only available to Tech Partners.

To test calling, you must claim your sandbox account with the **Cloud API and Calling** feature. The **Cloud API and Calling** option is only available to businesses that are enabled for the calling sandbox.

## Overview

A WhatsApp sandbox account is a mock Messaging account that you can use to test your Calling API integration. Use a calling sandbox account to test the following features:

- Initiate and receive calls using the Calling API
- Validate calling webhook events
- Simulate onboarding flows without creating real business assets

## Sandbox account calling limits

The following table outlines the calling limits for sandbox accounts. These limits are subject to change.

| Limit | Description | Production number limit | Public test number limit |
| --- | --- | --- | --- |
| Connected call limit | Number of calls a business can make on approved permissions. | 100 connected calls per 24 hrs | No change |
| Call Permission Request message limits | Limits the number of call permission request messages that can be sent to the same consumer | 1 request per day<br>2 requests per week | 25 requests per day<br>100 requests per week |
| Unanswered call limits | When the user rejects or misses a business-initiated call. | Nudge on 2 consecutive unanswered calls<br>Revoke permission on 4 consecutive unanswered calls | Nudge on 5 consecutive unanswered calls<br>Revoke on 10 consecutive unanswered calls |
| Temporary call duration | Duration a business can call the user after the user approves permission. | 7 days | No change |

## Set up a sandbox account

### Step 1. Claim a sandbox account

1. In the [App Dashboard](https://developers.facebook.com/apps), navigate to your app, then select **WhatsApp** \> **Partner Tools** in the sidebar.
2. In the **Test integrations** section, find the **Claim a sandbox account** card.
3. In the **Features** dropdown, select **Cloud API and Calling**.
4. Click **Claim sandbox account**.

You must select **Cloud API and Calling** when you claim your sandbox account. A sandbox account claimed with a different feature doesn’t include the calling setup. You can only have one sandbox account at a time, so if you already claimed a sandbox account with a different feature, delete it and claim a new one.

If **Cloud API and Calling** doesn’t appear in the **Features** dropdown, the calling sandbox isn’t enabled for your business yet.

For more information about claiming sandbox accounts, see [Embedded Signup Overview — Claiming sandbox accounts](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview#claiming-sandbox-accounts).

### Step 2. Obtain credentials and identifiers for your sandbox account

01. In the [App Dashboard](https://developers.facebook.com/apps), navigate to your app, then select **WhatsApp** \> **Embedded Signup Builder** in the sidebar.

    - **Note: Keep this tab open and available as you will use it multiple times throughout this process.**
02. Ensure that the **Features** dropdown is empty, then click **Login with Facebook**.
03. A popup with the Embedded Signup experience will show. Under **Business portfolio** select **Sandbox Business**.
04. Fill in the rest of the required information, then click **Next**.
05. On the next screen, in the **Create or Select a WhatsApp Business Profile** dropdown, select **Test Number**.
06. Once the login flow is complete, in the **Exchange Token** section, click **Get Token**.

    - **Note: Retain this token for future sandbox account API use.**
07. In the **Fetch Shared WhatsApp Business account** section, click **Fetch WABA details**.
08. Under **WhatsApp Business account field**, copy the **Value** for the `id` row.

    - **Note: Retain this ID since it is the Messaging account ID for the sandbox account.**
09. In the **Fetch phone numbers** section, click **Fetch phone numbers**.
10. Under **ID**, copy the value.

    - **Note: Retain this ID since it is the phone number ID for your sandbox account test phone number.**

### Step 3. Register your test phone number and subscribe to your Messaging account

### Prerequisites

_Ensure that you have the following information from the previous steps:_

- _Your sandbox account token string_
- _Your sandbox Messaging account ID_
  - **Note: This is the same value as the sandbox WABA ID — the steps below use the `YOUR_SANDBOX_WABA_ID` placeholder for it, as the endpoint parameter name is unchanged.**
- _Your test phone number ID_

To complete these next steps, you will use the [Graph API Explorer tool](https://developers.facebook.com/tools/explorer/).

- **Note: Keep this window open as you will use the configuration you created again in later steps in this guide.**

1. Navigate to the [Graph API Explorer tool](https://developers.facebook.com/tools/explorer/).
2. Ensure you are on the latest version of the API.
3. Click **Generate Access Token** and follow the prompts.
4. Under **Permissions**, add the `whatsapp_business_management` and `whatsapp_business_messaging` permissions.
5. In the endpoint builder, enter `/<YOUR_SANDBOX_WABA_ID>/subscribed_apps`, then click **Submit**.

```
{
  "success": true
}
```

1. Next, register your test phone number by entering `/<YOUR_SANDBOX_TEST_PHONE_NUMBER_ID>/register` in the endpoint builder.
2. In the left sidebar, click JSON, then enter the following JSON body, then click Submit:

```
{
  "messaging_product": "whatsapp",
  "pin": "123456"
}
```

1. You should receive a standard `success` response:

```
{
  "success": true
}
```

### Step 4. Test your messaging functionality

Your sandbox test phone number can only exchange messages and calls with phone numbers on its recipient list. Add the phone number of your test device to the recipient list before you send a message or test calling:

1. In the [App Dashboard](https://developers.facebook.com/apps), navigate to your app, then select **WhatsApp** \> **Partner Tools** in the sidebar.
2. In the sandbox account card, under **Add a recipient phone number**, click **Select a recipient phone number**, then click **Manage phone number list**.
3. Follow the prompts to add the phone number of your test device, and enter the verification code you receive.

You can add up to 5 recipient phone numbers.

If you get the error `(#131030) Recipient phone number not in allowed list`, the phone number you are sending to isn’t on the recipient list for your sandbox test phone number. Add it as described in the previous steps, then try again.

After you add your recipient phone number, send a test message:

1. In the [Graph API Explorer tool](https://developers.facebook.com/tools/explorer/), enter `/<YOUR_SANDBOX_TEST_PHONE_NUMBER_ID>/messages` in the endpoint builder.
2. In the left sidebar, click **JSON**, then enter the following JSON body, then click **Submit**:

```
{
  "messaging_product": "whatsapp",
  "to": "YOUR_NUMBER", // Replace this value with phone number of your device.
  "recipient": "US.13491208655302741918",
  "type": "template",
  "template": {
    "name": "hello_world",
    "language": { "code": "en_US" }
  }
}
```

**Usernames and business-scoped user IDs:** The `recipient` field lets you identify the WhatsApp user by their BSUID instead of, or in addition to, their phone number in `to`. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

1. You will receive a response with a `"message_status": "accepted"` value, and you should receive a text message on your device.

### Step 5. Configure webhooks and permissions

- Navigate to the [App Dashboard](https://developers.facebook.com/apps).
- Click the app you are using with WhatsApp.
- Select **Use cases** (pencil icon) from the sidebar.
- Under **Connect with customers through WhatsApp**, click **Customize**.
- In the left sidebar, click **Configuration**.
- Under **Callback URL**, add the callback URL for your webhook server.

  - If you do not have a webhook server, you can follow our [instructions to create a test webhook server](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/set-up-whatsapp-echo-bot).
- Under **Verify token**, add an arbitrary verification string.
- Click **Verify and save**.
- On the next page, in the **Select product** dropdown, click **WhatsApp Business Account**.
- Under **Webhook fields**, in the **calls** row, click the toggle button to subscribe to the `calls` webhook field.

### Finish: Enable calling features on your test phone number

1. In the [Graph API Explorer tool](https://developers.facebook.com/tools/explorer/), enter `/<YOUR_SANDBOX_TEST_PHONE_NUMBER_ID>/settings` in the endpoint builder.
2. In the left sidebar, click **JSON**, then enter the following JSON body, then click **Submit**:

```
{
  "calling": {
    "status": "ENABLED",
    "call_icon_visibility": "DEFAULT",
    "callback_permission_status": "ENABLED"
  }
}
```

1. You should receive a standard `success` response:

```
{
  "success": true
}
```

1. Finally, under **Access Token**, copy the access token down for future use.

   - **Note: Retain this access token as you will use it to make API calls for testing your Calling API integration.**

## Test business-initiated calling

Before you can test business-initiated calls (BIC), the phone number of your test device must be on the recipient list for your sandbox test phone number (see [Step 4](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sandbox#step-4-test-your-messaging-functionality)), and you must provide user calling permissions to your sandbox account.

You can do this on the client device you are using for testing:

1. On your client device, open WhatsApp.
2. Navigate to the message thread you have with your sandbox business phone number.
3. At the top of the screen, tap the sandbox business phone number.
4. Scroll down and tap **Business Calling Permission**.
5. Tap **Allow calls**.

You can now use your Calling API integration to call the client device and test your integration.

[Learn more about business-initiated calls.](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls)

## Test user-initiated calling

You can test user-initiated calls (UIC) on the client device you are using for testing. The phone number of the device must be on the recipient list for your sandbox test phone number (see [Step 4](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sandbox#step-4-test-your-messaging-functionality)):

1. On your client device, open WhatsApp.
2. Navigate to the message thread you have with your sandbox business phone number.
3. Tap the phone icon at the top of the screen to call the sandbox business phone number.
4. Confirm a successful call connection.

[Learn more about user-initiated calls.](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-initiated-calls)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *