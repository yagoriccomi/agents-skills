<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4-public-preview.md -->
```
# Version 4 Public Preview

**Warning:** **Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

Embedded Signup uses the Phone Number First flow. Both v4 and v4-public-preview serve this flow, so you do not need v4-public-preview to see it. In this flow, business customers enter and verify their phone number at the start of signup, before they create or select business assets. This surfaces phone number eligibility and verification issues earlier.

v4-public-preview is v4 with the preview UI. v4-public-preview also always shows the [display name screen](#display-name-screen), which is rolling out to v4 later. Test your integration against v4-public-preview so the screen does not break it when it reaches v4.

## Enterprise number flow

### Authorization screen

This screen describes the data the business customer will be permitting your app to access.

### Phone number entry screen

This screen lets the business customer enter a new business phone number, or select an existing phone number from the dropdown, to associate with their WhatsApp account. In v4-public-preview, the phone number is the first piece of information collected, before any asset selection.

### Phone number dropdown

The phone number dropdown offers two ways to supply a number: **Enter a new phone number**, or **Use a display name with a virtual number instead**. Below those, it lists the business phone numbers already associated with the business customer, each with its eligibility status, which the business customer can search and select from.

### Phone number verification screen

This screen lets the business customer verify ownership of the phone number entered in the previous step. The customer can choose to receive the verification code via SMS or voice call from this screen, then submit the code to complete verification.

If you are providing phone numbers to your customers, you will have to deliver these codes, or provide pre-verified numbers instead.

### Business asset selection screen

This screen lets the business customer select existing business assets, such as a Meta business portfolio and WhatsApp account, to use with the new phone number.

Customers can also create new assets if they have not reached their portfolio limit.

### New business creation screen

This screen lets the business customer create a new business portfolio or WhatsApp account if no suitable existing asset is available.

### Display name screen

This screen asks the business customer for the display name that WhatsApp users see in place of the business phone number. Embedded Signup adds the phone number with the name the business customer enters.

Embedded Signup checks the name against the [display name guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names#display-name-guidelines) as the business customer types. The **Next** button stays disabled until the name passes. Meta still [reviews the display name](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names#display-name-verification) after the flow completes.

If the business customer selects an existing phone number whose display name isn't approved, they can enter a new name here. Embedded Signup skips this screen for numbers that already have an approved display name, for phone number migrations, and for [WhatsApp Business app onboarding](#coexistence-flow).

### Permissions review screen

This screen provides a summary of the permissions the business customer is granting to your app.

### Success screen

This screen indicates that all of the business customer's assets (business portfolio, WhatsApp account, Messaging account, phone number display profile, and business phone number) were successfully created and associated.

When the customer clicks Finish, a message event is triggered containing the customer's Messaging account ID (returned in the existing `waba_id` field) and business phone number ID, which you must use to onboard the customer to the platform.

## Coexistence flow

On v4-public-preview, the Coexistence flow is off unless you opt in. To opt in, launch Embedded Signup with `featureType` set to `whatsapp_business_app_onboarding`. The flow then starts when the business customer enters a phone number that is already in use with the WhatsApp Business app. Without the opt-in, that number is rejected as not eligible. Coexistence lets the business keep using the app on their phone while also enabling Cloud API access on the same number.

### Authorization screen

This screen describes the data the business customer will be permitting your app to access.

### Phone number entry screen

This screen lets the business customer enter the phone number they want to onboard. To trigger the Coexistence flow, the customer must enter a WhatsApp Business app phone number.

### Business profile screen

This screen displays the WhatsApp Business app account details associated with the entered phone number — the profile picture, name, phone number, and website that the business has set in the WhatsApp Business app. The business customer reviews these details and confirms this is the WhatsApp Business app account they want to onboard.

### Business portfolio selection screen

This screen lets the business customer select an existing Meta business portfolio to associate with the Coexistence onboarding, or create a new one.

### Business creation screen

This screen lets the business customer create a new business portfolio by entering business information: name, country, and website.

### QR code verification screen

This screen displays a QR code that the business customer scans from inside the WhatsApp Business app on their phone. To make scanning easier, a WhatsApp message containing a link to the QR code is also delivered to the same number. Once the customer scans the QR code, the flow advances automatically.

### Business information confirmation screen

This screen lets the business customer confirm their WhatsApp account name (read-only) and select a time zone (required) for the account.

### Terms and conditions review screen

This screen presents the terms and conditions that the business customer must accept to complete Coexistence onboarding.

### Success screen

This screen indicates that the Coexistence onboarding completed successfully. When the customer clicks Finish, a message event is triggered containing the customer's Messaging account ID (returned in the existing `waba_id` field) and business phone number ID, which you must use to onboard the customer to the platform.
```