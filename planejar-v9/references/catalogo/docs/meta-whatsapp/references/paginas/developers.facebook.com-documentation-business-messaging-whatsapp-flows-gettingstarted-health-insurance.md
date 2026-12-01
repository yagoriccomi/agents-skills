<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance -->
WhatsApp Flows

Was this helpful?

# Use Case Guide: Insurance Quote

Updated: Jul 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance.md)

![WhatsApp Flow screens for a CS Mutual insurance quote: applicants, cover level, excess, details, and quote summary](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/652130758_1459945559197427_709902753047097400_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8-pIoVr7aakQ7kNvwG9V3OT&_nc_oc=AdrVEaaazN7Z2m6ZUYXI1ICwT_qN-3yiO2Z0Hy5_5E6olymQdAwCObVAcGHtA0N4IbY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=Q-hSxDjfHCdC6x0DI465fg&_nc_ss=7b289&oh=00_AQQ0Y3PNcWhByr0TpMjC0X9zIBTxgyh0edu6pEmbhd4Khw&oe=6B196FB5)

## Intro and overview

WhatsApp helps your customers understand the options available to them and get a quote. A WhatsApp Flow lets your customers complete this task within the chat, without having to exchange multiple messages back and forth.

WhatsApp Flows enables your users to get a quote within the chat thread — providing an experience that is quick and easy for users to complete.

This guide walks through the entire process to build a Flow for a ‘Get Insurance Quote’ use case. The templates here can be adapted to suit your use case.

The Flows in this guide demonstrate how you can:

- Collect relevant information to help build a personalized quote
- Allow your users to customize their preferred excess amount
- Request appropriate personal information of the people who the insurance will cover
- Allow your users to select the payment frequency
- Review available insurance plans based on the selections and present a description for each
- Publish, Send, and Monitor your Flow

This template can be further adapted to collect additional information from the customer. A Flow JSON template is provided for this experience, which you can access in the [Flows JSON template](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance#flows-json-template) section.

## Getting started

To follow this guide, ensure you have:

- Completed [prerequisites](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted#prerequisites) for building Flows.
- A [Glitch⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fglitch.com%2Fsignup&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw) account

## Flows JSON template

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

APPLICANTS

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

![](<Base64-Image-Removed>)

# Tell us who you'd like to cover?

Who would you like to cover?

- Just myself

- Myself & another person

- My family

- Just my children (under 18)


* * *

# Additional applicant

Additional applicant

Number of people you want to add to this policy

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance)

### Create new flow from a template

1. In the [Flows section of WhatsApp Manager⁠](https://business.facebook.com/wa/manage/flows/) click on the **Create Flow** button in the top right corner.
2. In the Create page, fill in the details for the pre-approved loan Flow:
   - **Name** \- Type _Insurance Quote_, or choose another name you like.
   - **Categories** \- Select _Lead generation_.
   - **Template** \- Choose _Provide Insurance Quote_. You can further customize the template to suit your use case.
3. Click **Create** to create Flow.

You can preview the Flow on the right of the Builder UI.

The Flow remains in the draft state as you edit it. You can share it with your team for testing purposes only. To share it with a large audience, you’ll need to publish it. However, you can’t edit the Flow once you [publish](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance#publishing). Since you will still need to add the endpoint URL for this Flow, leave it as a draft for now and proceed to the next step, where you’ll configure the demo backend endpoint.

**See also**

- [Flow JSON Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Configure demo backend on Glitch

WhatsApp Flows lets you connect to an external endpoint. This endpoint can provide dynamic data for your Flow and control routing. It also receives user-submitted responses from the Flow.

For testing purposes, this template uses Glitch to host the endpoint. Using Glitch is entirely optional, and not required to use Flows. You can [clone the endpoint code from GitHub⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fgithub.com%2FWhatsApp%2FWhatsApp-Flows-Tools%2Ftree%2Fmain%2Fexamples%2Fendpoint%2Fnodejs%2Finsurance-quote&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw) and run it in any environment you prefer.

### 1\. Remix (fork) Glitch endpoint

Access the [endpoint code in Glitch⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fglitch.com%2Fedit%2F%23!%2Fwhatsapp-flows-insurance-quote&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw) and remix it to get your unique domain. To remix it, click **Remix** at the top of the page. A unique domain will appear as a placeholder in the input element on the right side of the Glitch page.

### 2\. Setup encryption key

Private key helps decrypt the messages received. The passphrase will be used to verify the private key. Along with the private key, you also need its corresponding public key, which you’ll upload later. Never use the private keys for your production accounts here. Create a temporary private key for testing on Glitch, and then replace it with your production key in your own infrastructure.

1. Generate the public-private key pair by running the command below in the Glitch terminal. Replace `YOUR_PASSPHRASE` with your designated passphrase. Access the Glitch terminal by clicking the **TERMINAL** tab at the bottom of the page and run the following command:
`node src/keyGenerator.js YOUR_PASSPHRASE`

2. Copy the passphrase and private key and paste them to the .env file. Click on the file labeled **.env** on the left sidebar, then click on **✏️ Plain text** on top. _Do not edit it directly from the UI, as it will break your key formatting._

3. After you set the environment variables, copy the public key that you generated and [upload the public key](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/whatsapp-business-encryption#set-business-public-key) via the Graph API.


### 3\. Set endpoint URI

Once you set up encryption keys, you can proceed with setting Endpoint URI for your flow.

1. At the top right of the Glitch page, click on **Share** and copy the **Live Site** URL from the displayed modal.

2. Head to the [Flow Builder⁠](https://business.facebook.com/wa/manage/flows/) and in the Flow Builder click on the **three dot** menu in top right corner of the screen. Select **Setup** under the **Endpoint** section.

3. A popup will appear, allowing you to configure the endpoint URI, business phone number, and app on Meta for Developers. Save the Live Site URL copied from the Glitch into the first step of modal.


After making the necessary configurations, perform a health check from the last step of the modal. You should be able to get a successful response (if you get an error please check the details and the provided resolution advice).

### 4\. Set app secret (optional)

Signature verification uses the app secret. It helps you check whether a request is coming via WhatsApp and, therefore, is safe to process. You’ll add it to the **.env** file.

To access your app secret, select your App from the [dashboard in the Meta for Developers](https://developers.facebook.com/apps/). In the left navigation pane under **App settings**, choose **Basic**. Click **Show** under **App secret** and copy the secret. Then, return to Glitch, open the .env file, and create a variable named APP\_SECRET with the value of the secret you copied.

Now you have completed all the required steps to be able to test flow with the provided endpoint.

**See also**

- [Detailed code walk through](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/health-insurance#overview-of-demo-backend) for demo backend
- [Implementing endpoint for Flows](https://developers.facebook.com/docs/whatsapp/flows/guides/implementingyourflowendpoint) for full details on how to build production endpoint

## Testing and debugging

### Debug flow using the interactive preview

After you complete the configurations, toggle the interactive preview in the WhatsApp Builder UI to test the Flow.

1. Trigger the interactive preview by clicking on settings menu in the **Preview** section of the Flow Builder and enabling **Interactive mode** toggle.

2. In the modal that appears, select the phone number, enter any string as **Flow token** and choose the **Request data** option under **Request data on the first screen**. This sends a request to the endpoint to retrieve data for the first screen.


Now, click on **Actions** tab at the bottom of the code editor in Builder. You’ll see an `init` action in the list. Click on it to see the details and you will see the decrypted request sent to the endpoint. There will also be decrypted response received from endpoint with the initial data payload.

Return to **Preview** and proceed to select option from radio button selection. Back in **Actions** tab notice action has changed to `data_exchange` and selected option is visible when you click on the last entry in the action log under request tab.

Keep testing out the Flow and observe the data changes in the **Actions** tab. Similar logs will be generated when users interact with the Flow from their mobile devices.

You can also see decrypted request and responses logged in the Glitch LOGS tab at the bottom of the Glitch screen.

### Send draft Flow to your device

Before you publish your flow you can also send it and test it on an actual device. To send a draft Flow to your device, follow the [instructions for sending a draft Flow to your device](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging#send-draft-flow-to-your-device).

**See also**

- [Flow Testing and debugging guide](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging)

## Publishing

When you first created your Flow, it entered the Draft state.
And as you edited and saved the modified Flow JSON content, it remained in the Draft state.
You are able to send the Flow while it’s in the Draft state, but only for testing purposes. If you want to send the Flow to a larger audience, you’ll need to Publish the Flow.

You can publish your Flow once you have ensured that:

- All validation errors and [publishing checks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring#publishing-checks) have been resolved.
- The Flow meets the [design principles](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices) of WhatsApp Flows
- The Flow complies with [WhatsApp Terms of Service⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fterms-of-service%2F%3Flang%3Den&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw), the [WhatsApp Business Messaging Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F933578044281252&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw) and, if applicable, the [WhatsApp Commerce Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fcommerce-policy%2F%3Flang%3Den&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw)

Remember, once a Flow has been published it can no longer be modified.
See [Flow Status Lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/lifecycle) for more information on the different Flow states.

To publish your Flow, open the **three dot** menu to the right of the **Save** button and click **Publish**. Once published, the Flow can be sent to anyone!

## Sending

You can send your WhatsApp Flow as:

- **[Template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#templatemessages)** \- these do not require a 24-hour customer service window to be open between you and the message recipient before the message can be sent.
- **[Interactive Flow messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#userinitiated)** \- these can only be sent to a user when a customer service window is open between you and the user.

[Learn more about sending your Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow)

## Receiving flow response

Upon flow completion, WhatsApp sends a response message to the chat. You will receive it in the same way as you receive all other messages from the user — via message webhook.

[Learn more about how to setup messaging webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/receiveflowresponse)

## Monitoring

Flow monitoring is only applicable to Flows with endpoint.

After your Flow is published and being sent to the customers, it is important to monitor your Flow’s health and address any problems as they are discovered by WhatsApp.

There are multiple ways how you can monitor your flows:

- Metrics Dashboard in WhatsApp Account Manager
  - Navigate to [Flow section of WhatsApp Account Manager⁠](https://business.facebook.com/wa/manage/flows/) and click on any published flow with the endpoint. You will be presented with a Details page with a Performance Metrics Dashboard.
- Metrics API
  - All the data presented in the Details page is also available to be queried through [Flows Metrics API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/metrics_api).
- Quality Webhooks
  - You should also [subscribe to Flows Quality Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowswebhooks#subscribe-to-webhooks) to be updated in real time about the statuses and performance of your business’ Flows.

See [Flow Health and Monitoring](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring) overview for more information.

## Next steps

Now that you have successfully completed this guide, learn more about what you can do with this Flows in our [Guides](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides) and [Reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/reference) sections.

## Overview of demo backend

There are four JavaScript files in the [Glitch example src directory⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fglitch.com%2Fedit%2F%23!%2Fwhatsapp-flows-insurance-quote&h=AUDuAB4aGtphnezir5Z2AaxedN-VXwirQ8zFJuqn6uZAuzYiXRsaQg0R8Y6eEPpHHnS1b-YPRNJW-kiYRJ4qnlAD762qbgUD-f7YQ-pkF04TCFF3nN_8-Ko9roNYa30M1ux-DzqqCJc6Vw): `encryption.js`, `flow.js`, `keyGenerator.js`, and `server.js`. The entry file is `server.js`, so let’s look at it first.

### server.js

The `server.js` file starts by configuring the Express application to use the express.json middleware to parse incoming JSON requests. Then, it loads the environment variables needed for the endpoint.

```
const { APP_SECRET, PRIVATE_KEY, PASSPHRASE, PORT = "3000" } = process.env;
```

The `server.js` file also contains a POST endpoint that performs different steps:

Checks that the private key is present:

```
if (!PRIVATE_KEY) {
  throw new Error('Private key is empty. Please check your env variable "PRIVATE_KEY".');
}
```

Validates the request signature using the `isRequestSignatureValid` function found at the bottom of the file:

```
if(!isRequestSignatureValid(req)) {
// Return status code 432 if request signature does not match.
// To learn more about return error codes visit: /documentation/business-messaging/whatsapp/flows/reference/error-codes#endpoint_error_codes
  return res.status(432).send();
}
```

Decrypts incoming messages using the `decryptRequest` function found in the `encryption.js` file:

```
let decryptedRequest = null;
try {
  decryptedRequest = decryptRequest(req.body, PRIVATE_KEY, PASSPHRASE);
} catch (err) {
  console.error(err);
  if (err instanceof FlowEndpointException) {
    return res.status(err.statusCode).send();
  }
  return res.status(500).send();
}

const { aesKeyBuffer, initialVectorBuffer, decryptedBody } = decryptedRequest;
console.log("💬 Decrypted Request:", decryptedBody);
```

Decides what Flow screen to display to the user. You’ll look at the `getNextScreen` function in detail later.

```
const screenResponse = await getNextScreen(decryptedBody);
console.log("👉 Response to Encrypt:", screenResponse);
```

Encrypts the response to be sent to the user:

```
res.send(encryptResponse(screenResponse, aesKeyBuffer, initialVectorBuffer));
```

### encryption.js

This file contains the logic for encrypting and decrypting messages exchanged for security purposes. See [Code examples](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#code-examples) section of Endpoint implementation guide for encryption examples in other languages.

### keyGenerator.js

This file helps generate the private and public keys, as you saw earlier.

### flow.js

`flow.js` contains the logic for handling the Flow. It starts with an object assigned the name `SCREEN_RESPONSES`. The object contains screen IDs with their corresponding details, such as the preset data used in the data exchanges. This object is generated from Flow Builder under **“...” \> Endpoint > Snippets > Responses**. In the same object, you also have another ID, `SUCCESS`, that is sent back to the client device when the Flow is successfully completed. The `SUCCESS` response closes the Flow.

The `getNextScreen` function contains the logic that guides the endpoint on what Flow data to display to the user. It starts by extracting the necessary data from the decrypted message.

```
const { screen, data, version, action, flow_token } = decryptedBody;
```

WhatsApp Flows endpoints usually receive three types of requests:

- A [data\_exchange](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#data_exchange_request) request signified by a `data_exchange` action
- An [error notification](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#error_notification_request) request signified by a `data.error` element
- A [health check](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#health_check_request) request signified by a `ping` action

#### Health check and Error handler

The function handles the health check and error notifications using if statements and responds accordingly, as shown in the snippet below:

```
// handle health check request
if (action === "ping") {
    return {
        version,
        data: {
            status: "active",
        },
    };
}

// handle error notification
if (data?.error) {
    console.warn("Received client error:", data);
    return {
        version,
        data: {
            acknowledged: true,
        },
    };
}
```

#### INIT handler

When a user clicks the Flow’s call to action (CTA) button, a request with `INIT` action is sent to the endpoint. This action returns the initial data for the APPLICANTS screen.

```
// handle initial request when opening the flow and display APPLICANTS screen
 if (action === "INIT") {
   return {
     ...SCREEN_RESPONSES.APPLICANTS,
     data: {
       ...SCREEN_RESPONSES.APPLICANTS.data,
       additional_applicants_count: undefined,
     },
   };
 }
```

#### Data-exchange handlers

For `data_exchange` actions, a switch case structure is used to determine what data to send back based on the screen ID and other request data.

For the first screen with ID `APPLICANTS`, the endpoint handles two requests. If the `cover_for_additional` field of the request is not null, it means that the user has selected to add additional applicant and therefore a new `additional_applicants_count` and `add_additional` boolean are returned back to the client to keep track of additional applicants.

If the `cover_for_additional` field of request is null, it means that the user clicked on the Continue button on the Applicants screen. The endpoint returns the next screen name in the response (`COVER_LEVEL`) and data received from the client.

For the next two screens, `COVER_LEVEL`, and `EXCESS`, the endpoint sets the initial data for the next screen and attaches data received from the Flow.

On the `DETAILS` screen, if the user has selected they want to cover only their children, the endpoint skips the `YOUR_HEALTH` screen.

```
if (data.cover === "my_children") {
  return {
    ...SCREEN_RESPONSES.ADDTIONAL_APPLICANT,
    data: {
      ...data,
      additional_applicants: [],
      additional_applicant_title: "Additional Applicant 1",
      additional_applicant_index: 0,
    },
  };
}
```

Otherwise, the endpoint navigates to the next screen, `YOUR_HEALTH`, and overrides specific fields in the initial screen data with data received from the Flow.

For the `YOUR_HEALTH` screen, if `cover` is just for `myself`, the endpoint takes the user to the `POLICY_SELECTION` screen next.

```
if (data.cover === "myself") {
  return {
    ...SCREEN_RESPONSES.POLICY_SELECTION,
    data: {
      // copy initial screen data then override specific fields
      ...SCREEN_RESPONSES.POLICY_SELECTION.data,
      ...data,
    },
  };
}
```

Otherwise, the endpoint navigates to the `ADDTIONAL_APPLICANT` screen.

For the `ADDTIONAL_APPLICANT` screen, while `applicant_index < data.additional_applicants_count`, the endpoint keeps sending the user to the `ADDTIONAL_APPLICANT` screen until it has collected information for all additional applicants.

```
if (applicant_index < data.additional_applicants_count) {
  return {
    ...SCREEN_RESPONSES.ADDTIONAL_APPLICANT,
    data: {
      ...rest,
      additional_applicant_title: `Additional Applicant ${
        applicant_index + 1
      }`,
      additional_applicant_index: applicant_index,
      additional_applicants: updateApplicantsList,
   },
 };
}
```

After all the additional applicants’ information is collected, the endpoint navigates to the `POLICY_SELECTION` screen.

```
return {
  ...SCREEN_RESPONSES.POLICY_SELECTION,
  data: {
    // copy initial screen data then override specific fields
    ...SCREEN_RESPONSES.POLICY_SELECTION.data,
    ...rest,
    additional_applicants: updateApplicantsList,
    additional_applicants_count: undefined, // we do not need to send the count to the next screen
    additional_applicant_index: undefined, // we do not need to send the index to the next screen     },
};
```

For the `POLICY_SELECTION` screen, the endpoint sets policy details based on `selected_policy` and navigates to the `SELECTED_POLICY` screen.

From `SELECTED_POLICY`, the endpoint navigates to the `YOUR_QUOTE` screen, where it sets `payment_option` based on what the user selected and then navigates to the final `SUMMARY` screen.

After the `SUMMARY` screen is submitted from the client, a success response is sent to the client device to mark the Flow as complete.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *