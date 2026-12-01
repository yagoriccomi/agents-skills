<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors -->
WhatsApp Business Platform

Was this helpful?

# Embedded Signup Flow Errors

Updated: Nov 14, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

This guide helps you get acquainted with the different errors that may arise during the [Embedded Signup flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) in your website or client portal.

Some errors have a newer, more specific code that replaces an older code in most cases. Both codes are listed, because the older code can still appear.

## Abandoned flow screens

If a business customer prematurely abandons the Embedded Signup flow, the Embedded Signup system sends a [message event](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation#session-logging-message-event-listener) to the browser that spawned the flow, that indicates which screen the customer was viewing when they abandoned the flow.

The `data.current_step` property value indicates which screen the customer abandoned:

```
{
  data: {
    current_step: "<CURRENT_STEP>",
  },
  type: "WA_EMBEDDED_SIGNUP",
  event: "CANCEL"
}
```

| Current step value | Corresponding screen |
| --- | --- |
| `ASSET_SELECTION` | [WhatsApp account selection screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#business-asset-selection-screen) |
| `ASSET_CREATION` | [WhatsApp account creation screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#business-asset-creation-screen) |
| `PHONE_NUMBER_SETUP` | [Phone number addition screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-addition-screen) |
| `PHONE_NUMBER_VERIFICATION` | [Phone number verification screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#phone-number-verification-screen) |
| `PERMISSIONS` | [Permissions review screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/default-flow#permissions-review-screen). Embedded Signup does not send this value, so you will not receive it. |
| `BUSINESS_ACCOUNT_SELECTION` | Business portfolio screen (legacy flow only) |
| `WABA_PHONE_PROFILE_PICKER` | WhatsApp account selection screen (legacy flow only) |
| `WHATSAPP_BUSINESS_PROFILE_SETUP` | WhatsApp account creation screen (legacy flow only) |

Embedded Signup can also send these values:

- `SAVE`: the screen shown while the business customer’s assets are saved
- `WHATSAPP_BUSINESS_APP_ONBOARDING_PHONE_CREATION`: phone number screen
- `WHATSAPP_BUSINESS_APP_ONBOARDING_QR_CODE`: QR code screen
- `WHATSAPP_BUSINESS_APP_ONBOARDING_PHONE_VERIFICATION`: phone number verification screen
- `WHATSAPP_BUSINESS_APP_ONBOARDING_ACCOUNT_VERIFICATION`: account confirmation screen

The `WHATSAPP_BUSINESS_APP_ONBOARDING_*` values come from the screens a business customer sees when they [connect their WhatsApp Business app account](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

Values marked “legacy flow only” come from an older version of the flow. The default flow does not send them. The default flow has no separate business portfolio screen. Business customers choose a business portfolio on the business asset selection screen, so abandoning there sends `ASSET_SELECTION`. If they create a new business portfolio, they do it on the business asset creation screen, which sends `ASSET_CREATION`.

## Meta Business Suite account creation errors

| Error | Description |
| --- | --- |
| An error occurred while processing this request. Please try again later. | Business account creation failed due to various reasons. Please contact support for further assistance.<br>**Suggested Solution:** Use an active Facebook account or contact support for resolution. |
| You have reached the limit for the number of Businesses you can create at this time. | There is a limit to the number of Business Accounts that you can create.<br>Suggested Solution: Please use an existing Business Account. |
| Your Facebook account is too new to create a business account. Try again in an hour. | New Facebook accounts have to wait for some time to create a Meta Business Suite account.<br>**Suggested Solution:** Use an existing active Facebook account or wait for a few hours before using your new account. You can actively use the new Facebook account during the wait period. |
| There are limits on how often you can post, comment, or do other things in a given amount of time in order to help protect the community from spam. You can try again later. | Our systems flagged your Facebook account because of suspicious behavior.<br>Suggested Solution: Use an existing, active Facebook account with no prior issues. |
| You’re no longer allowed to use Facebook Products to advertise. You can’t run ads, manage advertising assets or create new ad or business accounts. | You are unable to create new Meta Business Suite accounts due to previous suspicious behavior.<br>Suggested Solution: Use an existing, active Facebook account with no prior issues. |
| Your payment account is disabled | Previous suspicious behavior disabled your payment account. |
| A User Can Only Create One Business User At One Time | Another request to add this user to the business is still in progress. Suggested Solution: Wait a moment, then try again. |
| The name you chose for your business isn’t valid. Consider using xxx. | Invalid business name. Suggested Solution: Add a valid name that matches the name of your business. |

## WhatsApp Business account creation errors

| Error | Description |
| --- | --- |
| Cannot Edit Verified Name: Name verification already in progress. | Edit name is not allowed when name verification already in progress. Suggested Solution: Please try again when the current name verification request is completed. |
| User does not have permission to create WhatsApp Business Accounts. | You do not have the Admin level permission needed to create WhatsApp Business Accounts under the Business Account you selected. Suggested Solution: Get Admin access to the Business Account to proceed or select an account you have Admin permissions for. |
| You can only create a limited number WhatsApp Business Accounts before your business and WhatsApp account verification is complete. You can create additional accounts after you are verified. | You tried to create multiple WhatsApp Business Accounts under an unverified business. Suggested Solution: You can create additional WhatsApp Business Accounts only when Business Verification and WhatsApp account checks are complete. Start Business Verification for the account by visiting Meta Business Suite. |
| The Meta Business Account that you selected can’t be verified. Go back to the previous screen to select a different account, or go to Meta Business Suite for support. | The Meta Business Account selected doesn’t comply with our policies to use the WhatsApp Business Platform and couldn’t be verified. Suggested Solution: Visit your Meta Business Suite account to get more information about this Facebook Business Account. If your Business Verification submission is rejected, you should have received an email notification with the detailed reasons. You could try resubmitting your Business Verification if you think this was an error or create a WhatsApp Business account using a Meta Business Account that has already been verified. |
| Something has gone wrong. You will need to contact support and try again. | This could be an intermittent issue on WhatsApp. Suggested Solution: You can retry the flow in a few minutes. |

## Phone setup errors

| Error | Description |
| --- | --- |
| Phone Number has been blocked. Please check alert prompt in<br>WhatsApp Manager Overview or follow instructions in Business Support Home. | If WhatsApp blocks a phone number, you cannot add it to a WABA. Suggested Solution: You can find out the reason why your phone number is blocked and solutions to resolve it<br>by checking the alert prompt in WhatsApp Manager Overview or following instructions in [Business Support Home⁠](https://business.facebook.com/business-support-home).<br>If you believe your phone number is blocked by error, please contact support. |
| You have already linked the maximum number of phone numbers allowed for this Business Account. Delete a phone number to continue or<br>request additional numbers. [Learn more about phone number limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers). | A phone number limit currently applies across all WhatsApp Business account creation. Please refer to [Register Phone Number](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers#register-phone-number) for more info about these limits. Suggested Solution: Please ask business admin of the WhatsApp Business account to follow steps under Delete Phone Number from a Waba in Phone Numbers doc or contact direct support to request register more than 20 phone numbers across all your WABAs. |
| This phone number already exists in your list of phone numbers. | You are trying to add a phone number that already exists in your WhatsApp Business account. Suggested Solution: Go back into the flow or restart the flow to select the existing phone number. |
| This phone number is already registered to a WhatsApp account. To use this number, disconnect it from the existing account. Then, return to this page and try again. It can take up to 3 minutes for the number to refresh. | Code `2494064`. You already registered the phone number on our platform (that is, WhatsApp, WhatsApp Business App, or WhatsApp Business API). Suggested Solution: [Deregister the number](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/migrating-phone-numbers-among-solution-partners-via-embedded-signup) if you want to use it, or register a new number.<br>In most cases, Embedded Signup now returns a more specific code instead: `3441069`, `3441070`, `3441067`, `2655145`, [`2655123`](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors#whatsapp-business-app-user-onboarding), or [`3441093`](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors#whatsapp-business-app-user-onboarding). |
| This number is already registered on WhatsApp. To connect it, move it to the WhatsApp Business app on your phone, then try again. Or enter a different number. | Code `3441069`. The number is registered on WhatsApp, not the WhatsApp Business app, and you support onboarding WhatsApp Business app users. Suggested Solution: Your client can [move the number to the WhatsApp Business app⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F3059780464322392&h=AUB64SkFsP0-Sn7QzU6kfGVMV6Lzj10oTEWIlEy7K7jfNPMfS9oX2j4YvYL6th6-BH8e4WQr0HGSdIIHzhYYwmMURhp519MJRoCMHZoOEMlKrdL42c_7uC1uSmdJ-ZaQ21WshRTw9G5Sbw), then connect it as a [WhatsApp Business app user](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users). Or they can enter a different number. See [Migrate an existing WhatsApp number to a business account](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/migrate-existing-whatsapp-number-to-a-business-account). |
| This number is already in use on WhatsApp or the WhatsApp Business app, and this partner can only connect numbers that aren’t. Enter a different number. | Code `3441070`. The number is in use on WhatsApp or the WhatsApp Business app, and you don’t support onboarding WhatsApp Business app users. Suggested Solution: Your client can enter a different number, or delete the WhatsApp account on the number first. See [Migrate an existing WhatsApp number to a business account](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/migrate-existing-whatsapp-number-to-a-business-account). |
| This number is on the WhatsApp Business app, and this partner can’t connect Business app numbers yet. Use a number that isn’t on the WhatsApp Business app, or ask the partner if they plan to support it. | Code `3441072`. The number is on your client’s WhatsApp Business app, and you don’t support onboarding WhatsApp Business app users. Suggested Solution: To connect these numbers, support [WhatsApp Business app user onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users). Otherwise, your client can enter a number that isn’t on the WhatsApp Business app. |
| This number is already on a WhatsApp Business account in a business portfolio you don’t manage. Ask an admin of that portfolio for admin access, or to remove the number. Or enter a different number. | Code `3441067`. The number is on a WhatsApp Business account in a business portfolio that your client doesn’t manage. Suggested Solution: Your client can ask an admin of that portfolio for admin access, or to remove the number. Or they can enter a different number. |
| Your business portfolio requires two-factor authentication on your Facebook account. Turn it on, then try again. | Code `3441071`. The business portfolio that owns the number requires two-factor authentication, and your client hasn’t turned it on. Suggested Solution: Your client can [turn on two-factor authentication⁠](https://accountscenter.facebook.com/password_and_security/two_factor/) for their Facebook account, then try again. |
| This number is already on another WhatsApp Business account in your business portfolio. Remove it from that account in WhatsApp Manager, then try again. Or enter a different number. | Code `3441090`. The number is on a different WhatsApp Business account in your client’s business portfolio. Suggested Solution: Your client can remove the number from that account in WhatsApp Manager, then try again. Or they can enter a different number. |
| This number is connected to the Meta Business Suite inbox, so it can’t be shared with a partner. Disconnect WhatsApp from the inbox, then try again, or enter a different number. | Code `3441073`. The number’s WhatsApp Business account is connected to the Meta Business Suite inbox. Suggested Solution: Your client can disconnect WhatsApp from the inbox using the link in the error, then try again. Or they can enter a different number. |
| This number’s account is managed by a partner on behalf of a business, so it can’t be connected here. Remove the number from that account first, or enter a different number. | Code `3441074`. A partner manages the number’s WhatsApp Business account on behalf of a business. Suggested Solution: Your client can remove the number from that account first, or enter a different number. |
| This number has two-step verification turned on. Turn it off for this number, then try again. | Code `3441075`. The number has two-step verification turned on. Suggested Solution: Your client can turn off two-step verification for the number using the link in the error, then try again. |
| This number’s display name isn’t approved yet. Wait for approval or update the name, then try again. | Code `3441076`. The number’s [display name](https://developers.facebook.com/documentation/business-messaging/whatsapp/display-names) isn’t approved. Suggested Solution: Your client can wait for approval, or update the name using the link in the error, then try again. |
| You can’t create a WhatsApp Business account because the Facebook account you’re signed in with is restricted from managing business assets. To resolve this, review the restriction in Business Support Home. Or ask someone else in your business to complete this setup. | Code `2655145`. Your client’s Facebook account is restricted from managing business assets. Suggested Solution: Your client can review the restriction in [Business Support Home⁠](https://www.facebook.com/accountquality/advertising_access?enforcement=1), or ask someone else in their business to complete setup. |
| We couldn’t check this number. Check your connection and try again. | Code `3441099`. The request to check the number timed out or didn’t go through. Suggested Solution: Your client can check their connection and try again. |
| Your verified name violates WhatsApp guidelines. Please edit your verified name and try again. | The name used for the phone number’s business profile does not meet our guidelines. Suggested Solution: Please reference the [Display Name guidelines⁠](https://www.facebook.com/business/help/757569725593362) and try again. |
| Something has gone wrong. You will need to contact support and try again. | There was a problem in creating the phone number’s Business Profile. Suggested Solution: Re-enter the correct Business Profile name according to the [Display Name guidelines⁠](https://www.facebook.com/business/help/757569725593362) and other details. |

## Phone verification errors

| Error | Description |
| --- | --- |
| Phone number ownership is already verified. | This phone number has already been verified. |
| Code couldn’t be verified: You tried to register this number too many<br>times. Try again later. | WhatsApp Business APIs only allow a limited number of phone number OTP verification attempts. Suggested Solution: Please try again later. |
| Your phone number doesn’t appear to be valid. Please double check it, or try again after 5 minutes. | An incorrect phone number was entered or numbers of this format are not supported.<br>**Suggested Solution:** Make sure the number is operational and verified by a telecom provider. Interactive Voice Response (IVR) numbers are not currently supported. |
| You’ve tried too many invalid verification codes. | To block spam, the system only allows a limited number of verification attempts. Suggested Solution: Wait for the time shown in the error message. Then come back to the flow and select existing accounts and phone numbers to verify again. |
| There was an error verifying this phone number. Please try again later. | There was a problem with the verification code. Suggested Solution: Please try again later. |
| You have requested your code too many times. | To block spam, the system only allows a limited number of verification tries. Suggested Solution: The system limits the number of times you can request a code within a certain time frame. Come back to the flow later and select existing accounts and phone numbers to request a code again.<br>The newer codes [`3441082` and `3441101`](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/errors#otp-verification) show how long to wait. |

## Ad accounts

| Code | Description | Resolution |
| --- | --- | --- |
| 2655081 | You've reached the maximum number of ad accounts allowed for your business. To increase your ad account limit, make a payment, verify your business, and continue using our platform in good standing. | Increase your ad account limit by making a payment or completing [business verification⁠](https://www.facebook.com/business/help/2058515294227817). |
| 2655055 | Error linking WhatsApp Business account with Ad account. Please try again. | Try again. |
| 1752004 | One or more of the ad accounts in your Meta Business Suite are currently in bad standing or in review. All of your accounts must be in good standing to create or add new ad accounts. | 1\. Go to [Business Support Home⁠](https://www.facebook.com/business-support-home).<br>2\. Select your business.<br>3\. Select your ad account to view any issues and available resolution options. |
| 1752140 | You've reached your ad account maximum. You can increase your limit by making a payment on your business account. See your ad account limit in Meta Business Suite (go to Business Settings, then Business Info). | 1\. Make a payment at [Billing⁠](https://www.facebook.com/ads/manager/account_settings/account_billing/) to increase your limit.<br>2\. Check your current limit in your [settings⁠](https://business.facebook.com/settings) \> Business Info.<br>3\. Manage existing ad accounts at [Meta Business Suite⁠](https://business.facebook.com/) \> Accounts > Ad Accounts. |
| 2455008 | You've reached the maximum number of ad accounts allowed for a new business account. You'll be able to create more ad accounts after several weeks of following our policies or completing business verification. | 1\. Continue to follow Meta policies to increase your ad account limit.<br>2\. Complete [business verification⁠](https://www.facebook.com/business/help/2058515294227817) |
| 2494149 | There was an error creating your ad account. Please try again. | Try again. |
| 2446325 | This business account does not comply with our advertising policies or standards. Visit Business Support Home to resolve account issues. | Visit [Business Support Home⁠](https://www.facebook.com/business-support-home) to resolve any account issues. |
| 1690214 | Your payment account is disabled. Contact the financial admin for this account or submit an appeal. | [Submit an appeal⁠](https://www.facebook.com/help/contact/391647094929792). |

## Business account limits

| Code | Description | Resolution |
| --- | --- | --- |
| 2388098 | You can only create a limited number of WhatsApp Business Accounts before your business verification and WhatsApp account checks are complete. You can create additional accounts after you are verified. | Follow [Partner-led Business Verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) or submit documentation to start [business verification⁠](https://www.facebook.com/business/help/2058515294227817). |
| 1752089 | A user can only create one business account at a time. | A user can only create one business account at a time |
| 2494067 | You've reached the maximum number of WhatsApp accounts for this business portfolio. Remove WhatsApp accounts you no longer need, then try again. | Go to [Meta Business Suite⁠](https://business.facebook.com/) \> Settings > Accounts > WhatsApp Accounts and remove WhatsApp accounts you no longer need. Messaging accounts don't count toward this limit. |
| 1690114 | You have reached the limit for the number of Businesses you can create at this time. | Delete a business and try again. |

## Business account names

| Code | Description | Resolution |
| --- | --- | --- |
| 1690089 | System users cannot have duplicate names. Please use another name. | Use a different name. |
| 1690091 | The name provided is not valid. | Use a different name. |
| 1690062 | The name provided is already in use. Please choose a different name. | Use a different name. |
| 2593010 | Your WABA name length exceeds max length (255 characters). Enter a shorter name. | Enter a shorter name less than or equal to 255 characters. |
| 3771014 | The link you entered is not valid. | Enter a valid link. |
| 2388010 | Cannot edit verified name | See specific details in error message. |
| 2388009 | Verified name is invalid | See specific details in error message. |
| 1690090 | The name you chose for this Meta Business Suite is not valid. Please choose another. | Use a different name. |

## CAPTCHA

| Code | Description | Resolution |
| --- | --- | --- |
| 2655091 | Please complete the CAPTCHA challenge before creating a business account. | Complete the CAPTCHA challenge before creating a business account. |

## WhatsApp Business app user onboarding

| Code | Description | Resolution |
| --- | --- | --- |
| 3441062, 3441041 | The phone number you have entered is not associated with the business you selected. To continue, you need to unlink this phone number from that business or enter a different number. | 1\. Enter a number associated with the business you selected.<br>2\. Unlink the WhatsApp account associated with the entered number: Go to Meta Business Suite > Settings > Accounts > WhatsApp Accounts > Remove Account.<br>3\. Unlink the phone number by deleting the number: Go to WhatsApp Manager > Phone Numbers tab. |
| 2655127 | The phone number you entered is not linked to the selected business: <business name>. To proceed, please unlink this phone number. | Unlink the WhatsApp account associated with the entered number: Go to Meta Business Suite > Settings > Accounts > WhatsApp Accounts > Remove Account. |
| 3441103 | This number belongs to a different business portfolio than the one you selected. If you manage that portfolio, go back and select it. Otherwise, enter a different number. | Go back and select the business portfolio that owns the number, or enter a different number. |
| 3441045 | Your phone number isn't eligible to connect to the WhatsApp Business Platform. | More activity on the WhatsApp Business App is needed to help determine eligibility. |
| 3441077 | This number isn't eligible yet. Keep using it in the WhatsApp Business app and try again later, or enter a different number. | Keep using the number in the WhatsApp Business app and try again later, or enter a different number. |
| 2655095, 2655048 | Your phone number isn't registered with WhatsApp Business. To use this feature, register your number with the WhatsApp Business app or enter a different number. | 1\. [Register a phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration) through the WhatsApp Business app.<br>2\. Enter a different number already connected to WhatsApp Business to continue. |
| 3441042 | This feature is unavailable for phone numbers from this region. Enter a phone number from a different region to continue. | Enter a phone number from a different region. |
| 2655093 | The business is already sharing this WhatsApp Business account with a partner. Switching partners is not supported in this flow. Disconnect the current partner in the WhatsApp Business App, then return here to connect a new partner. | 1\. Disconnect the current partner in the WhatsApp Business App <br>2\. Connect a new partner. |
| 3441091 | This number's WhatsApp Business account is billed through another partner, so it can't be connected here. Enter a different number. | Enter a different number. To connect this number instead, see [Switch partners and remove previous line of credit](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/support/business-customer-support#switch-partners-and-remove-previous-line-of-credit). |
| 2655123, 2655082 | The phone number is already linked to a Facebook Page. To continue, you need to unlink your account or enter a different phone number to continue. | To unlink a Facebook Page from a business portfolio:<br>1\. Go to [Meta Business Suite⁠](https://business.facebook.com/).<br>2\. Select your business.<br>3\. Navigate to Settings > Accounts > Pages > Remove. |
| 3441049 | This phone number is already registered with the product. To use it here, disconnect it from the current account by opening the WhatsApp Business App, then go to Settings > Account > Business Platform. Select the connected business platform and tap "Disconnect". Please wait 15 minutes before retrying this process. | Disconnect it from the current account by opening the WhatsApp Business App, then go to Settings > Account > Business Platform. Select the connected business platform and tap "Disconnect". Please wait 15 minutes before retrying this process. |
| 3441079 | This number's WhatsApp Business account is already connected to another product, so it can't be connected here. Disconnect it from that product first, then try again. Or enter a different number. | In the WhatsApp Business app, go to Settings > Account > Business Platform, select the connected business platform, and tap Disconnect. Wait 15 minutes, then try again. |
| 3441030 | The phone number you entered is already registered. To proceed, enter a different phone number or deregister the current one. | Enter a different phone number or deregister the current one. [About deregistering phone numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/registration#register) |
| 3441095 | This number's WhatsApp Business account is already connected to another product, so it can't be connected here. Disconnect it from that product first, then try again. Or enter a different number. | Disconnect the number from the product it's connected to, then try again. Or enter a different number. |
| 3441047 | This feature is not available for accounts using marketing messages. Please select a different WhatsApp Business account to continue. | Please select a different WhatsApp Business account to continue. |
| 3441104 | This number is used for business broadcasts in the WhatsApp Business app, so it can't be connected here. Enter a different number. | Enter a different number. |
| 4563015 | Update your WhatsApp Business App to the latest version to use this phone number. | Update your WhatsApp Business App to the latest version. |
| 2655094 | Please disconnect your business platform to continue. Go to your WhatsApp Business App > Settings > Account > Business Platform. Click on the connected business platform and "Disconnect". Please wait for 15 minutes before retrying. | Go to your WhatsApp Business App > Settings > Account > Business Platform. Click on the connected business platform and "Disconnect". Please wait for 15 minutes before retrying. |
| 3441060 | This number is connected to Meta Business Agent in the WhatsApp Business app. To use it here, open Meta Business Agent in the app, go to Response settings and tap Disconnect AI. | In the WhatsApp Business app, open Meta Business Agent, go to Response settings and tap Disconnect AI. |
| 3441061 | Your phone number is already linked to Automatic Events. To use it for Embedded Signup, turn off Auto lists in Business Tools > Lists in your WhatsApp Business app. | In the WhatsApp Business app, go to Business Tools > Lists and turn off Auto lists. Then try again. |
| 3441106 | Your phone number is linked to Automatic Events. To use it here, turn off Auto lists in Business Tools > Lists in your WhatsApp Business app, then try again. | In the WhatsApp Business app, go to Business Tools > Lists and turn off Auto lists. Then try again. |
| 2655111 | Partner app lacks required advanced WhatsApp Business Management and messaging permissions for onboarding. Request these permissions through the app review process. | Request advanced access to the WhatsApp Business Management and messaging permissions through App Review. |
| 3441107 | This partner's app isn't set up yet to connect WhatsApp Business app numbers. Contact the partner, or use a number that isn't on the WhatsApp Business app. | Request advanced access to the WhatsApp Business Management and messaging permissions through App Review. |
| 3441055 | The WhatsApp Business Account linked to this phone number is offboarding and cannot be onboarded at this time. | Wait until the offboarding finishes, then try again. |
| 3441093 | This number is still being disconnected from a previous connection. This can take from a few minutes to more than a day. Try again later, or enter a different number. | Wait until the number is disconnected, then try again. Or enter a different number. |
| 2655084 | Your account access has been restricted. To continue, visit Business Support Home. | Visit Business Support Home to resolve any account issues. |
| 2655086 | There are no active WhatsApp Business accounts associated with this phone number. You can create a new account by visiting the Business Help Center. | Create a new WhatsApp Business account, or enter a different phone number. |
| 3441105 | This number's WhatsApp Business account has been deleted or is being deleted, so it can't be connected. Enter a different number. | Enter a different number. |
| 3441056 | The business you selected has one or more ad accounts in an invalid state. Go to Business Support Home to resolve any issues with your ad accounts. | Go to Business Support Home and resolve the issues with your ad accounts. |
| 3441100 | This number can't be used because the business portfolio it belongs to has ad accounts with issues. If you manage that portfolio, fix them in Business Support Home. Otherwise, enter a different number. | If your client manages that business portfolio, they can fix the ad accounts in [Business Support Home⁠](https://www.facebook.com/business-support-home). Otherwise, enter a different number. |
| 3441065 | This phone number is registered as an authorized agent and cannot be connected to a different business platform. To change the connection, ask your company administrator to remove you as an authorized agent first, then try again. | Ask your company administrator to remove you as an authorized agent, then try again. |

## OTP verification

| Code | Description | Resolution |
| --- | --- | --- |
| 2593037 | An error occurred while requesting your phone number verification code. Try again or reach out to support if the issue continues. | Try again or reach out to [Business Support Home⁠](https://www.facebook.com/business-support-home) if the issue continues. |
| 2593039 | An error occurred while verifying your phone number verification code. Try again or reach out to support if the issue continues. | Try again or reach out to [Business Support Home⁠](https://www.facebook.com/business-support-home) if the issue continues. |
| 2494158 | You have requested a verification code too many times. Please try again later. | Try again or reach out to [Business Support Home⁠](https://www.facebook.com/business-support-home) if the issue continues. |
| 2388367 | You have requested a verification code too many times. Try again later. | Wait, then try again later. If codes keep failing to send, reach out to [Business Support Home⁠](https://www.facebook.com/business-support-home). |
| 3441101 | You've asked for too many codes. Wait <wait time>, then request a new code. | Wait for the time shown in the error, then request a new code. Requests made during the wait return 2388367. |
| 2388091 | Code Couldn't Be Sent | See error message for specific details. |
| 3441082 | This number has asked for too many codes. You can request a new one in <wait time>. | Wait for the time shown in the error, then request a new code. |
| 3441083 | We couldn't send a text to this number. Check the number, or get the code by voice call. | Check the number, or request the code by voice call. |
| 3441084 | WhatsApp can't send a code to this number. If it's already registered on WhatsApp or the WhatsApp Business app, enter a different number. Otherwise, try again in a few minutes. | If the number is registered on WhatsApp or the WhatsApp Business app, enter a different number. Otherwise, try again in a few minutes. |
| 3441085 | We couldn't send a code. Wait a few minutes, then request a new one. | Wait a few minutes, then request a new code. |
| 2388093 | Code Couldn't Be Verified | See error message for specific details. |

## Partner-led business verification

| Code | Description | Resolution |
| --- | --- | --- |
| 2494030 | Your business verification is in progress and must be completed before you can create a WhatsApp Business account. Go to Meta Business Suite > Security Center > Business Verification to check the status. | Go to [Meta Business Suite⁠](https://business.facebook.com/) \> Security Center > Business Verification to check on your Business Verification status. |
| 2494143 | This business has started or attempted Partner-led business verification with another partner already. Currently, multiple partners performing Partner-led business verification for the same client business is not supported. The client business can either continue Partner-led business verification with the existing partner, or apply for Meta Business Verification instead. | The client business can either continue [Partner-led Business Verification](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-led-business-verification) with the existing partner, or apply for Meta Business Verification instead. |

## Phone number limits

| Code | Description | Resolution |
| --- | --- | --- |
| 3441051 | The phone number entered is invalid. Please verify it and try again or provide a new number. | Verify the number and try again. You also get this code when WhatsApp rejects the number's format. |
| 2655011 | The phone number is not linked to a WhatsApp Business account. Verify the number or use a different one. | Verify the number and try again. |
| 2388002 | Cannot add phone number. | See error message for specific details. When WhatsApp rejects the number's format, you get 3441051 instead. When WhatsApp can't check the number, you get 3441102. |

## Public test numbers

| Code | Description | Resolution |
| --- | --- | --- |
| 2655076 | You are unable to create virtual numbers. Check account status in Business Support Home. | Check account status in [Business Support⁠](https://www.facebook.com/business-support-home/) home.<br>Select your business > WhatsApp Accounts > WhatsApp account to check if there are any restrictions on your account. |
| 2655005 | WhatsApp numbers are currently unavailable. Try again. | Try again. |

## Rate limiting

| Code | Description | Resolution |
| --- | --- | --- |
| 3441033, 3441046 | You have tried too many times. Try again later. | Try again later. |
| 1390006 | Warning! You are engaging in behavior that may be considered annoying or abusive by other users. Facebook's systems determined that you were going too fast when taking an action. You must significantly slow down. Further misuse of site features may result in a temporary block or your account being permanently disabled. | Try again later. |
| 1675004 | You have made too many requests in a short period of time. Please wait a few minutes before trying again. | Try again later. |
| 1390008 | There are limits on how often you can post, comment, or do other things in a given amount of time in order to help protect the community from spam. You can try again later. | Try again later. [Learn more about feature limits.⁠](https://www.facebook.com/help/177066345680802) |

## Shared accounts

If sharing the WhatsApp Business account fails when your client finishes the flow, the error shows the code of the sharing failure.

| Code | Description | Resolution |
| --- | --- | --- |
| 2655049 | This account is already shared with another partner. You can unshare this account with your partner, or create a new WhatsApp Business account. | You can unshare this account with your partner, or create a new WhatsApp Business account. [About shared accounts.⁠](https://www.facebook.com/business/help/524220081677109?id=2129163877102343) |
| 2494029 | Your account wasn't able to be shared at this time. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2593072 | The WhatsApp Business account ID you entered (or selected) does not exist or cannot be accessed. | Please choose a different account to continue. |
| 2494028 | This account is shared with another partner. You can unshare this account or create a new WhatsApp Business account. | You can unshare this account or create a new WhatsApp Business account. [About shared accounts⁠](https://www.facebook.com/business/help/524220081677109?id=2129163877102343&ref=search_new_1) |
| 2494091 | Before you can share a WhatsApp Business account, the Solution Partner has to complete Business Verification. | The Solution Partner has to complete the business verification. |
| 2494120 | This WhatsApp Account Can't Be Shared. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2494119 | Duplicate Service Provider Cannot Exist Under Parent WABA | This account is already shared. |
| 2494027 | WhatsApp business accounts that are created on behalf of another business can’t be shared. Please try again with a different account. | Select a different WhatsApp Business account. |
| 2593074 | We couldn't find your business information | Try again. If the error continues, contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2655113 | This account can't be shared with this partner. Learn more about shared accounts, or contact support. | See [About shared accounts⁠](https://www.facebook.com/business/help/524220081677109?id=2129163877102343), or contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2655114 | This account can't be shared this way. Try sharing from your partner's setup page, or learn more about shared accounts. | Have your client start again from your Embedded Signup flow. [About shared accounts⁠](https://www.facebook.com/business/help/524220081677109?id=2129163877102343) |

## System errors

| Code | Description | Resolution |
| --- | --- | --- |
| 1675030 | Error performing query. | Try again later. |
| 1675012 | There was a problem with this request. Try again later. | Try again later. |
| 2593030 | Your account couldn't be created. Try again later or visit Business Support Home to file a case. | Try again later or contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 1357053 | Your account is currently restricted from performing this action, please review your account. | Please review your account. |
| 1752224 | A previous attempt to create the Business relationship is already in progress. | Try again. |
| 1752206 | The user cannot be added to the business. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 3441003 | Please retry in some time or reach support to get issue fixed. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 3441102 | Something went wrong while checking this number. Try again in a few minutes. | Try again in a few minutes. During the phone number check, you get this code instead of 3441003. |
| 2593035 | Something went wrong while creating your phone number. Check that your number is correct and try again. If the issue persists, contact support for help. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 4056009 | Error occurred while setting up your account. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 1690061 | Asset already belongs to this Meta Business Suite. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 1349246 | The following business assets were not granted the requested permissions. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2655069 | Error Accepting Marketing Messages API for WhatsApp TOS. Please try again. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |
| 2494102 | Check the handle provided for the uploaded media in the request. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/). |

## WhatsApp Business account restricted

| Code | Description | Resolution |
| --- | --- | --- |
| 2655121, 2655089, 3441040 | You cannot proceed with this operation since your WhatsApp Business account is currently restricted. To continue, select a different WhatsApp Business account or visit Business Support Home to resolve any issues with your account. | Visit [Business Support⁠](https://www.facebook.com/accountquality/advertising_access?enforcement=1), find your account and identify if there are any issues with the account. Submit an appeal if there is one. |
| 3441092 | This number can't be used because the account it belongs to is restricted. If you manage that account, see details in Business Support Home. Otherwise, enter a different number. | If your client manages that account, they can see details in [Business Support Home⁠](https://www.facebook.com/business-support-home). Otherwise, enter a different number. |
| 2388107 | To add a phone number, you'll need to address any restrictions on this account. To resolve this, visit Business Support Home. | See details in the [Business Support⁠](https://www.facebook.com/accountquality/advertising_access?enforcement=1) |
| 3441088 | This phone number is blocked on WhatsApp and can't be used. If it's your number, learn about account bans. Or enter a different number. | If it's your client's number, they can [learn about account bans⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F465883178708358&h=AUB64SkFsP0-Sn7QzU6kfGVMV6Lzj10oTEWIlEy7K7jfNPMfS9oX2j4YvYL6th6-BH8e4WQr0HGSdIIHzhYYwmMURhp519MJRoCMHZoOEMlKrdL42c_7uC1uSmdJ-ZaQ21WshRTw9G5Sbw). Otherwise, enter a different number. This code replaces 2388107 and 2655084 when WhatsApp blocked the number. |
| 2859015 | You have been temporarily blocked from performing this action. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/) to see restrictions on your accounts. |
| 1784028 | Your business is prohibited from advertising, including pixel creation. | Contact [Business Support⁠](https://www.facebook.com/business-support-home/) to see restrictions on your accounts. |
| 1404163 | You're no longer allowed to use Meta technologies to advertise. You can't run ads, manage advertising assets, or create new ad accounts or business portfolios. | See details in the [Business Support Home⁠](https://www.facebook.com/accountquality/advertising_access?enforcement=1) |

## Pages

| Code | Description | Resolution |
| --- | --- | --- |
| 1690181 | You cannot claim this page. You are not an admin on this page or you only have access via an agency. | Get a page admin to add you as an admin to the page or ask the page admin to complete this action. |
| 1752069 | As a security precaution, you aren't allowed to approve a request to add this Page to a Meta Business Suite account because you were added as an admin on the Page less than a week ago. | Try again later. |

## Authentication

| Code | Description | Resolution |
| --- | --- | --- |
| 2859009 | To continue working in your account, you'll need to enable two-factor authentication. Navigate to the [business settings page⁠](https://business.facebook.com/settings/) to set up now. | Follow the link in the error description. |
| 2859030 | Please retry this action in a few minutes. | Your client recently logged in on a new device. To help keep the account safe, some business actions are paused for a short time after a new login. Ask your client to wait and try again later, not right away. After the wait, they may see error 2859009 and need to complete two-factor authentication. |
| 2859043 | You're attempting to access this business from a new device or location. To help keep your account safe, please refresh this page to start verification, or navigate to the business home page and verify when prompted. | Follow the link in the error description. |
| 3441086 | To keep your business safe, we need to confirm it's you. Finish the security check in a new tab, then come back here and click Next. | Your client can finish the security check from the link in the error, then come back to the flow and click Next. |
| 2136001 | A challenge is required to process this secured action. | Complete the security check that appears. The save then continues. |
| 4612001 | You need to set up two-factor authentication in your profile settings. Go to Facebook Account Center, then select password and security settings to make your changes. | Follow the link in the error description. |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *