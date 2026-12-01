<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-customers-off-solutions-via-embedded-signup -->
WhatsApp Business Platform

Was this helpful?

# Migrating customers off of a Multi-Partner Solution using Embedded Signup

Updated: Aug 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-customers-off-solutions-via-embedded-signup.md)

If you are a Tech Provider, you can migrate a client off of a [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions) by instructing them to unshare their Messaging account and WhatsApp account and complete [your implementation of Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation). Once migrated, you can provide messaging services to the client independently.

Migrating a customer off of a solution via Embedded Signup does not require business phone number reverification. Skipping reverification eliminates downtime.

Note that as part of the process, your client may choose to create a new Messaging account. If they do, you can duplicate the templates from their old (“source”) Messaging account in their new destination Messaging account. See [Templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-customers-off-solutions-via-embedded-signup/#templates) below for an explanation of template duplication behavior.

## Requirements

Your app must already be approved for advanced access for the **whatsapp\_business\_management** permission.

## Templates

Templates are not duplicated automatically in this flow. You must duplicate them yourself using the Template Migration API, as described in Step 5 below. Duplicated templates are initially granted the same status as their source counterparts.

After duplication however, templates are re-checked to ensure they are correctly categorized according to our [guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing). This may result in some duplicated templates having their `status` set to `REJECTED`.

Only templates with both a `status` of `APPROVED` and `quality_score` of `GREEN` are eligible for duplication. If the destination Messaging account cannot accommodate all of the new templates, we will duplicate as many as we can until the destination Messaging account’s template limit has been reached. Unduplicated templates must be re-created and submitted for approval if they are to be used by the destination Messaging account.

Note that **template quality ratings are not duplicated**. All duplicated templates will start with an `UNKNOWN` rating. This rating will remain for the first 24 hours, after which a new rating will be generated if sufficient data is available.

## Billing

Messages delivered before migration is complete are charged to the old Solution Partner. Undelivered messages sent before migration is complete will be charged to the old Solution Partner if they are delivered after migration is complete.

Messages delivered after migration is complete are charged to the business customer.

## Step 1: Instruct the customer to unshare their Messaging account and WhatsApp account

Instruct the customer to use the Meta Business Suite to unshare their Messaging account and WhatsApp account with your app. Ask them to:

1. _Access Meta Business Suite’s **Business settings** panel at [https://business.facebook.com/settings/⁠](https://business.facebook.com/settings/)._
2. _Navigate to **Messaging Accounts**._
3. _Unshare the Tech Provider app from the Messaging account intended for migration._
4. _Navigate to **WhatsApp Accounts**._
5. _Unshare the Tech Provider app from the WhatsApp account associated with the phone number._

## Step 2: Instruct the customer to complete Embedded Signup and add a payment method

Send the client a link to your implementation of Embedded Signup and instruct them to complete the flow in order to accept the request and add a payment method.

You can provide the client with these instructions:

1. _In the [business portfolio screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#business-portfolio-screen), enter your existing business portfolio name._
2. _In the [WhatsApp account selection screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#business-asset-selection-screen), choose the existing WhatsApp account._
3. _In the [phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen), enter your existing business phone number._

Until the client adds a payment method, they will be unable to use your app to send template messages to their own customers, so instruct the client to add a payment method after completing the flow.

You can send them the [Add a credit card to your WhatsApp Business Platform account⁠](https://www.facebook.com/business/help/488291839463771) Help Center article, which explains how to add a payment method to the newly created Messaging account.

## Step 3: Exchange the token code for a business token

Use the **GET /oauth/access\_token** endpoint to exchange the token code [returned](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#response-callback) by Embedded Signup for a business integration system user access token (“business token”).

### Request

```
curl --get 'https://graph.facebook.com/v21.0/oauth/access_token' \
-d 'client_id=<APP_ID>' \
-d 'client_secret=<APP_SECRET>' \
-d 'code=<CODE>'
```

### Response

Upon success:

```
{
  "access_token": "<BUSINESS_TOKEN>",
  "token_type": "bearer"
}
```

## Step 4: Subscribe to webhooks on the customer’s Messaging account

Use the [POST /<WABA\_ID>/subscribed\_apps](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/subscribed-apps-api#post-version-waba-id-subscribed-apps) endpoint to subscribe your app to webhooks on the business customer’s Messaging account. If you want the customer’s webhooks to be sent to a different callback URL than the one set on your app, you have multiple [webhook override](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/override) options.

### Request

```
curl -X POST 'https://graph.facebook.com/<API_VERSION>/<WABA_ID>/subscribed_apps' \
-H 'Authorization: Bearer <ACCESS_TOKEN>'
```

### Response

Upon success:

```
{
  "success": true
}
```

## Step 5: Use the Template Migration API to migrate templates to the newly created Messaging account

After the customer completes Embedded Signup and a new destination Messaging account has been created, migrate templates from the source Messaging account to the newly created destination Messaging account using the [Template Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-migration).

Before calling the API, make sure you have:

- The source Messaging account ID, which is the account being migrated from.
- The destination Messaging account ID, which is the account created by Embedded Signup.
- A valid access token with the permissions required by the [Template Migration API](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-migration).

Call the API to duplicate the templates from the source Messaging account in the destination Messaging account.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *