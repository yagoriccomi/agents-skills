<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation -->
WhatsApp Business Platform

Was this helpful?

# Implementation

Updated: Oct 27, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

This document explains how to implement Embedded Signup v4 and capture the data it generates to [onboard business customers](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#onboarding-business-customers) onto the WhatsApp Business Platform.

## Before you start

- You must already be a [Solution Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/get-started-for-solution-partners) or [Tech Provider](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/get-started-for-tech-providers).
- If your business customers will be using your app to send and receive messages, you should already know how to use the API to send and receive messages using your own WhatsApp Business account and business phone numbers. You should also know how to create and manage templates. In addition, you should have a webhooks callback endpoint properly set up to digest webhooks.
- You must be subscribed to the [account\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) webhook, as this webhook is triggered whenever a customer successfully completes the Embedded Signup flow, and contains their business information that you will need.
- If you are a Solution Partner, you must already have a [line of credit⁠](https://www.facebook.com/business/help/1684730811624773?id=2129163877102343).
- The server where you will be hosting Embedded Signup must have a valid SSL certificate.

## Step 1: Add allowed domains

Load your app in the [App Dashboard](https://developers.facebook.com/apps) and navigate to **Facebook Login for Business** \> **Settings** \> **Client OAuth settings**:

![Client OAuth settings panel with toggles for Client OAuth login, Web OAuth login, Enforce HTTPS, and Strict Mode, plus Valid OAuth redirect URIs and Allowed domains fields](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/465708937_913631386932225_3931496644600528212_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=v6hhzopawsoQ7kNvwEeB4bt&_nc_oc=Adrsbu8F2klyVSZjCK2QtnEaS-2APFYzN4UWiGWgKqUAPTQ0WPdsXOksPcgUMOsOvTg&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=N0BquTkhzNClAX5aL4YQqg&_nc_ss=7b289&oh=00_AQTdoxeeVBXfJcUwHL_Lq2ZaACNqXz_KB1cyW7qYkOPh2g&oe=6B196E0C)

Set the following toggles to **Yes**:

- **Client OAuth login**
- **Web OAuth login**
- **Enforce HTTPS**
- **Embedded Browser OAuth Login**
- **use Strict Mode for redirect URIs**
- **Login with the JavaScript SDK**

Embedded Signup relies on the JavaScript SDK. When a business customer completes the Embedded Signup flow, Embedded Signup returns the customer’s Messaging account ID (returned in the existing `waba_id` field), business phone number ID, and an exchangeable token code to the window that spawned the flow, but only if the domain of the page that spawned the flow is listed in the **Allowed domains** and **Valid OAuth redirect URIs** fields.

Add any domains where you plan to host Embedded Signup, including any development domains where you will be testing the flow, to these fields. Only domains that have enabled **HTTPS** are supported.

## Step 2: Create a Facebook Login for Business configuration

A Facebook Login for Business configuration defines which permissions to request, and what additional information to collect, from business customers who access Embedded Signup.

Navigate to **Facebook Login for Business** \> **Configurations**:

![Empty Configurations panel with Create configuration and Create from template buttons under Facebook Login for Business](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/518383927_1808192009811748_4848992549354412342_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7v2eI3ByJFQQ7kNvwGVFOhO&_nc_oc=AdqY_SXwDSr6un0F2KObI0mO171_fqzToklov35utjl9sR8zI-orabGGaCWUfOj1p08&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=N0BquTkhzNClAX5aL4YQqg&_nc_ss=7b289&oh=00_AQQvR6Fj1fuFmFrEPUQRrkm1HFWb7Lcp1QMRP18TV9cR8Q&oe=6B196E95)

Click the **Create from template** button and create a configuration from the **WhatsApp Embedded Signup Configuration With 60 Expiration Token** template. The template generates a configuration for the most commonly used permissions and access levels.

Alternatively, you can create a custom configuration. To do this, in the **Configurations** panel, click the **Create configuration** button and provide a name that will help you differentiate the custom configuration from any others you may create in the future. When completing the flow, be sure to select the **WhatsApp Embedded Signup** login variation:

![Create a Configuration login variation step with the WhatsApp Embedded Signup option selected from the list of Facebook Login for Business variations](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/575115554_1146352833831127_890815455867347172_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Qvi_eYuZPsAQ7kNvwE5Lmu3&_nc_oc=AdpKkXAOEyoRDely7zXuwi1UzWktkuLZJ41dw_In6QiBvByP1xTOzpTGoQaFtDMH0N4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=N0BquTkhzNClAX5aL4YQqg&_nc_ss=7b289&oh=00_AQRpP3x1Gi1LEHPQVxF_23PF3lu6zuN5Yo--RFApan8yGA&oe=6B195B88)

Select the products you want to onboard for this configuration.

![Create a Configuration Products step with WhatsApp Cloud API and Marketing Messages API for WhatsApp checked among the products to onboard](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/558628910_1295959538460722_1574440641425438685_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=BD28urYeU2YQ7kNvwFjKYOk&_nc_oc=AdoGJekQUAEJqSZRfh1LSOsR4_haSKnRdV6pdKu2d99FnsQKC3D-XnU-9umPARtVukA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=N0BquTkhzNClAX5aL4YQqg&_nc_ss=7b289&oh=00_AQRAe-bcUjNplTiYZSVxvSrjFNPYkD5nlHkV5jXkGMgTdw&oe=6B194F28)

When choosing assets and permissions, select only those assets and permissions that you will actually need from your business customers. Assets that are already selected are added by default.

For example, if you select the **Catalogs** asset but don’t actually need access to customer catalogs, your customers will likely abandon the flow at the catalog selection screen and ask you for clarification.

When you complete the configuration flow, capture your configuration ID, as you will need it in the next step.

![Create a Configuration Choose assets step listing Pages, Ad accounts, Catalogs, Pixels, Instagram accounts, and a pre-selected WhatsApp accounts checkbox](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/557160873_831044982939103_494958342584617069_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ZaXxbN8KTMAQ7kNvwF2wK-m&_nc_oc=AdriAnucw_--Z2iRRMvARdDixGoxw2D18CIDahnmBz4hYrBHpij6WhCSGR19MsDqpDk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=N0BquTkhzNClAX5aL4YQqg&_nc_ss=7b289&oh=00_AQR-bjRUBebz7qtSdR-GU8R6JyQf1GLPpmcymnaNo2d9PA&oe=6B1963FC)

## Step 3: Add Embedded Signup to your website

Add the following HTML and JavaScript code to your website. This is the complete code needed to implement Embedded Signup. Each portion of the code will be explained in detail below.

```
<!-- SDK loading -->
<script async defer crossorigin="anonymous" src="https://connect.facebook.net/en_US/sdk.js"></script>

<script>
  // SDK initialization
  window.fbAsyncInit = function() {
    FB.init({
      appId: '<APP_ID>', // your app ID goes here
      autoLogAppEvents: true,
      xfbml: true,
      version: '<GRAPH_API_VERSION>' // Graph API version goes here
    });
  };

  // Session logging message event listener
  window.addEventListener('message', (event) => {
    if (!event.origin.endsWith('facebook.com')) return;
    try {
      const data = JSON.parse(event.data);
      if (data.type === 'WA_EMBEDDED_SIGNUP') {
        console.log('message event: ', data); // remove after testing
        // your code goes here
      }
    } catch {
      console.log('message event: ', event.data); // remove after testing
      // your code goes here
    }
  });

  // Response callback
  const fbLoginCallback = (response) => {
    if (response.authResponse) {
      const code = response.authResponse.code;
      console.log('response: ', code); // remove after testing
      // your code goes here
    } else {
      console.log('response: ', response); // remove after testing
      // your code goes here
    }
  }

  // Launch method and callback registration
  const launchWhatsAppSignup = () => {
    FB.login(fbLoginCallback, {
      config_id: '<CONFIGURATION_ID>', // your configuration ID goes here
      response_type: 'code',
      override_default_response_type: true,
      extras: {
        setup: {},
      }
    });
  }
</script>

<!-- Launch button  -->
<button onclick="launchWhatsAppSignup()" style="background-color: #1877f2; border: 0; border-radius: 4px; color: #fff; cursor: pointer; font-family: Helvetica, Arial, sans-serif; font-size: 16px; font-weight: bold; height: 40px; padding: 0 24px;">Login with Facebook</button>
```

### SDK loading

The following script tag loads the Facebook JavaScript SDK asynchronously:

```
<!-- SDK loading -->
<script async defer crossorigin="anonymous" src="https://connect.facebook.net/en_US/sdk.js"></script>
```

### SDK initialization

This portion of the code initializes the SDK. Add your app ID and the latest Graph API version here.

```
// SDK initialization
window.fbAsyncInit = function() {
  FB.init({
    appId: '<APP_ID>', // your app ID goes here
    autoLogAppEvents: true,
    xfbml: true,
    version: '<GRAPH_API_VERSION>' // Graph API version here
  });
};
```

Replace the following placeholders with your own values.

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<APP_ID>` | **Required.**<br>Your app ID. This is displayed at the top of the App Dashboard. | `21202248997039` |
| `<GRAPH_API_VERSION>` | **Required.**<br>Graph API version. This indicates which version of Graph API to call, if you are relying on the SDK’s methods to perform API calls.<br>In the context of Embedded Signup, you won’t be relying on the SDK’s methods to perform API calls. Set this to the latest API version:<br>v27.0 | v27.0 |

### Session logging message event listener

The message event listener captures the following critical information:

- The business customer’s newly generated asset IDs, if they successfully completed the flow
- The name of the screen they abandoned, if they abandoned the flow
- An error ID, if they encountered an error and used the flow to report it

```
// Session logging message event listener
window.addEventListener('message', (event) => {
  if (!event.origin.endsWith('facebook.com')) return;
  try {
    const data = JSON.parse(event.data);
    if (data.type === 'WA_EMBEDDED_SIGNUP') {
      console.log('message event: ', data); // remove after testing
      // your code goes here
    }
  } catch {
    console.log('message event: ', event.data); // remove after testing
    // your code goes here
  }
});
```

Embedded Signup sends this information in a message event object to the window that spawned the flow and assigns it to the data constant. **Add your own custom code to the try-catch statement that can send this object to your server.** The object structure will vary based on flow completion, abandonment, or error reporting, as described below.

**Successful flow completion structure:**

On the final screen, both clicking **Finish** and closing the popup (for example, by clicking the X button) are considered successful onboarding. In both scenarios, Embedded Signup sends the session info object containing the customer’s asset IDs. The exchangeable token code is returned to your [response callback](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#response-callback) only when the customer clicks **Finish**. Exiting on the final screen is not considered a cancel event.

```
{
  data: {
    phone_number_id: '<CUSTOMER_BUSINESS_PHONE_NUMBER_ID>',
    waba_id: '<CUSTOMER_WABA_ID>',
    business_id: '<CUSTOMER_BUSINESS_PORTFOLIO_ID>',

    <!-- only included if customer selected ad accounts -->
    ad_account_ids: ['<CUSTOMER_AD_ACCOUNT_ID_1>', '<CUSTOMER_AD_ACCOUNT_ID_2>'],

    <!-- only included if customer selected Facebook Pages -->
    page_ids: ['<CUSTOMER_PAGE_ID_1>', '<CUSTOMER_PAGE_ID_2>'],

    <!-- empty array if no datasets were selected or created -->
    dataset_ids: ['<CUSTOMER_DATASET_ID_1>', '<CUSTOMER_DATASET_ID_2>'],

    <!-- only included if customer selected catalogs -->
    catalog_ids: ['<CUSTOMER_CATALOG_ID_1>', '<CUSTOMER_CATALOG_ID_2>'],

    <!-- only included if customer selected Instagram accounts -->
    instagram_account_ids: ['<CUSTOMER_IG_ACCOUNT_ID_1>', '<CUSTOMER_IG_ACCOUNT_ID_2>'],

    <!-- only included for multi-WABA flows -->
    waba_ids: ['<CUSTOMER_WABA_ID_1>', '<CUSTOMER_WABA_ID_2>']
  },
  type: 'WA_EMBEDDED_SIGNUP',
  event: '<FLOW_FINISH_TYPE>',
}
```

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<CUSTOMER_BUSINESS_PHONE_NUMBER_ID>` | The business customer’s business phone number ID | `106540352242922` |
| `<CUSTOMER_WABA_ID>` | The business customer’s `waba_id`, which now denotes their Messaging account ID. | `524126980791429` |
| `<CUSTOMER_BUSINESS_PORTFOLIO_ID>` | The business customer’s business portfolio ID. | `2729063490586005` |
| `<CUSTOMER_AD_ACCOUNT_ID>` | Only included if the customer selected ad accounts during the flow. The business customer’s ad account ID. | `4052175343162067` |
| `<CUSTOMER_PAGE_ID>` | Only included if the customer selected Facebook Pages during the flow. The business customer’s Facebook Page ID. | `1791141545170328` |
| `<CUSTOMER_DATASET_ID>` | Always included. Empty array if there are no datasets. Can include datasets the customer selected and datasets that Embedded Signup created or linked for the customer. The business customer’s dataset ID. | `524126980791429` |
| `<CUSTOMER_CATALOG_ID>` | Only included if the customer selected catalogs during the flow. The business customer’s catalog ID. | `8827498273649182` |
| `<CUSTOMER_IG_ACCOUNT_ID>` | Only included if the customer selected Instagram accounts during the flow. The business customer’s Instagram account ID. | `1749204838281942` |
| `<CUSTOMER_WABA_ID>` (in `waba_ids` array) | Only included for multi-WABA flows. Array of the business customer’s `waba_id` values, which now denote Messaging account IDs. | `524126980791429` |
| `<FLOW_FINISH_TYPE>` | Indicates the customer successfully completed the flow.<br>**Possible Values:**<br>- `FINISH`: Indicates successful completion of [Cloud API flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow).<br>- `FINISH_ONLY_WABA`: Not sent in v4. Only sent in v2, which is retired. Indicates user completed flow [without a phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/bypass-phone-addition).<br>- `FINISH_WHATSAPP_BUSINESS_APP_ONBOARDING`: Indicates user completed flow [with a WhatsApp business app number](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).<br>- `FINISH_GRANT_ONLY_API_ACCESS`: Not sent in v4. Only sent in v2, which is retired. Indicates user completed a grant-only API access flow. | `FINISH` |

**Abandoned flow structure:**

```
{
  data: {
    current_step: '<CURRENT_STEP>',
  },
  type: 'WA_EMBEDDED_SIGNUP',
  event: 'CANCEL',
}
```

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<CURRENT_STEP>` | Indicates which screen the business customer was viewing when they abandoned the flow. See [Embedded Signup flow errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors) for a description of each step. | `PHONE_NUMBER_SETUP` |

**User reported errors:**

```
{
  data: {
    error_message: '<ERROR_MESSAGE>',
    error_code: <ERROR_CODE>,
    session_id: '<SESSION_ID>',
    timestamp: '<TIMESTAMP>',
  },
  type: 'WA_EMBEDDED_SIGNUP',
  event: 'ERROR',
}
```

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ERROR_MESSAGE>` | The error description text displayed to the business customer in the Embedded Signup flow. See [Embedded Signup flow errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors) for a list of common errors. | Your verified name violates WhatsApp guidelines. Please edit your verified name and try again. |
| `<ERROR_CODE>` | Error code. Include this value if you contact support. | `524126` |
| `<SESSION_ID>` | Unique session ID generated by Embedded Signup. Include this ID if you contact support. | `f34b51dab5e0498` |
| `<TIMESTAMP>` | Unix time in milliseconds when the business customer used Embedded Signup to report the error. It is sent as a string. Include this value if you are contacting support. | `1746041036000` |

Parse this object on your server to extract and capture the customer’s phone number ID and WABA ID, or to determine which screen they abandoned. See [Abandoned flow screens](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors#abandoned-flow-screens) for a list of possible `<CURRENT_STEP>` values and the screens they correspond to.

Note that the try-catch statement in the code above has two statements that can be used for testing purposes:

```
console.log('message event: ', data); // remove after testing

console.log('message event: ', event.data); // remove after testing
```

These statements just dump the returned phone number and WABA IDs, or the abandoned screen string, to the JavaScript console. You can leave this code in place and keep the console open to easily see what gets returned when you are testing the flow, but you should remove them when you are done testing.

### Response callback

Whenever a business customer successfully completes the Embedded Signup flow, Meta sends an exchangeable token code in a [JavaScript response⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdeveloper.mozilla.org%2Fen-US%2Fdocs%2FWeb%2FAPI%2FResponse&h=AUA4d7ULeQRyeROP1E2Ea2O8Gz4FNoA8d_acGrU2yA7LN9lwTZvshvxpckLlxakFE_PFGRPXYuEBcxHDY2JCEyTjLnHPWLGMCtNxgJ4mR3ziG4Q83AjZ1MVVvQmyvR5sHvOlxjevBPjWZg) to the window that spawned the flow.

```
// Response callback
const fbLoginCallback = (response) => {
  if (response.authResponse) {
    const code = response.authResponse.code;
    console.log('response: ', code); // remove after testing
    // your code goes here
  } else {
    console.log('response: ', response); // remove after testing
    // your code goes here
  }
}
```

The callback function assigns the exchangeable token code to a `code` constant.

**Add your own, custom code to the if-else statement that sends this code to your server** so you can later exchange it for the customer’s business token when you [onboard the business customer](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#onboarding-business-customers).

The exchangeable token code has a time-to-live of 5 minutes, so make sure you are able to exchange it for the customer’s business token before the code expires. If you are testing and just dumping the response to your JavaScript console, then manually exchanging the code using another app like Postman or your terminal with cURL, set up your token exchange query before you begin testing.

Note that the if-else statement in the code above has two statements that can be used for testing purposes:

```
console.log('response: ', code); // remove after testing

console.log('response: ', response); // remove after testing
```

These statements just dump the code or the raw response to the JavaScript console. You can leave this code in place and keep the console open to easily see what gets returned when you are testing the flow, but you should remove them when you are done testing.

### Launch method and callback registration

This portion of the code defines a method which can be called by an `onclick` event that registers the response callback from the previous step and launches the Embedded Signup flow.

Add your configuration ID here.

```
// Launch method and callback registration
const launchWhatsAppSignup = () => {
  FB.login(fbLoginCallback, {
    config_id: '<CONFIGURATION_ID>', // your configuration ID goes here
    response_type: 'code',
    override_default_response_type: true,
    extras: {
      setup: {},
    }
  });
}
```

### Launch button

This portion of the code defines a button that calls the launch method from the previous step when clicked by the business customer.

```
<!-- Launch button -->
<button onclick="launchWhatsAppSignup()" style="background-color: #1877f2; border: 0; border-radius: 4px; color: #fff; cursor: pointer; font-family: Helvetica, Arial, sans-serif; font-size: 16px; font-weight: bold; height: 40px; padding: 0 24px;">Login with Facebook</button>
```

## Testing

Once you have completed all of the implementation steps above, you should be able to test the flow by simulating a business customer while using your own Meta credentials. Anyone who you have added as an admin or developer on your app (in the **App Dashboard** \> **App roles** \> **Roles** panel) can also begin testing the flow, using their own Meta credentials.

## Onboarding business customers

Embedded Signup generates assets for your business customers, and grants your app access to those assets. However, you still need to make a series of API calls to fully onboard new business customers who have completed the flow.

The API calls you must make to onboard customers are different for Solution Partners and Tech Providers/Tech Partners.

- [Onboarding customers as a Solution Partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-customers-as-a-solution-partner)
- [Onboarding customers as a Tech Provider](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-customers-as-a-tech-provider)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *