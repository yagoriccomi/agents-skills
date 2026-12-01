<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens -->
WhatsApp Business Platform

Was this helpful?

# Access Tokens Guide

Updated: Sep 19, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens.md)

The platform supports the following access token types. The type you use depends on who uses your application, and whether you are a [partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview).

- If you are a **direct developer**, meaning only you or your business accesses your own data, use a [System User access token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#system-user-access-tokens).
- If you are a **Tech Provider**, use a [Business Integration System User access token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#business-integration-system-user-access-tokens).
- If you are a **solution partner**, use [System User access tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#system-user-access-tokens) to share your line of credit with newly onboarded customers, and [Business Integration System User access tokens](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#business-integration-system-user-access-tokens) for everything else.

## System user access tokens

System user access tokens (“system tokens”) represent you, your business, organization, or people within your business or organization. The main advantage of these tokens is that they are long-lived and can represent automated services within your business that don’t require any user input.

System tokens rely on system users. Most endpoints check if the user identified by the token has access to the queried resource. If the user doesn’t have access to the resource, the system rejects the request with [error code `200`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) (not to be confused with HTTP status code `200`).

System users can be [admins](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#admin-system-users) or [employees](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#employee-system-users).

### Admin system users

By default, admin system users have full access to all WhatsApp accounts (WAACs), Messaging accounts, and their assets owned by or shared with you or your business portfolio.

Admin system users are useful if your app needs access to all of the business portfolio’s assets, without having to manually grant business asset access to each asset whenever it is created, or shared with your business portfolio.

You can override an admin system user’s default business asset access by granting partial access per account. Grant it separately for each WhatsApp account and each Messaging account. See [Business Asset Access](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#business-asset-access) to learn how to set and override access.

### Employee system users

Employee system users must be granted access to the individual WhatsApp accounts and Messaging accounts that are owned by, or shared with, your business portfolio. If your app only needs access to a few accounts that you own, an employee system user should be sufficient.

Once created, you must grant **Partial** or **Full** [business asset access](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens/#business-asset-access) for **both** accounts the system user needs to work with: the **WhatsApp account** and the **Messaging account**. Access to the Messaging account alone is not sufficient.

How the grant is applied differs by surface:

- **API.** Granting business asset access on a Messaging account also applies that grant to the WhatsApp account it is linked to. This cascade exists because the WhatsApp account has no Graph API endpoints of its own yet. Treat it as interim behavior rather than something to depend on.
- **Meta Business Suite.** The panel does not cascade. Assign the system user to the WhatsApp account and to the Messaging account explicitly.

### Generate system user access tokens

To generate a system token, access the [**Business settings** ⁠](https://business.facebook.com/settings/) panel and then click **System Users**:

![Meta Business Suite Settings panel with System Users selected and no system users added yet, and both WhatsApp accounts and Messaging accounts listed under Accounts in the navigation](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/794502846_1616874183504563_7461946271710006227_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=RKgOJTrZaIQQ7kNvwGhpQge&_nc_oc=Adpb5_lmwRRDaqMkp8voE4bILvtOKEIUGJSQwWV_cVszpL6t-seSfJDRYEgSYvWz4xA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQRFxyVJHVHMBudHhQe8joGZU8n_cjE8f2z9zKOBvB0DAQ&oe=6B19014B)

Click the **+Add** button, and in the **Create system user** window that appears, enter a system user name and assign it an **Admin** or **Employee** role:

![Create system user dialog with name field and role selector](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/465150702_510049308508353_7881035250572985544_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=i6h5PlqwTTkQ7kNvwFmo7oj&_nc_oc=AdookCaL1iJWQ3nhH9o6UoWpE-l7Ar2txnbRTDzdbto7j6HmhFPEc0TrfNImmuP5zkA&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQRzlrJHaaMFGviBAxBV9UawURDA2EVBNYdJhgC-h5Yf3w&oe=6B18F24E)

Once you create the admin system user, it appears in the list of system users. Click the system user’s name to display the asset assignment overlay:

![System users list with a system user selected, showing the Assigned assets tab with no assets assigned and an Assign assets button, and both WhatsApp accounts and Messaging accounts listed under Accounts in the navigation](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/796854478_1616874180171230_1159559589681251183_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=lI3KXYn9PxAQ7kNvwEcUfSl&_nc_oc=Adr9TVTjO_iB4hwwzrsxUVZe_eTJ2xJr3Umi0hfrV2vj5WkEwV-Fr4UBLiiDahULTLg&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQRzZlFGSWXA2MFatWmjhXWMd8Q_sxNr-xt81Wp_tWBNBA&oe=6B191800)

Click the **Assign assets** button to display the **Select assets and assign permissions** window:

![Select assets and assign permissions dialog](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/465238023_523683013888319_4402098107854849013_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=HnuEOih4tngQ7kNvwHV0mqN&_nc_oc=AdrKlxqvXSG1UPycSbUZ8rjgDbRUlwHLO8zNaY8IlX_VkqEh6dU3I-ajRLrfOkg2rNY&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQQIgpt99wfLDCA2zi8lYBtYweZ7HaB4efb-TS1fZ0ZqIA&oe=6B190BFF)

Select your app and grant your system user the **Manage app** permission, then click the **Assign assets** button to confirm and dismiss the window.

Back in the **System Users** panel, reload the page to confirm that your system user has been granted **Full control** of your app. Granting the permissions may take a few minutes, so reload the page if your app doesn’t appear as an assigned asset. Once the asset has been assigned, it should look like this:

![System user with full control of app displayed](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/465048557_1084025226566535_5772232306997286547_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=4nRk9szAEYsQ7kNvwH44-7I&_nc_oc=AdrB3bWYs_8scJip7SWmRAfQqo9Z0FPFz3chaYIEPxnE2_JQ8BpZX8A9X-O223RtWCU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQSs6lRDtTrq5gDuCSE8dq9GqAAZcS3NdXJxukQRHhxn9w&oe=6B190158)

Once you see that your system user has been granted full control of your app, in the asset assignment overlay, click the **Generate token** button. In the window that appears, select your app, choose a token expiration preference, and assign your app these three Graph API permissions:

- `business_management`
- `whatsapp_business_management`
- `whatsapp_business_messaging`

You can search for `business` to find these permissions quickly:

![Token generation dialog showing business permissions search](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/465115001_533379429601225_2797461055613545929_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=YL2uaXRkgE0Q7kNvwEbOKVV&_nc_oc=Adrm3nMmckWbO6b5-XKSfYdaXhwT9h9AOHSlbF1fweKTGejd8t8kdSUL9FjF-ZWzZXk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQQUX-0VmkuWrGFMc1kxNu14pBiShhAEV1TggJIZgLx1cg&oe=6B191819)

Click the **Generate token** button and copy the token when it appears.

## Business integration system user access tokens

Business Integration System User access tokens (“business tokens”) are scoped to individual onboarded customers and should be used by Tech Providers and solution partners when accessing onboarded customer data.

These tokens are useful for apps that perform programmatic, automated actions on customer Messaging accounts, without having to rely on input from an app user, or requiring future re-authentication.

To generate a Business Integration System User access token, you must implement Embedded Signup (configured with Facebook Login for Businesses) and exchange the code returned to you when a customer completes the flow.

See [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) and [Business Integration System User access tokens](https://developers.facebook.com/documentation/facebook-login/facebook-login-for-business#business-integration-system-user-access-tokens) to learn more about these tokens and how to generate them.

## User access tokens

Although User access tokens are supported and can be used by all app developers, you typically only use them when you first use the App Dashboard to [send your first test message](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started). As you develop your app, however, you switch to a System User access token (and eventually a Business Integration System User access token, if you are a Tech Provider or a partner). This is because user access tokens expire quickly, so you have to keep generating a new one every few hours.

There are several ways to generate a User access token:

- Access the **App Dashboard** \> **WhatsApp** \> **API setup** panel. This panel always generates a new User access token whenever you visit it. The token is automatically scoped to your user, since you are signed into your developer account when you access the panel.
- Use [Graph API Explorer](https://developers.facebook.com/tools/explorer).
- Implement [Facebook Login](https://developers.facebook.com/documentation/facebook-login).

## Use tokens in requests

When making API requests, include your token in an authorization request header, preceded by `Bearer`. For example:

```
curl 'https://graph.facebook.com/v27.0/102290129340398/message_templates' \
-H 'Authorization: Bearer EAAJB...'
```

## Token format

Access tokens are opaque strings. A full token looks like this:

```
<ACCESS_TOKEN>
```

Tokens can vary in length, and their internal structure and characteristics can change over time. Do not parse, decode, or make assumptions about the format of an access token — treat it as an opaque string. Use a variable-length data type without a specific maximum size to store access tokens.

## Business asset access

After creating a system user, you must set business asset access levels. Many endpoints require the system user whose token is included in API requests to have either **Partial** or **Full** business asset access to both the **WhatsApp account** and the **Messaging account** being queried (or their assets). If the system user doesn’t have this access, these endpoints return [error code `200`](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes) (not to be confused with HTTP status code `200`).

Granting access on a Messaging account through the API also applies the grant to the WhatsApp account linked to it. Meta Business Suite does not do this — there, assign the system user to each account explicitly. The cascade is interim behavior that exists only until the WhatsApp account has API endpoints of its own, so do not build on it.

If you set a system user’s business asset access on a WhatsApp account or Messaging account to **Partial** access, you can further restrict access to certain assets or actions on that account. For example, if you have a large business and want a certain department to only have read access to a Messaging account’s template data and a WhatsApp account’s business phone number data, you could create a system user for that department and set granular access to view only for that data.

To set business asset access, follow these steps for the WhatsApp account, then repeat them for the Messaging account:

1. Sign into [Meta Business Suite⁠](https://business.facebook.com/).
2. Locate your business portfolio in the dropdown menu at the top of the page and click its **Settings** (gear) icon.
3. Navigate to **Accounts** \> **WhatsApp accounts**, or **Accounts** \> **Messaging accounts**.
4. Select the appropriate account.
5. Select the **People** subtab.
6. Click the **+Add people** button.
7. Select the appropriate system user and assign appropriate access levels on the account.

![Manage assignments dialog for a WhatsApp account, with Partial access toggles for phone numbers and messages and a Full access toggle for everything](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/819572762_1616874176837897_1663619922019077117_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Jya6M1r5im0Q7kNvwG0TRBM&_nc_oc=AdrPz5k2tV8Axb9LbSkmYFiFg5KHih3fsYK3513t_3he-4LObedSYVgcy9qpzWeFxg0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQRcGQmqu-ajVfG0n5zUmm1tfme-xB1iqD5pLxOwSB7ARA&oe=6B1905F6)

![Manage assignments dialog for a Messaging account, with Partial access toggles for message templates and a Full access toggle for everything](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/819131496_1616874093504572_8340272543147166304_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=HYLSZltOcokQ7kNvwGoTY3j&_nc_oc=AdqJ5q3tPM1gkCMeju4DLo30yoWkyICQGhiruGHVdVNFZ6Dk0X7R4EIhWPvCkpbSL6U&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=de6zn8V_P0zrWsAk0SqgRg&_nc_ss=7b289&oh=00_AQSqBpKMGAss08thK0xRiz3EEC-ZPsYTJPMzPYutstdWpg&oe=6B19207A)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *