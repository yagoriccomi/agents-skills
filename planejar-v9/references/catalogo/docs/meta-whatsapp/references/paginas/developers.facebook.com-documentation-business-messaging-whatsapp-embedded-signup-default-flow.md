<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow -->
WhatsApp Business Platform

Was this helpful?

# Embedded Signup default flow

Updated: Nov 14, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

This document describes the default screens that the Embedded Signup Cloud API flow presents to your business customers as they navigate the flow. If you inject [pre-filled data](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/pre-filled-data), you can pre-fill some of these screens. You can also bypass many of them entirely. Pre-filling data reduces the likelihood of errors and streamlines onboarding for your business customers. This document describes the UI flow for v4. The latest version is v5.

v4 uses the Phone Number First flow. Business customers enter and verify their business phone number at the start of the flow, before they create or select business assets. This surfaces phone number eligibility and verification issues earlier.

Collecting the phone number first also changes how Coexistence starts. If you have [enabled Coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) and the business customer enters a phone number that is already in use with the WhatsApp Business app, Embedded Signup enters the [Coexistence flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow/#coexistence-flow) automatically. The business customer no longer selects the WhatsApp Business app option to get there.

## Screens

### Authentication screen

This screen authenticates business customers using their Facebook or Meta Business Suite credentials.

![Facebook Login for Business authentication screen prompting the business customer to continue as their Facebook account](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/856009074_1646024973922817_3271244815086791706_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=rSBO_OQ4D1cQ7kNvwEyvExC&_nc_oc=Adp4QGWdfD9ZTo9zIk7aOeED9t0vzqjg0VbyXr_CRBwRB714OHxlDsw7qjwk_hFuxG0&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQSITiLb2XQkKtWUJFW6SrwIlPJZPugynEKnRLWIeryWrg&oe=6B1898BD)

### Authorization screen

This screen describes the data the business customer permits your app to access.

![Embedded Signup authorization screen listing what the business customer will be able to do after connecting their account](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/857736719_1648343150357666_5383021363628244766_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=3BZvJM-jvjEQ7kNvwELSIp8&_nc_oc=AdqKk1jvlKOGnnj_MhW4cwgDQin4S_5Mc_JQu1Ah-usJmPCxSh0R7SBjKWW41cxCJwI&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQSU92gvQa8oxxOOoWsikXw6mWy4ZF0LjbuuXMGlsIinzg&oe=6B18B0C6)

### Phone number addition screen

This screen allows the business customer to enter a new business phone number, or select an existing phone number from the dropdown, to associate with their WhatsApp account.

The phone number is the first piece of information Embedded Signup collects, before any asset selection. If the number is already in use on WhatsApp or the WhatsApp Business app, this screen shows an error such as `3441069` or `3441070`. See [Phone setup errors](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors#phone-setup-errors).

![Phone number addition screen with a dropdown to select an existing phone number or add a new one, a country code dropdown, a phone number field, and options to verify the number by text message or phone call](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/863598586_1648343187024329_8476909152629714260_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=e48KO2LTPfYQ7kNvwFbRvTu&_nc_oc=Adq97PsOrbcdMn-aXrIsMsbqwttQpkEV0OY4FL9JioUhnovWnkfWK1vKft6E6O39X2M&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQQozk8jBsViYigkHUMN_IeaEOtq-f9gFHhwukuJmGgQGw&oe=6B18A37D)

### Phone number verification screen

This screen allows the business customer to verify ownership of the business phone number they entered on the phone number addition screen. The business customer chooses whether to receive the verification code by text message or phone call, then submits the code to complete verification.

If you are providing phone numbers to your business customers, you must deliver these codes to them, or provide pre-verified numbers instead.

![Phone number verification screen with a verification code field and options to receive the code by text message or phone call](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/856630822_1646025023922812_6104267074771194303_n.png?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=iqY43ZFCpfQQ7kNvwGgGnIo&_nc_oc=AdqxUDZ0D4Yu_tFcICqqpl1KHwKAzuSwCWQZpxs5VSsdxxjU4S7Mr5VeeiAMvdOwjfM&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQSK_3Klim5ClwNzSLB5dMQVHSoNe9I7iypTqyTzSR1gIw&oe=6B18901D)

### Business asset selection screen

This screen gives business customers the option to select existing business assets, such as a Meta business portfolio and WhatsApp account (WAAC), to use with the verified phone number.

Business customers also have the option to create new assets if they have not reached their portfolio limit.

![Business asset selection screen with dropdowns to select or create a business portfolio and WhatsApp account](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/859511272_1648343180357663_6439477059927450771_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=dhqDg4S9_cMQ7kNvwF93j46&_nc_oc=AdqXKCsTXxhTOH3EcnrmBAt_tkfRf9PT5-wFejnPsvZydHCZI5A8fRkJt5SBsHmw6jg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQTL-ZpzS4E1_Abnft5l46aifmTQJnZiv2QlIYj1DTGWSg&oe=6B1893B3)

### Business asset creation screen

This screen collects the information needed to create a Meta business portfolio, WhatsApp account, and Messaging account.

Embedded Signup presents this screen when the business customer has no suitable existing asset, or chooses to create a new one.

![Business asset creation screen with fields for business name, email address, category, country, website, and time zone](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/858679021_1648343173690997_9117899944511242607_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=95FTClGF-NkQ7kNvwGxe_pk&_nc_oc=AdrV2GszWEFYxBmaIAZappqhrzXuTXkqgVdHwqPLwSNBYTEZVq9hW-zV3KyBfSZ3HEU&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQTSrKLzekxG9HH2QKxi5Oc7GhT7D4tEXI3-1_dLpAicZQ&oe=6B189384)

### Permissions review screen

This screen provides a summary of the permissions the business customer grants to your app.

![Permissions review screen listing the business portfolio, WhatsApp account, and Messaging account the app can access, and the permissions granted to the app](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/858771944_1648343183690996_3077215828391178777_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7eL0R33tB4kQ7kNvwFCE0uL&_nc_oc=AdpJlc-iGDb2q-y9NZ7iB8IGp1jJfvie8HO1SbITKyXzCcRPk2g8EPacap6-nR1OqCc&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQRJuN8XKCBP-QSCA9gk8rHzlXYTnlPRv_S8nghfHynV4g&oe=6B18A530)

### Success screen

This screen indicates that Meta successfully created and associated all of the business customer’s assets (business portfolio, WhatsApp account (WAAC), Messaging account, phone number display profile, and business phone number).

When the business customer clicks **Finish**, Embedded Signup triggers a message event containing the business customer’s `waba_id` and business phone number ID, which you must then use to onboard the business customer to the platform.

![Success screen confirming the business customer account is connected and listing the created business portfolio, WhatsApp account, and Messaging account, with a Finish button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/859038018_1648343190357662_7916746186454429207_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=dDuO34ZX7jIQ7kNvwFm0BkG&_nc_oc=Adr-Bb9IaCZNaod0DKq2HXDuDzVCTDf6F5HS-wdPqqRJkIarJGblxPPROJbpwaMkN7w&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQT9s_IOguwYlHZq3W3q9JF0yVkZ33ySZRrFuU0SBepZ1g&oe=6B18B48A)

## Coexistence flow

Coexistence lets the business keep using the WhatsApp Business app on their phone while also enabling Cloud API access on the same number.

Embedded Signup presents this flow when you have [enabled Coexistence](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users) and the business customer enters a phone number that is already in use with the WhatsApp Business app. Because v4 collects the phone number first, Embedded Signup can detect that number and enter the flow automatically, without the business customer selecting the WhatsApp Business app option.

The authentication, authorization, and phone number addition screens are the same as the default flow. The flow diverges once the business customer submits a WhatsApp Business app phone number. For the API integration steps that follow, see [Onboard WhatsApp Business app users](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

### Business profile screen

This screen displays the WhatsApp Business app account details associated with the phone number the business customer entered: the profile picture, name, phone number, category, and website the business has set in the WhatsApp Business app. The business customer reviews these details and confirms this is the account they want to onboard.

![Business profile screen showing the WhatsApp Business app account picture, name, phone number, category, and website to confirm before onboarding](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/855454872_1646024953922819_4114084166928210946_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=vpB2yjTHczgQ7kNvwHFu-bi&_nc_oc=Adprn6orIAajATEukbCIO1S6vzEzntv31_nd_dYRZShbqidd8UoD5fAPkxfR7Cfgy6E&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQRs14v7BH3-G6Rit3PWeKPQVXbx9T8wSDWCSzVpO2potQ&oe=6B18A2A0)

### Business portfolio selection screen

This screen allows the business customer to select an existing Meta business portfolio to associate with the Coexistence onboarding, or create a new one.

![Business portfolio selection screen with a dropdown to select an existing Meta business portfolio or create a new one](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/855110224_1646024950589486_7698082030909751939_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=_I6nXxIsma0Q7kNvwHanPTs&_nc_oc=Adqr5sAnlt33jI0TPT-s5Q7xV3zYc6hBdQY2VDo5FfE-RjKEugmxVYo7MfVAA_-QMvA&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQTY4MK4oLqx3PLsz7qTrlewM3K31jDKmUfsS85lDWidIQ&oe=6B18C258)

### Business creation screen

This screen allows the business customer to create a new business portfolio by entering business information: name, email address, country, and website.

![Business creation screen with fields for name, email address, country, and website to create a new business portfolio](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/855887886_1646024890589492_7001278313662818839_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=H-GkjOQNVJcQ7kNvwFnCehV&_nc_oc=Ado8VmA0EiXI6dX8r6wBZOT5vAvQfsWk_RmWBJCqb70x2qXHvnUcS4ap6uLOEJMUCCU&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQTC6g5ZeykpwmNpzs-5K2s3aDDJZbgXBuUJ0N7dHrmPzQ&oe=6B18A34E)

### QR code verification screen

This screen displays a QR code that the business customer scans from inside the WhatsApp Business app on their phone. Meta also delivers a WhatsApp message containing a link to the QR code to the same number. Once the business customer scans the QR code, the flow advances automatically.

![QR code verification screen with a scannable QR code to scan from the WhatsApp Business app and instructions to start the process](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/857555788_1646024957256152_5058792657756084435_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Egmkld94Q2AQ7kNvwGhF13e&_nc_oc=AdpZfF_cVJrTVxrcanK9NFLRYW7j2JvVcPo_UHLmVpb-39qyLXIapBKkl6CnME0jWOo&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQSXn7egTHG7N4fn3OEYVZpmk3Q-KZZ8KCNrBjgvVlFTLQ&oe=6B18BD88)

### Business information confirmation screen

This screen allows the business customer to confirm their WhatsApp account name (read-only) and select a time zone (required) for the account.

![Business information confirmation screen with a read-only WhatsApp Business account name and a required time zone dropdown](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/856842606_1646024940589487_4022394591733703664_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=EA4Ggydxf2MQ7kNvwHih7K9&_nc_oc=AdrQM16US83iylhw0qiSJ7y4gXuMlSWtF5gxbFttIduIWTMARtTXimNATLN0YiKNvyY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQQryqkvBu4vXVygRH_8JFxY3iss5gZ2d8RQ4k_jpqJ23Q&oe=6B1894CB)

### Terms and conditions review screen

This screen presents the terms and conditions the business customer must accept to complete Coexistence onboarding.

![Terms and conditions review screen listing the WhatsApp Business account access permissions to accept, with a Confirm button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/859939540_1646024967256151_1245319923988550873_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=BE3IE3LxIG0Q7kNvwHQCQrh&_nc_oc=AdoAxly2VatQVu_xPbopURYLFUfjr83txR2EE_eLvco8gC-MrdNqFpxanSn5TPQzkcQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQQv3zApSO4JyFyAMzw2mMui6OEebnuCxNY86ODCes41ww&oe=6B18BFB8)

### Coexistence success screen

This screen indicates that Coexistence onboarding completed successfully. When the business customer clicks **Finish**, Embedded Signup triggers a message event containing the business customer’s `waba_id` and business phone number ID, which you must then use to onboard the business customer to the platform.

![Coexistence success screen confirming the account is connected and the Business asset was created, with a Finish button](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/856566995_1646024963922818_324138203560195591_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Cdt-pbMQsYAQ7kNvwGWeMPc&_nc_oc=AdqKK2oQPYcxJMWnrzGn6pBk2av6m6QFJsCHS9xwqY9Aa3omy9dTpHCJ8HzDHwD3_tA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=3MJY-Wat3ZEdv9Mah-EWcw&_nc_ss=7b289&oh=00_AQRqLXUhWt65f9_DEga29J4zcKjPFLEofEvbW66G7mmiBA&oe=6B18AD0E)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *