<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/adding-waba-to-mps -->
WhatsApp Business Platform

Was this helpful?

# Adding an account to a Multi-Partner Solution

Updated: Aug 12, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/adding-waba-to-mps.md)

If you are a Solution Partner and are part of an active [multi-partner solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions), you can designate a Messaging account as _eligible_ for the solution (the “destination solution”). This sends a Meta Business Suite request to the client who owns the Messaging account. The client can then use the Meta Business Suite to accept and confirm the request.

Confirmation associates the Messaging account with the destination solution, thereby granting permissions (already defined on the destination solution) to any Tech Providers who are part of it.

If you’re unsure of the Messaging account’s ownership model, request the `ownership_type` field on the Messaging account ID. A value of `ON_BEHALF_OF` indicates you own the Messaging account, while `CLIENT_OWNED` indicates that your client owns the Messaging account.

## Requirements

- The Messaging account must have been onboarded by you.
- The Messaging account cannot already be part of an existing active solution.
- The destination solution must be in an active state.

## Step 1: Designate the Messaging account as solution eligible

Use the [POST /<WHATSAPP\_BUSINESS\_ACCOUNT>/set\_solution\_migration\_intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/set-solution-migration-intent-api#Creating) endpoint to tag the business customer’s Messaging account for migration. This generates a [migration intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api), which indicates your intent to migrate the Messaging account.

### Request

```
curl 'https://graph.facebook.com/<API_VERSION>/<WABA_ID>/set_solution_migration_intent' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <BUSINESS_TOKEN>' \
-d '
{
  "solution_id": "<DESTINATION_MULTI-PARTNER_SOLUTION_ID>"
}'
```

### Response

Upon success:

```
{
  "id": "<MIGRATION_INTENT_ID>"
}
```

In addition, Meta sends a confirmation request to the client who owns the Messaging account.

## Step 2: Instruct the client to confirm

Instruct your client to use the Meta Business Suite to accept and confirm the solution partner access request.

You can send the client the following instructions:

1. _Go to [https://business.facebook.com/settings/requests/⁠](https://business.facebook.com/settings/requests/) and log into your account._
2. _If you have multiple business portfolios, you will be presented with all of them. Click the portfolio that contains your Messaging account._
3. _In the Received tab, locate the request and complete the flow._

![Meta Business Suite Settings page showing the Requests section with the Received tab selected and an empty Received state](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/462915752_507468075535116_983106198479012193_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7gdq5D7qWOcQ7kNvwEooNsa&_nc_oc=Adry9MJ5aQdnm4XHKI3Dk7mCMR38hmSNgmzQpThArK3834tKL-0zYL8TF08Bvv3SHbI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=8NU0HHBbKrW0uGavqqEAMw&_nc_ss=7b289&oh=00_AQTnJbRyz28br3Ru4RbDZRbb8i1QnfqTCCBI7TeHuoZvcA&oe=6B18AEEA)

Note that if your client does not complete this step within 90 days, acceptance and confirmation will happen automatically.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *