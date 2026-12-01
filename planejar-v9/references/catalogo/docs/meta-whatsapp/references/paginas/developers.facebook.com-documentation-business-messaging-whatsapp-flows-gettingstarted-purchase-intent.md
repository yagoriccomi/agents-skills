<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent -->
WhatsApp Flows

Was this helpful?

# Use Case Guide: Collect Purchase Interest

Updated: Jun 28, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent.md)

## Overview

![Four WhatsApp Flow screens for a Black Friday signup: chat message, registration form, category picker, and confirmation](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/651706993_1459945709197412_5831719837776262328_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=a5BfN7_Vfe4Q7kNvwGnEkKm&_nc_oc=AdobkmMXPV1RQKrmt7_J2_7KNOqudcWlWY961W-geQl-uT0uzLn5RphPfZ5qXsAd2pI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=cU29FpCeqFrcYeRbTvdvJA&_nc_ss=7b289&oh=00_AQTVetwOjfVkNa_i9eXSqB9-8pdqna3T5Ppt5hESEA8OJA&oe=6B195E97)

_Figure 1: A WhatsApp Flow for collecting purchase interest from customers._

WhatsApp Flows let you collect information from your customers, understand their preferences, and collect opt-in for promotions ahead of the sales season. With WhatsApp Flows, your customers can provide their details and interests in a fast and simple way, without the need to speak with an agent. A business can use these details and interests to drive targeted promotions and purchases.

This guide walks you through the entire process to build a Flow for ‘Collect Purchase Interest’ use case. The templates here can be adapted to suit your use case.

The Flows you build demonstrate how to:

- Collect relevant personal information from a user
- Allow users to select products or services they are interested in, which you can use in future promotional campaigns.

This template can be further adapted for any use case where you want to collect information from your customers to better understand their attributes and preferences, such as registering for a webinar, event, or newsletter.

## Getting started

To follow this guide, ensure you have:

- Completed [prerequisites](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted#prerequisites) for building Flows.

## Flows JSON template

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

JOIN\_NOW

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

## Get early access to our Mega Sales Day deals. Register now!

# Name

Name

# Email

Email

I agree to the terms. Read more [Read more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent)

(optional) Keep me up to date about offers and promotions

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent)

### Create new flow from a template

1. In the [Flows section of WhatsApp Manager⁠](https://business.facebook.com/wa/manage/flows/) click on the **Create Flow** button in the top right corner.
2. In the Create page, fill in the details for the pre-approved loan Flow:
   - **Name** \- Type _Collect Purchase Intent_, or choose another name you like.
   - **Categories** \- Select _Lead generation_.
   - **Template** \- Choose _Collect purchase intent_. You can further customize the template to suit your use case.
3. Click **Create** to create Flow.

You can preview the Flow on the right of the Builder UI.

The Flow remains in the draft state as you edit it. You can share it with your team for testing purposes only. To share it with a large audience, you’ll need to publish it. However, you can’t edit the Flow once you [publish](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/gettingstarted/purchase-intent#publishing).

**See also**

- [Flow JSON Overview](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Testing and debugging

### Debug flow using the interactive preview

After you complete the configurations, toggle the interactive preview in the WhatsApp Builder UI to test the Flow.

1. Trigger the interactive preview by clicking on settings menu in the **Preview** section of the Flow Builder and enabling **Interactive mode** toggle.

2. In the modal that appears, select **JOIN\_NOW** as the **First Screen**.


Now, click on the **Actions** tab at the bottom of the code editor in Builder. You’ll see a `navigate` action in the list. Click on it to see the details of the action.

Return to **Preview** and proceed to complete the first screen and then click on the _Continue_ button to navigate to the next screen. Back in the **Actions** tab, notice the new `navigate` action logged, and the details contain the data passed to the next screen.

Keep testing out the Flow and observe the data changes in the **Actions** tab. The Flow generates similar logs when users interact with it from their mobile devices.

### Send draft Flow to your device

Before you publish your Flow you can also send it and test it on an actual device. To send draft Flow to your device, follow the [instructions to send a draft Flow to your device](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging#send-draft-flow-to-your-device).

**See also**

- [Flow Testing and debugging guide](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging)

## Publishing

When you first created your Flow, it entered the Draft state. As you edited and saved the modified Flow JSON content, it remained in the Draft state. You can send the Flow while it’s in the Draft state, but only for testing purposes. If you want to send the Flow to a larger audience, you’ll need to publish the Flow.

You can publish your Flow once you have ensured that:

- All validation errors and [publishing checks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring#publishing-checks) have been resolved.
- The Flow meets the [design principles](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices) of WhatsApp Flows
- The Flow complies with [WhatsApp Terms of Service⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fterms-of-service%2F%3Flang%3Den&h=AUB53om9Lsc6JijBjF_dk3pH16AciUbh8_-f0Y_R5hVo5O07QqB0XZ58PHGh40Yebx_ffexBa8Wlfz15x6bYmODPIE8G6yhHzxhucN4XBtOvvAEhbyyD0NB-HehuZaL1E2uHSHDj8PALAg), the [WhatsApp Business Messaging Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F933578044281252&h=AUB53om9Lsc6JijBjF_dk3pH16AciUbh8_-f0Y_R5hVo5O07QqB0XZ58PHGh40Yebx_ffexBa8Wlfz15x6bYmODPIE8G6yhHzxhucN4XBtOvvAEhbyyD0NB-HehuZaL1E2uHSHDj8PALAg) and, if applicable, the [WhatsApp Commerce Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fcommerce-policy%2F%3Flang%3Den&h=AUB53om9Lsc6JijBjF_dk3pH16AciUbh8_-f0Y_R5hVo5O07QqB0XZ58PHGh40Yebx_ffexBa8Wlfz15x6bYmODPIE8G6yhHzxhucN4XBtOvvAEhbyyD0NB-HehuZaL1E2uHSHDj8PALAg)

Remember, once a Flow has been published it can no longer be modified.
See [Flow Status Lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/lifecycle) for more information on the different Flow states.

To publish your Flow, open the **three dot** menu to the right of the **Save** button and click **Publish**. Once published, the Flow can be sent to anyone.

## Sending

You can send your WhatsApp Flow as:

- **[Template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#templatemessages)** \- these do not require a 24-hour customer service window to be open between you and the message recipient before the message can be sent.
- **[Interactive Flow messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#userinitiated)** \- these can only be sent to a user when a customer service window is open between you and the user.

[Learn more about sending your Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow)

## Receiving flow response

Upon Flow completion, WhatsApp sends a response message to the chat. You receive it in the same way as you receive all other messages from the user - via message webhook.

[Learn more about how to setup messaging webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/receiveflowresponse)

## Monitoring

Flow monitoring is only applicable to Flows with endpoint.

## Next steps

Now that you have successfully completed this guide, learn more about what you can do with this Flows in our [Guides](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides) and [Reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/reference) sections.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *