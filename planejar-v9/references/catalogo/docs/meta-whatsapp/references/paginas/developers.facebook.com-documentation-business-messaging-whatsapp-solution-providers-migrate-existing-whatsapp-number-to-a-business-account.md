<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/migrate-existing-whatsapp-number-to-a-business-account -->
WhatsApp Business Platform

Was this helpful?

# Migrate an existing WhatsApp number to a business account

Updated: Nov 14, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/migrate-existing-whatsapp-number-to-a-business-account.md)

To use an existing WhatsApp phone number with Cloud API, you must either delete your WhatsApp account, or [move the number to the WhatsApp Business app⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F3059780464322392&h=AUCEqzh1sn8IzZuekSv_pYXpEPzM5fPvd-OLSsXf_-kMnTMVGKp29hXx-5zNljrHRCoZIRtbs8nGcpCTjiFJXkcmMWFEQAHVJCuXhHVB8k3e8jEpejbNgj1oOXo90Gs8laMnhJrTxaSIiA) and then onboard to the platform [using a partner⁠](https://business.facebook.com/messaging/partner-showcase) who supports [business app number onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users).

To use an existing WhatsApp Business app phone number with Cloud API, you must either delete your account, or onboard to the platform [using a partner⁠](https://business.facebook.com/messaging/partner-showcase) who supports [business app number onboarding](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users). **Remember to back up your chat history from the WhatsApp Business App. These are guides on how to do so for [Android⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F744445782709185%2F%3Fhelpref%3Dfaq_content&h=AUCEqzh1sn8IzZuekSv_pYXpEPzM5fPvd-OLSsXf_-kMnTMVGKp29hXx-5zNljrHRCoZIRtbs8nGcpCTjiFJXkcmMWFEQAHVJCuXhHVB8k3e8jEpejbNgj1oOXo90Gs8laMnhJrTxaSIiA) or [iOS⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F180225246548988%2F&h=AUCEqzh1sn8IzZuekSv_pYXpEPzM5fPvd-OLSsXf_-kMnTMVGKp29hXx-5zNljrHRCoZIRtbs8nGcpCTjiFJXkcmMWFEQAHVJCuXhHVB8k3e8jEpejbNgj1oOXo90Gs8laMnhJrTxaSIiA).**

If you delete your WhatsApp Business app phone number and then register it for use with Cloud API using the steps below, your existing messaging history will be lost, and you will be unable to use that number with the WhatsApp Business app again, unless you deregister the number from Cloud API. If you onboard via a partner who supports business app number onboarding, you will be able to use both the WhatsApp Business app and the partner’s app concurrently, and your messaging history will be preserved.

## Deleting a WhatsApp or WhatsApp Business app account

1. Open WhatsApp or WhatsApp Business app on your Android or iPhone.

2. Navigate to **Settings > Account**.

3. Select **Delete my account.** Messages sent to this phone number will be queued in the meantime.

4. Follow the steps to delete the WhatsApp account for that phone number. **It may take up to 3 minutes for the disconnected number to become available.**


![WhatsApp Settings screen on Android with the Account option highlighted in the menu list](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/53155930_1040983749443056_7137221020057862144_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=zMu3xjZkbfkQ7kNvwG-vTpA&_nc_oc=AdqRfzc1hG0SiYB5_RQQR6pzWyJwFkR2X1t47njSC1fseZAHNel0PmYoNQP8IfNS9Pk&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4wfAXOZkew-EJVQYrvzjGA&_nc_ss=7b289&oh=00_AQRyF6DYpEaheSx08FpxXmkboqbeH9a4744Ouw9bst6C1g&oe=6B18B781)

_Account Settings_

![WhatsApp Account settings screen with the Delete my account option highlighted at the bottom of the list](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/53231721_413403332756635_1839237629032267776_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=UjvLxwJ2FoYQ7kNvwFBoP-f&_nc_oc=AdrFJIVX-kLpWz_GaKCs4ws2hH_UoYyl_yqle1lcbX6mW-LKIKVXEnNZ8pu9_EtcTVk&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=4wfAXOZkew-EJVQYrvzjGA&_nc_ss=7b289&oh=00_AQQ4wxlf5SiBUeA3q1hG0jTu446i6lDQeHBIFC76DZGX8g&oe=6B18CEDA)

_Delete My Account_

![WhatsApp Delete my account screen with country code, phone number field, and a Delete My Account button](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/53128269_407915336420893_2688327795590823936_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=D6Vs30yc7ZwQ7kNvwGv0X6o&_nc_oc=AdpU_N8lZS_PuR1WjXxkeL-rxa00pOTNNWl7z0yKhRkeWBD8KnI9-8DAaT_xlwu6M88&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4wfAXOZkew-EJVQYrvzjGA&_nc_ss=7b289&oh=00_AQQsEr2SfNmVUF6C00vK7fxJ_jDARcUPeGm2bTIg20L3vA&oe=6B18B53F)

_Deletion Steps_

Once the number is available, follow the instructions to [Add a Phone Number](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *