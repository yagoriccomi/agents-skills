<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/app-review -->
WhatsApp Business Platform

Was this helpful?

# WhatsApp app review

Updated: Jun 16, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/app-review.md)

App Review is part of [app development](https://developers.facebook.com/docs/development) that enables us to verify that your app uses our Products and APIs in an approved manner. Meta needs to validate how you intend to use the requested permissions to make sure it is compliant with our requirements and policies.

Businesses first need to develop a prototype of their product so they can demonstrate their use case with a video recording for the App Review submission. To pass App Review, it is important that you ask for only the permissions your app needs; **requesting unnecessary permissions is a common reason for rejection** during App Review.

The following video provides a brief overview of the App Review process:

Business apps are automatically approved for [Standard Access](https://developers.facebook.com/docs/graph-api/overview/access-levels#standard-access) for all Permissions and Features available to the Business app type, so you can test your app while you are in this access level. Make sure your test users have a `developer` or `admin` role in the Meta app being used to implement Embedded Signup. **This means that if you are using the API for yourself as a Direct Developer, you do not need Advanced access or app review.**

**If you are building an app that other businesses will be using, you must request Advanced access for any permissions your app needs.**
You can request [Advanced access](https://developers.facebook.com/docs/graph-api/overview/access-levels#advanced-access) by submitting your app to App Review.

## Permissions

Commonly requested permissions and what to include to get approval for **Advanced access**:

| Permission | Description | What to include in your submission |
| --- | --- | --- |
| [whatsapp\_business\_management](https://developers.facebook.com/docs/permissions#w) | The **whatsapp\_business\_management** permission allows your app to read and/or manage WhatsApp business assets you own or have been granted access to by other businesses through this permission. These business assets include WhatsApp accounts and Messaging accounts, business phone numbers, message templates, QR codes and their associated messages, and webhook subscriptions. Access to a WhatsApp account does not grant access to its Messaging account, and access to a Messaging account does not grant access to its WhatsApp account — you must be granted access to both.<br>If your app uses this permission to access WhatsApp accounts or Messaging accounts not owned by your business, you must have **Advanced access**. Without it, API calls return error code `200`. | **Written:** Explain how you will use this permission to access the business assets of clients who you have onboarded onto the platform.<br>**Video:** Record a video of your app, or WhatsApp Manager, being used to create a message template. |
| [whatsapp\_business\_messaging](https://developers.facebook.com/docs/permissions#w) | The **whatsapp\_business\_messaging** permission allows an app to send WhatsApp messages and make calls to a specific phone number, upload and retrieve media from messages, manage and get WhatsApp business profile information, and to register those phone numbers with Meta. | **Written:** Explain what messaging functionality your app offers to clients who you have onboarded onto the platform, and how they perform those functions.<br>**Video:** Record a video showing your app being used to send a message to a WhatsApp number, and the WhatsApp client (either web or mobile app) receiving and displaying the sent message. If you wish, you can use the **App Dashboard** \> **WhatsApp** \> **API Setup** panel to generate a cURL request that you can integrate into your app to send the message.<br>If you are partnering with a Solution Partner and plan to use their API, ask the Solution Partner to share a video with you that you can submit as part of your submission. |
| [whatsapp\_business\_manage\_events](https://developers.facebook.com/docs/permissions#w)<br>Only request this permission if you are using the [Marketing Messages API for WhatsApp](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview) with [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api). | The **whatsapp\_business\_manage\_events** permission allows an app to log events, such as purchase, add-to-cart, leads, and more, on behalf of a WhatsApp account or Messaging account administered by an app user. The allowed usage for this permission is to log events on WhatsApp accounts and Messaging accounts, and send this activity data to Meta for ads targeting, optimization, and reporting. | This permission is automatically approved if you already have **Advanced access** for `whatsapp_business_messaging` permission. |

The average turnaround time for App Review is about 24 hours. Start the App Review process as soon as possible. You don’t need to wait for Embedded Signup to be fully implemented to start this process.

## Reducing chances of App Review rejection

You must request **Advanced access** for the permissions above.

You can request these permissions in a single bulk submission, or as separate submissions. For each permission, an explanation and screen recording specific to the permission being requested is required.

As part of your submission, you must include separate screen recordings that show how your app uses each permission in your submission. The video can be a screen recording directly from your computer, or a recording using a digital camera or camera phone. You will need to attach this file to your App Review submission.

Do not submit a video that includes multiple permissions supporting different use cases. You must submit a different video clip for each permission. Your submission may be rejected if you highlight multiple permissions being used as part of the same video.

Both written descriptions and screen recordings are required for each permission. If you include a screen recording that shows how your app uses a permission, but fail to include a description of how it uses it, your submission will be rejected.

![App Review submission form for whatsapp_business_management with a written description text area and a screen recording upload section](https://scontent-mia5-2.xx.fbcdn.net/v/t39.2365-6/496716242_1475889623405133_5410416263043243743_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=40HdPc7HFpYQ7kNvwGF47CK&_nc_oc=Adrl8bd2r1b_hQwoGOixkKfXS5nbuvHMSKmz-9m4MNS7Oa4YPsRQS8yiQNmwZu541vA&_nc_zt=14&_nc_ht=scontent-mia5-2.xx&_nc_gid=Ha6oBEaBISX5ZHmf3p_bKw&_nc_ss=7b289&oh=00_AQQnd1XSxauhGYFOcJmi9qJps0K1tRGBz7eP4kbH4bk_-A&oe=6B19241A)

Submissions in draft mode will not be reviewed, so don’t forget to **submit your App Review submission!**

![App Review Requests panel listing a current request with Status set to Draft and pending whatsapp_business_messaging and whatsapp_business_management permissions](https://scontent-mia5-2.xx.fbcdn.net/v/t39.2365-6/503769387_653066754402874_3122829917621506762_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=VCF-zXuoq0gQ7kNvwEvBGIo&_nc_oc=Adq31LQJkoUDyvZAm5E_ZTHoB3Zd4Puzf67efcNUN6kdUgOXYvbdSyDCXvdZAS2YJVQ&_nc_zt=14&_nc_ht=scontent-mia5-2.xx&_nc_gid=Ha6oBEaBISX5ZHmf3p_bKw&_nc_ss=7b289&oh=00_AQQiYcKCHntP6bL0XtxU-PsSXXr2HmvfzBIwjLnMbZ3anw&oe=6B192D15)

## Examples

This is an example of a screen recording showing your app being used to submit a template for approval. This demonstrates your app using the **whatsapp\_business\_management** permission, which you requested in your App Review submission.

This is a screenshot from an example screen recording showing your app being used to send and receive a message to and from a WhatsApp user number (right-click and open in a new tab to see a larger version). This demonstrates your app using the **whatsapp\_business\_messaging** permission, which you requested in your App Review submission.

Note that **you cannot submit a screenshot**, you must submit a screen recording.

![Screen recording example showing a message sent from the app desktop interface and delivered in the WhatsApp mobile client](https://scontent-mia3-1.xx.fbcdn.net/v/t39.2365-6/501582465_1425064645196941_2695325123378401168_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=8YuKGvT51q8Q7kNvwG6cuCe&_nc_oc=AdpzFq4d_wb3MCwWfXJcN6ldSWt8-8S1Q9JhW0ppuzdy2Ec70KG4pfZ4HCzdMAD3VWo&_nc_zt=14&_nc_ht=scontent-mia3-1.xx&_nc_gid=Ha6oBEaBISX5ZHmf3p_bKw&_nc_ss=7b289&oh=00_AQT5zcwdJJjBheEcnywpQTAbTwrPSRah-uneit9vxh_TtQ&oe=6B191C69)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *