<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-wabas-among-solutions-via-meta-business-suite -->
WhatsApp Business Platform

Was this helpful?

# Migrate customers via Meta Business Suite - WhatsApp

Updated: Aug 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-wabas-among-solutions-via-meta-business-suite.md)

You can use the API and the Meta Business Suite’s **Business settings** panel to migrate a client’s Messaging account from one [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions) (the “source solution”) to another (the “destination solution”).

As part of this process, a new Messaging account will be created for the client, templates within the source Messaging account will be duplicated in the destination Messaging account, and access to the Messaging account and its assets will be granted to the destination solution’s Solution Partner.

Note that both you and the destination solution’s Solution Partner must perform one or more API requests to complete the process.

## Requirements

Your app (or apps, if you are using separate apps) used to create or accept each solution must be associated with the same business portfolio, and the destination solution must be in an active state.

## Templates

Templates are automatically duplicated in the destination Messaging account and initially granted the same status as their source counterparts.

After duplication however, templates are re-checked to ensure they are correctly categorized according to our [guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing). This may result in some duplicated templates having their `status` set to `REJECTED`.

Only templates with both a `status` of `APPROVED` and `quality_score` of `GREEN` are eligible for duplication. If the destination Messaging account cannot accommodate all of the new templates, we will duplicate as many as we can until the destination Messaging account’s template limit has been reached. Unduplicated templates must be re-created and submitted for approval if they are to be used by the destination Messaging account.

Note that **template quality ratings are not duplicated**. All duplicated templates will start with an `UNKNOWN` rating. This rating will remain for the first 24 hours, after which a new rating will be generated if sufficient data is available.

## Billing

Messages delivered before migration is complete are charged to the old Solution Partner. Undelivered messages sent before migration is complete will be charged to the old Solution Partner if they are delivered after migration is complete.

Messages delivered after migration is complete are charged to the business customer.

## Tech Provider steps

### Step 1: Tag the customer’s Messaging account for migration

Use the [POST /<WHATSAPP\_BUSINESS\_ACCOUNT>/set\_solution\_migration\_intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/set-solution-migration-intent-api#Creating) endpoint to tag the business customer’s Messaging account for migration. This generates a [migration intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api), which indicates your intent to migrate the Messaging account.

#### Request

```
curl 'https://graph.facebook.com/<API_VERSION>/<WABA_ID>/set_solution_migration_intent' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <BUSINESS_TOKEN>' \
-d '
{
  "solution_id": "<DESTINATION_MULTI-PARTNER_SOLUTION_ID>"
}'
```

#### Response

Upon success:

```
{
  "id": "<MIGRATION_INTENT_ID>"
}
```

Capture the migration intent ID.

### Step 2: Send the migration intent ID to your Solution Partner

Send the migration intent ID you just captured to the Solution Partner of your destination solution. They will need this ID to determine if the customer has accepted the migration request.

### Step 3: Instruct the customer to unshare their Messaging account and WhatsApp account

Instruct the customer to use the Meta Business Suite to unshare their Messaging account and WhatsApp account with your app. Ask them to:

1. _Access Meta Business Suite’s **Business settings** panel at [https://business.facebook.com/settings/⁠](https://business.facebook.com/settings/)._
2. _Navigate to **Messaging Accounts**._
3. _Unshare the Tech Provider app from the Messaging account intended for migration._
4. _Navigate to **WhatsApp Accounts**._
5. _Unshare the Tech Provider app from the WhatsApp account associated with the phone number._

### Step 4: Instruct the customer to accept the request

Instruct the customer to use the Meta Business Suite to review and accept the request. You can provide them with these instructions:

1. _Access Meta Business Suite’s **Business settings** panel at [https://business.facebook.com/settings/⁠](https://business.facebook.com/settings/)._
2. _Navigate to **Requests** \> **Received**._
3. _Locate the request and click the **Review** button._
4. _Complete the flow._

![Meta Business Suite Settings Requests panel showing a pending Tech Provider partner access request to a Messaging account, with a Review button](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/775243679_1586962773162371_6440425947940102464_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=PfrknEIcJlAQ7kNvwFVr8Wa&_nc_oc=AdrzOXG9NDcfDKIFJCWCppoxLvSYcUoXbkOHL1987XqtEqX9K67r0mJoyeHdOS_5OAk&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=WY6OgOYrZLR8yEb5_UMu8Q&_nc_ss=7b289&oh=00_AQRUVKUJdrfwH3cdpAVqtYRHIkdgwf48XTxl2gqMtmjSmw&oe=6B17C33E)

When the customer completes this step, an [account\_update webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-webhooks#onboarded-business-customer) indicating that a customer has been onboarded will be triggered and sent to both you and the destination solution’s Solution Partner.

Note that an email from **WhatsApp for Business** (notification@facebookmail.com) will also be sent to anyone who has admin access on the Messaging account, requesting review and acceptance of the request. The button in the email just loads the Business settings panel in a new window, so any Messaging account admin can review and accept the request.

## Solution Partner steps

### Step 1: Get the customer’s business token

Use the [GET /<SOLUTION\_ID>/access\_token](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-solution/access-token-api#Reading) endpoint and request the `business_id` parameter to get an onboarded business customer’s [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens).

#### Request

```
curl 'https://graph.facebook.com/<API_VERSION>/<SOLUTION_ID>/access_token?business_id=<CUSTOMER_BUSINESS_PORTFOLIO_ID>' \
-H 'Authorization: Bearer <SYSTEM_TOKEN>'
```

The customer’s business portfolio ID is included in the [account\_update webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-webhooks#onboarded-business-customer) triggered when the customer accepts the migration intent.

#### Response

Upon success:

```
{
  "data": [\
    {\
      "access_token": "<CUSTOMER_BUSINESS_TOKEN>"\
    }\
  ]
}
```

### Step 2: Get the status of the migration intent

Use the [Migration Intent API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account-migration-intent/migration-intent-details-api#get-version-migration-intent-id) to get the status of the migration intent that the Tech Provider created. Your Tech Provider should provide you with this ID.

#### Request

```
curl 'https://graph.facebook.com/<API_VERSION>/<MIGRATION_INTENT_ID>' \
-H 'Authorization: Bearer <BUSINESS_TOKEN>'
```

#### Response

Upon success:

```
{
  "solution": {
    "name": "<DESTINATION_SOLUTION_NAME>",
    "status": "<DESTINATION_SOLUTION_STATUS>",
    "status_for_pending_request": "<DESTINATION_SOLUTION_PENDING_REQUEST_STATUS>",
    "id": "<DESTINATION_SOLUTION_ID>"
  },
  "status": "<MIGRATION_INTENT_STATUS>",
  "destination_waba": {
    "id": "<BUSINESS_CUSTOMER_WABA_ID>",
    "name": "<BUSINESS_CUSTOMER_WABA_NAME>",
    "currency": "<BUSINESS_CUSTOMER_WABA_CURRENCY>",
    "timezone_id": "<BUSINESS_CUSTOMER_WABA_TIMEZONE>",
    "business_type": "ent",
    "message_template_namespace": "<BUSINESS_CUSTOMER_WABA_TEMPLATE_NAMESPACE>"
  },
  "id": "<MIGRATION_INTENT_ID>"
}
```

If `<MIGRATION_INTENT_STATUS>` is `ACCEPTED`, it means the customer has reviewed and accepted the migration intent and you can proceed to the next step. **If it’s any other value, do not proceed.**

Note that when a customer accepts the migration intent in the Meta Business Suite, an [account\_update webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-webhooks#onboarded-business-customer) is triggered with `status` set to `PARTNER_ADDED`. Although the webhook won’t tell if the customer onboarded via the Meta Business Suite, perform this query when you receive one of these webhooks.

### Step 3: Subscribe to webhooks on the customer’s Messaging account

Use the [POST /<WABA\_ID>/subscribed\_apps](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/subscribed-apps-api#post-version-waba-id-subscribed-apps) endpoint to subscribe your app to webhooks on the business customer’s Messaging account. If you want the customer’s webhooks to be sent to a different callback URL than the one set on your app, you have multiple [webhook override](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/override) options.

Note that `<WABA_ID>` should be the customer’s **destination** Messaging account ID.

#### Request

```
curl -X POST 'https://graph.facebook.com/<API_VERSION>/<WABA_ID>/subscribed_apps' \
-H 'Authorization: Bearer <ACCESS_TOKEN>'
```

#### Response

Upon success:

```
{
  "success": true
}
```

### Step 4: Share your credit line with the customer

We are currently testing new steps for sharing your credit line with onboarded clients. These steps will eventually replace this step, so if you wish to implement these steps now, see [Alternate method for sharing your credit line](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/share-and-revoke-credit-lines#alternate-method-for-sharing-your-credit-line).

Use the [Credit Sharing API](https://developers.facebook.com/docs/marketing-api/reference/extended-credit/whatsapp_credit_sharing_and_attach) to share your credit line with an onboarded client.

#### Request

```
curl -X POST 'https://graph.facebook.com/<API_VERSION>/<EXTENDED_CREDIT_LINE_ID>/whatsapp_credit_sharing_and_attach?waba_currency=<CUSTOMER_BUSINESS_CURRENCY>&waba_id=<CUSTOMER_WABA_ID>' \
-H 'Authorization: Bearer <SYSTEM_TOKEN>'
```

Note that `<CUSTOMER_WABA_ID>` should be the customer’s **destination** Messaging account ID.

#### Response

Upon success:

```
{
  "allocation_config_id": "<ALLOCATION_CONFIGURATION_ID>",
  "waba_id": "<CUSTOMER_WABA_ID>"
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *