<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/business-customer-support -->
WhatsApp Business Platform

Was this helpful?

# Support for onboarded clients

Updated: Nov 14, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/business-customer-support.md)

This document is intended to solve common problems encountered by clients who have been onboarded onto the WhatsApp Business Platform by a [partner](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/overview).

## Contacting support

If you were onboarded to the WhatsApp Business Platform by a partner and you have [registered](https://developers.facebook.com/async/registration/) as a Meta developer, you can get help by opening a Direct Support ticket using the **Ask a Question** button at:

[https://business.facebook.com/direct-support/⁠](https://business.facebook.com/direct-support/)

See our [Direct Support Information⁠](https://www.facebook.com/business/help/182669425521252) Help Center article for more information about Direct Support.

## Billing and payments

### Billing and payment support

To get support specifically related to billing, payments, and payment methods, open a [Direct Support⁠](https://business.facebook.com/direct-support/) ticket with the following form selections:

- **Topic** — **Dev: Billing, Credit & Pricing**
- **Request Type** — **Credit Card Billing**

If you do not see the **Dev: Billing, Credit & Pricing** topic, please contact your Tech Provider or Tech Partner and ask them to open a ticket for you.

### Add a payment method

If you have been onboarded to the WhatsApp Business Platform by a Tech Provider or Tech Partner, you must add a payment method to your Messaging account before you can use their app to send and receive messages to WhatsApp users.

See our [Add a credit card to your WhatsApp Business Platform account⁠](https://www.facebook.com/business/help/488291839463771) Help Center article to learn how to add a payment method to your account.

For more information about how pricing works on the WhatsApp Business Platform, see our [About billing for your WhatsApp Business account⁠](https://www.facebook.com/business/help/2225184664363779?id=2129163877102343) Help Center article.

### Switch partners and remove previous line of credit

If your client worked with a partner in the past and still shares the previous credit line, the client may see an error when attempting to switch to a new partner. In Embedded Signup, this error has code `3441091`.

1. Backup your client’s messages.
2. Disconnect from WhatsApp Business app.
3. Reconnect in WhatsApp Business app.
4. Start onboarding process using the [WhatsApp Business app user onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) flow.

### Transaction support

To get support for a specific transaction:

- access the Meta Business Suite **Billing & payments** panel at [https://business.facebook.com/billing\_hub/⁠](https://business.facebook.com/billing_hub/).
- locate the transaction in either the **Accounts** \> **Messaging accounts** tab, or the **Payment activity** panel.
- copy the entire transaction ID.
- open a [Direct Support⁠](https://business.facebook.com/direct-support/) ticket and include the transaction ID in the ticket.

![Meta Business Suite Payment activity panel with a Transaction ID callout on a Messaging account transaction](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/794413256_1615258423666139_2207262941542770794_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=UlX2MGzMSpcQ7kNvwFH-fPq&_nc_oc=AdrHSeOrBEUiqWHL2GueQFOM2MBlGQHdQ037zGhRZmS3PgzHYbZ6UTSF-INuStHCoTc&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=dTFxwEu3ZxlqcuWxUjCiBw&_nc_ss=7b289&oh=00_AQR3yeYDpGjrNA08Fecrp2gL6kSxIFMem3irK-Wa4Kuklw&oe=6B185787)

### Payment errors

These are common payment errors you may encounter in the Meta Business Suite. If the proposed possible solutions do not work, please [contact support](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/business-customer-support#contacting-support).

| Error title and description | Possible solution |
| --- | --- |
| **_<CARD\_TYPE> <CARD\_NUMBER> hasn’t been verified._**<br>_We weren’t able to complete verification, please try again._ | - Try again, making sure you are correctly entering the one-time-password sent to you by your bank.<br>- Make sure you are able to receive your bank’s one-time-password code.<br>- Contact your card’s issuing bank and ask if or why your card was blocked.<br>- Try again after a few days.<br>- Try another card. |
| **Couldn’t save payment method**<br>Couldn’t save payment method. You’ve already saved this payment method to the maximum number of ad accounts. Please use a different payment method. | Use an alternative credit card.<br>Note that the maximum number of accounts sharing a given credit card cannot be increased. There are no exceptions to this limitation. |
| **Request Not Completed**<br>We noticed something unusual and, for your security, this request couldn’t be completed. Please try again later, or visit our Help Center. | - Ask your card’s issuing bank if any restrictions have been placed on the card.<br>- Try another card. |
| **Something went wrong**<br>We couldn’t complete your request. Please try again later. | - Try again in a few days.<br>- Try another card. |

## Display names

Once a business phone number’s display name is reviewed, clients can change their display name using WhatsApp Manager. Newly edited display names must undergo display name review again.

To edit a display name via WhatsApp Manager:

1. Access WhatsApp Manager at [https://business.facebook.com/wa/manage/home/⁠](https://business.facebook.com/wa/manage/home/).
2. Navigate to **Account tools** \> **Phone numbers**.
3. Click the phone number.
4. Click the **Profile** tab.
5. Under **Display name**, use the **Edit** button to submit a new name.

Editing the display name, as well as the review outcome, triggers a [phone\_number\_name\_update](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/phone_number_name_update) webhook.

## Unable to send template messages

If you are unable to send template messages, you likely have not added a valid payment method to your account. See our [Add a credit card to your WhatsApp Business Platform account⁠](https://www.facebook.com/business/help/488291839463771) Help Center article to learn how to add a valid payment method.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *