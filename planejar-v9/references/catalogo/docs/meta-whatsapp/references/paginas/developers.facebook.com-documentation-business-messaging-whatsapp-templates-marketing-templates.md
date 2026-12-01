<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates -->
WhatsApp Business Platform

Was this helpful?

# Marketing templates

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates.md)

Marketing templates are typically used to drive engagement, brand awareness, and sales.
They are the only type of template that can be used with both Cloud API and Marketing Messages API for WhatsApp.

## Custom templates

You can use the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) to create custom marketing templates that suit your business needs from any supported components.

![WhatsApp marketing template from Lucky Shrub with a header image, welcome message, WELCOME25 coupon code, and View deals, Call us, and Unsubscribe buttons](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/555677225_1191798406305539_8221742988743767334_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=kK-eCIwaNgMQ7kNvwFHYCRE&_nc_oc=Adpjbo5gh0GstsA9r3taylipBB91Px1v1jbOClIO3QikewPLW_qgpb8ZHwl3U_BhkJQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQT8Y9bXmEnZcIi_oXhUuTNz2c-BXMPKQf8AlQzTSOLt7w&oe=6B183363)

See our [custom marketing templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/custom-marketing-templates) document for example of how to create and send a custom template, and which components are supported.

## Specialty templates

Some templates use a special component that requires or excludes additional components, or require additional configuration. These are described below.

### Catalog templates

[Catalog templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-template-messages) are marketing templates that allow you to showcase your product catalog entirely within WhatsApp.

![WhatsApp catalog template from Green Valley with labeled product thumbnail, body text, and a View catalog button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/354047426_125269187252102_7173148343631613735_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=QviKBqsAVY4Q7kNvwEQagNb&_nc_oc=Adq_D2Hm7zrh706I8VS6M4Ed4ogJ1yg2FIowG-XDS-Di92nX61k9teeb-hl9qpvCiUA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQSp7_unm2GDguLxsnMbVejn4I8wJoUGx_S9tct9t8ZIRQ&oe=6B185326)

### Coupon code templates

[Coupon code templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/coupon-templates) are marketing templates that display a single copy code button. When tapped, the code is copied to the customer’s clipboard.

![WhatsApp coupon code template from Markt offering code WHYNOT for 30% off, with Copy code and Start shopping buttons and a Code copied confirmation](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/365756533_1756280054770140_7287687181799037425_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=uK-Crq-gcbkQ7kNvwGC149b&_nc_oc=Adp6c3ggTHtLxq4tua8BiwAGzhBPd9yCOBM6f3zO6ISeLNr3H5CZrEzs_lFwHecf7yY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQSZMxRUkDAFK5wF5mFV7zINdI9fs-s2UuCU6Kdf0Q9s3w&oe=6B183AE5)

### Media card carousel templates

[Media card carousel templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/media-card-carousel-templates) allow you to send a single text message accompanied by a set of up to 10 media cards in a horizontally scrollable view.

![WhatsApp media card carousel template with body text and horizontally scrollable succulent media cards, each with Send me more like this and Shop buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/461961248_1048610163180196_3907313698557856900_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Eol80Vt0OXYQ7kNvwG35vth&_nc_oc=AdrUbua5hNjXHkeEs31SwCfNioxhDYmKrSZH3TQ4P67Xogz4pBEgqEpQ1sSTdTZfuW4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQS2-aeR9RR6Rq5G3y0NxH0joPno8M51D6hg5hXquT9llg&oe=6B183BFC)

### Call permission request templates

[Call permission request templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/call-permission-request-message-template) allow your business to call your customers outside of the customer service window.

![WhatsApp call permission request template asking Can LuckyShrubs call you? with a Choose preference dropdown](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/556555685_1517571612922347_1402127790412272783_n.webp?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7nL_xCNrmcwQ7kNvwFA0l39&_nc_oc=AdpJutTopsHb2nDmPQVDlBjv6nnm06fPWkPIXoJMVHbeWf-4LWjqJrAwD4cnFDn4Cnk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQTZM-gsRe68r0RVHcbBrW09BfUharOV27_O4DkYDx_nRg&oe=6B18391A)

### Limited-time offer templates

[Limited-time offer templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/limited-time-offer-templates) allow you to display expiration dates and running countdown timers for offer codes in template messages, making it easy for you to communicate time-bound offers and drive customer engagement.

![WhatsApp limited-time offer template from Spruce with labeled header, Limited-Time Offer with expiration, body, Copy code button, and URL button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/385485492_1044097420371007_6435130166952753459_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=hEYaGAfa2i0Q7kNvwGcPI1N&_nc_oc=AdpKgomp74CgUjTVeQXEQpHcGiKmB4qYpvx2U7gcc9TTt7pML9AKXuLYOAVKJrikvNw&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQRuHnammWDOKAaavXlWiIVd7xJwRNzdncekysshTaIBZQ&oe=6B184D3F)

### Multi-product message templates

[Multi-product message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/mpm-template-messages) allow you to showcase up to 30 products from your ecommerce catalog, organized in up to 10 sections, in a single message.

![WhatsApp multi-product message template showing Ali Pizza chat with labeled header image, body text, and items button beside the expanded Delivery Menu item list view](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/345336924_1476472873159435_9050004394387774321_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=5H1odyuafwAQ7kNvwH0EWhn&_nc_oc=Adr68qeQZo5AxbuARO4lS0Sxg7P-VBppGgOJxmlydoNRV5vhiFkBpxz6ec0W4q3G5pY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQRzgEvUtnie-Al_f2fHd8eMeF1gqyCNdYSZ1FgHrsm75A&oe=6B183E9C)

### Product card carousel templates

[Product card carousel templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages) allow you to send a single text message accompanied by a set of up to 10 product cards in a horizontally scrollable view:

![WhatsApp product card carousel template with body text and horizontally scrollable product cards showing Black Prince Echeveria and Buddha succulents with prices and View buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/456451243_832660229062364_6760679807399209749_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=IXyJSIyHMEgQ7kNvwHGUtX2&_nc_oc=AdpQEomjODLeJwHK-tOimexhGweF5015ynupyAGt-OUAQ-1xgSUCIbTPsCzUWrD2Edc&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQQM77F3kRXaNmu4q7lPfsbVZIINo4G6YbVerivHoBFRBw&oe=6B185B23)

### Single-product message templates

[Single-product message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/spm-template-messages) allow you to send a single text message accompanied by a set of up to 10 product cards in a horizontally scrollable view:

![WhatsApp single-product message template with labeled product image, product title, card body and footer text, and a View button for an Echeveria coupon offer](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/456611074_369667709517740_8197750041061962345_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=idXHcPQvNwkQ7kNvwEsd5JD&_nc_oc=AdpTqXNp1-N8GUGmsaY7cOdB3sQc3H3SB19452YgCAb7KWQKHSxD0LFNhr_5iLgIyk4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQS5u9Ma9orH2IOKcSwxfvl_Vrcx_H_mKs64xrGEp3x8rA&oe=6B184C8A)

## Per-user marketing template message limits

WhatsApp may limit the number of marketing template messages a person receives from any business in a given period of time, starting with delivering fewer marketing conversations to those users who are less likely to engage with them. In most WhatsApp markets, this is determined based on a number of factors, including a dynamic view of an individual’s marketing message read rate.

Refer to [per-user marketing template message limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits) document for more information.

## User preferences for marketing messages

WhatsApp provides a setting, **Offers and announcements**, that allows WhatsApp users to indicate their interest level in marketing messages sent from your business, and to stop or resume delivery of marketing messages from your business entirely.

![WhatsApp Offers and announcements setting modal for Lalueur with Interested and Not interested feedback options](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/499661558_686750450817076_8407823728923343264_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=nG888ozDU4kQ7kNvwGD28N4&_nc_oc=AdrVAqWbMjO1WVF9bC0TeX8GylWXVnQLF2RKwBY35hQdv6snZek5L7YElE4GUOj-kCk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQRU2ceM7KD4_Farj4yPdY3hhMJ2Q8Lk81NkYvwggcreTg&oe=6B1834F8)

![WhatsApp Feedback submitted modal for Lalueur with options to stop offers and announcements or block the business](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/497928479_674388312073388_4498328545588580050_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=0g89Jhu60igQ7kNvwEn9hhY&_nc_oc=Adqc52sUya2iMN9JcO19H-QYqX597SqpAQPU1dCsNS8jnCm7GCB8ZmisPtfdc-srNa4&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=2mzVTL0ZTq15vB4cP674sw&_nc_ss=7b289&oh=00_AQR2RKG97wFP-RGA0O1oUZ8DH5QnwBF5AC7GmIPPTERthA&oe=6B18628D)

### Interested/not interested feedback

WhatsApp users can use the **Offers and announcements** setting to indicate how interested they are in receiving marketing template messages from your business.

If a user chooses **Not interested**, it can affect [per-user marketing template messaging limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits) between you and the user. Choosing this option also displays the second modal, which gives the user the option to stop delivery of marketing messages from your business.

> **Note:** Interested and Not interested feedback does not trigger the [user\_preferences webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences). Only stop and resume actions trigger the webhook.

### Stop/resume controls

WhatsApp users can use the **Offers and announcements** setting to stop or resume delivery of marketing template messages from your business.

If you attempt to send a marketing template to a WhatsApp user who has stopped marketing template messages from your business, the API will process the request but not send the message. Instead, the API will trigger a [status messages webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) with:

- `status` set to `failed`,
- `code` set to `131050`,
- `title` set to `Unable to deliver the message. This recipient has chosen to stop receiving marketing messages on WhatsApp from your business`

To be notified whenever a WhatsApp user stops or resumes delivery of marketing template messages from your business, subscribe to the [user\_preferences webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/user_preferences).

## For accounts linked with the WhatsApp Business app

To improve the experience for WhatsApp Business Users, marketing messages sent to business customers will not bump chat threads to the top of the inbox. These messages will still be delivered and visible to business customers, but the thread will only move to the top if the customer responds.

Note: This feature is currently limited and not generally available (GA) to all users.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *