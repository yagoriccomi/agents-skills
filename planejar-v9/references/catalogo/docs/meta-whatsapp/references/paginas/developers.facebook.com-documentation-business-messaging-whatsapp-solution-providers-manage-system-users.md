<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-system-users -->
WhatsApp Business Platform

Was this helpful?

# Manage System Users

Updated: Jun 16, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-system-users.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

Adding your System User to shared WhatsApp accounts and Messaging accounts allows you to programmatically manage the accounts. This guide covers actions Solution Partners may need to perform to manage their system users.

You must grant business asset access for **both** accounts the system user needs to work with: the **WhatsApp account** and the **Messaging account**. Access to the Messaging account alone is not sufficient. How the grant is applied differs by surface:

- **API.** Granting business asset access on a Messaging account also applies that grant to the WhatsApp account it is linked to. This cascade exists because the WhatsApp account has no Graph API endpoints of its own yet. Treat it as interim behavior rather than something to depend on.
- **Meta Business Suite.** The panel does not cascade. Assign the system user to the WhatsApp account and to the Messaging account explicitly.

See [Access Tokens, Business asset access](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-asset-access) for how to set access levels.

For help creating a system user and generating your system user access token, see [Access Tokens, System User access tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens).

## Retrieve system user IDs

You can cache the System User IDs for future use.

### Request

```
curl -i -X GET "https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/system_users
  ?access_token=<SYSTEM_USER_ACCESS_TOKEN>"
```

To find the ID of a business, go to [**Business Manager** ⁠](https://business.facebook.com/) \> **Business Settings** \> **Business Info**. There, you will see information about the business, including the ID.

### Response

```
{
  "data": [\
    {\
      "id": "1972555232742222",\
      "name": "My System User",\
      "role": "EMPLOYEE"\
    }\
  ]
}
```

## Add system users to a WhatsApp account and Messaging account

For this API call, **you need to use the access token of a System User with admin permissions**.

### Request syntax

In the following example, use the ID for the assigned Messaging account.

```
curl -i -X POST "https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/assigned_users
  ?user=<ASSIGNED_USER_ID>
  &tasks=['<ASSIGNED_USERS_TASKS_AND_PERMISSIONS>']
  &access_token=<SYSTEM_USER_ACCESS_TOKEN>"
```

To find the ID of a Messaging account, go to [**Business Manager** ⁠](https://business.facebook.com/) \> **Business Settings** \> **Accounts** \> **WhatsApp Business Accounts**. Find the account you want to use and click on it. A panel opens, with information about the account, including the ID.

For the `<ASSIGNED_USER_ID>`, use the system user ID returned from [your `/<WHATSAPP_BUSINESS_ACCOUNT_ID>/system_users` call](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/manage-system-users/#retrieve-system-user-ids).

### Permissions

| Name | Description |
| --- | --- |
| `MANAGE` | Provides admin access.<br>Users can have admin access on a WhatsApp account and Messaging account that are shared with Admin permissions.<br>Note: If you are a Solution Partner trying to add a user to a WhatsApp account and Messaging account that are shared with you via a [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions), then you would need to account for the following scenarios:<br>- If you are not granted `MESSAGING` permission on the solution, then you need to decide which granular tasks you need when adding the user to the shared WhatsApp account and Messaging account: `DEVELOP`, `MANAGE_TEMPLATES`, `MANAGE_PHONE`, `VIEW_COST`, `MANAGE_EXTENSIONS`, `VIEW_PHONE_ASSETS`, `MANAGE_PHONE_ASSETS`, `VIEW_TEMPLATES`, `VIEW_INSIGHTS`, `MANAGE_USERS`, `MANAGE_BILLING`.<br>- In such scenario, also note that `MANAGE_BILLING` is needed for sharing Line of Credit.<br>- MANAGE will only work if you are given full access on the solution i.e. including `MESSAGING`. |
| `DEVELOP` | Provides developer access.<br>Users can have developer access on a WhatsApp account and Messaging account that are shared with Standard permissions. |

### Response

```
{
  "success": true
}
```

## Retrieve assigned users

You can fetch the assigned users of the Messaging account to verify that the user was added. This is not a required step but helps with validation.

### Request syntax

In the following example, use the ID for the assigned Messaging account.

```
curl -i -X GET "https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_ACCOUNT_ID>/assigned_users
  ?business=<WHATSAPP_BUSINESS_ACCOUNT_ID>
  &access_token=<SYSTEM_USER_ACCESS_TOKEN>"
```

### Response

```
{
  "data": [\
    {\
      "id": "1972385232742142",\
      "name": "Anna Flex",\
      "tasks": [\
        "MANAGE"\
      ]\
    },\
    {\
      "id": "1972385232752545",\
      "name": "Jasper Brown",\
      "tasks": [\
        "DEVELOP"\
      ]\
    }\
  ]
}
```

## See also

- Reference: [WhatsApp Business account](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *