<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls -->
WhatsApp Business Platform

Was this helpful?

# Business-Initiated Calls

Updated: Nov 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls.md)

## Overview

The Calling API lets your business call WhatsApp users.

The WhatsApp user controls when your business can call them by [granting call permissions to your business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions).

### Call sequence diagram

![Business-initiated call sequence diagram showing flow between business, Cloud API, and WhatsApp user](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561795972_1339317917926859_882777793042649890_n.jpg?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Qz8d_zQMd68Q7kNvwFcD72F&_nc_oc=AdqedLgjt5LnsE7KgxEeKMXMt_tCW4Pmw1ru0tnFuDDWlqhxkExpPsBKz7BtpTaPRvw&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=_FjtwHPaDih5jbczLqtcag&_nc_ss=7b289&oh=00_AQRNg59DBpB9vQFPNhy5Ls32aqYi2TPABeu7rRjF_zNTrQ&oe=6B16E34D)

_Note: The `ACCEPTED` call status webhook arrives after the call is established. The Cloud API sends it for call event auditing._

## Quality-based business-initiated calling

**Limited availability**

Eligible business phone numbers with country codes for Colombia and Mexico are automatically enrolled in quality-based business-initiated calling when Calling API is enabled. Existing eligible business phone numbers that already have Calling API enabled are automatically migrated.

You can call a WhatsApp user without prior approval unless the user has declined permanent call permission or revoked previously granted permission for your business phone number.

Existing call permissions remain valid after migration, so you can continue calling users who have approved call permission. The quality-based model uses only permanent call permission; it does not use temporary or callback permissions.

### Calling limits

Calls to WhatsApp users in the quality-based model are subject to tier-based limits for each business phone number. Limits are measured over a rolling 24-hour period.

- `CALLING_TIER_NO_ACCESS`: The quality-based model is unavailable.
- `CALLING_TIER_1K`: Up to 1,000 call attempts.
- `CALLING_TIER_15K`: Up to 15,000 call attempts.
- `CALLING_TIER_UNLIMITED`: No quality-tier call-attempt limit. Other Calling API limits still apply.

Only business-initiated call attempts to WhatsApp users without approved call permission count toward this limit. Calls to WhatsApp users with approved call permission do not count.

Eligible business phone numbers begin at `CALLING_TIER_1K`. Meta automatically evaluates sustained calling usage, calling quality, account standing, active calling restrictions, and other factors to determine eligibility for a higher tier. You do not need to request an upgrade.

Poor calling quality can result in business-initiated calling being temporarily restricted.

#### Monitor calling tier changes

When the calling tier for your business phone number changes, the [`account_update` webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/account_update) sends a `CALLING_TIER_UPDATE` event.

If you exceed your current limit, the API returns error code [`138037`](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#calling-error-codes). Wait for call attempts to leave the rolling 24-hour window before placing additional calls in the quality-based model.

## Prerequisites

Before you get started with business-initiated calling, ensure that:

- You [subscribe](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint#configure-webhooks) to the “calls” webhook field
- You [enable the Calling APIs on your business phone number](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings)

Lastly, **before you can call a WhatsApp user, you must obtain their permission to do so.**

[Learn how to obtain WhatsApp user calling permissions](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions)

## Business-initiated calling flow

### Part 1: Obtain permission to call the WhatsApp user

If your business phone number uses [quality-based business-initiated calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#quality-based-business-initiated-calling), you do not need to obtain call permission before calling unless the WhatsApp user has declined permanent call permission or revoked previously granted permission. Continue to Part 2.

You can obtain call permissions from the WhatsApp user in one of the following ways:

#### Send a call permission request message

You can request call permissions by sending the WhatsApp user a permission request. Send it as a free form message during an open customer service window, or use a template message.

- [Learn how to send a **free form** call permission request](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions#how-to-send-a-free-form-call-permission-request-message)
- [Learn how to send a **template** call permission request](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions#how-to-create-and-send-call-permission-request-template-messages)

#### Enable `callback_permission_status` in call settings

When `callback_permission_status` is enabled, the user automatically provides call permission to your business when they place a call to you.

[Learn how to enable `callback_permission_status`](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#configure-update-business-phone-number-calling-settings)

#### WhatsApp user grants permanent permissions

The user can also grant permanent permissions to the business at any time through their business profile.

### Part 2: Your business initiates a new call to the WhatsApp user

You can now initiate a new call to the WhatsApp user in question.

Use the [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/calling-api) with the following request body to initiate a new call:

```
POST <PHONE_NUMBER_ID>/calls
{
  "messaging_product": "whatsapp",
  "to":"12185552828", // The WhatsApp user's phone number (callee)
  "recipient": "US.13491208655302741918",
  "action":"connect",
  "session" : {
      "sdp_type" : "offer",
      "sdp" : "<<RFC 8866 SDP>>"
  }
}
```

If there are no errors, you receive a successful response:

```
{
  "messaging_product": "whatsapp",
  "calls" : [\
    { "id" : "wacid.HBgLMTIxODU1NTI4MjgVAgARGCAyODRQIAFRoA" } // The WhatsApp call ID\
   ]
}
```

_Note: Response with error code `138006` indicates a lack of a call request permission for this business number from the WhatsApp user._

If the access token you are sending with has messaging access to more than one Messaging account on the business phone number, also include `messaging_account_id` in the request body. [Learn more about Messaging accounts and calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api)

### Part 3: You establish the call connection using webhook signaling

After you successfully initiate a new call, you receive a Call Connect webhook response containing an `SDP Answer` from Cloud API. Your business then applies the `SDP Answer` from this webhook to your WebRTC stack to initiate the media connection.

```
{
    "entry": [\
        {\
            "changes": [\
                {\
                    "field": "calls",\
                    "value": {\
                        "calls": [\
                            {\
                                "biz_opaque_callback_data": "TRx334DUDFTI4Mj", // Arbitrary string passed by business for tracking purposes\
                                "session": {\
                                    "sdp_type": "answer",\
                                    "sdp": "<RFC 8866 SDP>"\
                                },\
                                "from": "13175551399", // The business phone number placing the call (caller)\
                                "connection": {\
                                    "webrtc": {\
                                        "sdp": "<RFC 8866 SDP>"\
                                    }\
                                },\
                                "id": "wacid.HBgLMTIxODU1NTI4MjgVAgARGCAyODRQIAFRoA", // The WhatsApp call ID\
                                "to": "12185552828", // The WhatsApp user's phone number (callee)\
                                "to_user_id": "<BSUID>",\
                                "to_parent_user_id": "<PARENT_BSUID>",\
                                "event": "connect",\
                                "timestamp": "1749196895",\
                                "direction": "BUSINESS_INITIATED"\
                            }\
                        ],\
                        "contacts": [\
                            {\
                                "profile": {\
                                    "name": "<CALLEE_NAME>",\
                                    "username": "<USERNAME>"\
                                },\
                                "wa_id": "<USER_PHONE_NUMBER>",\
                                "user_id": "<BSUID>",\
                                "parent_user_id": "<PARENT_BSUID>"\
                            }\
                        ],\
                        "metadata": { // ID and display number for the business phone number placing the call (caller)\
                            "phone_number_id": "436666719526789",\
                            "display_phone_number": "13175551399"\
                        },\
                        "messaging_product": "whatsapp"\
                    }\
                }\
            ],\
            "id": "366634483210360" // WhatsApp Business Account ID associated with the business phone number\
        }\
    ],
    "object": "whatsapp_business_account"
}
```

You then receive an appropriate status webhook, indicating that the call is `RINGING`, `ACCEPTED`, or `REJECTED`:

```
{
  "entry": [\
    {\
      "changes": [\
        {\
          "field": "calls",\
          "value": {\
            "statuses": [\
              {\
                "id": "wacid.HBgLMTIxODU1NTI4MjgVAgARGCAyODRQIAFRoA", // The WhatsApp call ID\
                "type": "call",\
                "status": "[RINGING|ACCEPTED|REJECTED]", // The current call status\
                "timestamp": "1749197000",\
                "recipient_id": "12185552828", // The WhatsApp user's phone number (callee)\
                "recipient_user_id": "<BSUID>",\
                "recipient_parent_user_id": "<PARENT_BSUID>"\
              }\
            ],\
            "metadata": { // ID and display number for the business phone number placing the call (caller)\
              "phone_number_id": "436666719526789",\
              "display_phone_number": "13175551399"\
            },\
            "messaging_product": "whatsapp"\
          }\
        }\
      ],\
      "id": "366634483210360" // WhatsApp Business Account ID associated with the business phone number\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

### Part 4: Your business or the WhatsApp user terminates the call

Either you or the WhatsApp user can terminate the call at any time.

Use the [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/calling-api) with the following request body to terminate the call:

```
POST <PHONE_NUMBER_ID>/calls
{
  "messaging_product": "whatsapp",
  "call_id": "wacid.HBgLMTIxODU1NTI4MjgVAgARGCAyODRQIAFRoA", // The WhatsApp call ID
  "action" : "terminate"
}
```

If there are no errors, you receive a success response:

```
{
  "success" : true
}
```

When either the business or the WhatsApp user terminates the call, you receive a Call Terminate webhook:

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "366634483210360", // WhatsApp Business Account ID associated with the business phone number\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": { // ID and display number for the business phone number placing the call (caller)\
              "phone_number_id": "436666719526789",\
              "display_phone_number": "13175551399",\
\
            },\
            "calls": [\
              {\
                "id": "wacid.HBgLMTIxODU1NTI4MjgVAgARGCAyODRQIAFRoA",\
                "to": "12185552828", // The WhatsApp user's phone number (callee)\
                "to_user_id": "<BSUID>",\
                "to_parent_user_id": "<PARENT_BSUID>",\
                "from": "13175551399", // The business phone number placing the call (caller)\
                "event": "terminate",\
                "direction": "BUSINESS_INITIATED",\
                "timestamp": "1749197480",\
                "status": ["Failed", "Completed"],\
                "start_time": "1671644824", // Call start UNIX timestamp\
                "end_time": "1671644944", // Call end UNIX timestamp\
                "duration": 480 // Call duration in seconds\
              }\
            ],\
            "contacts": [\
              {\
                "profile": {\
                  "name": "<CALLEE_NAME>",\
                  "username": "<USERNAME>"\
                },\
                "wa_id": "<USER_PHONE_NUMBER>",\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>"\
              }\
            ]\
          },\
          "field": "calls"\
        }\
      ]\
    }\
  ]
}
```

## Endpoints for business-initiated calling

### Initiate call

Use this endpoint to initiate a call to a WhatsApp user by providing a phone number and a WebRTC call offer.

#### Request syntax

```
POST <PHONE_NUMBER_ID>/calls
```

| Placeholder | Description | Sample Value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br>_Integer_ | **Required**<br>ID of the business phone number from which you are initiating the new call. | `106540352242922` |

#### Request body

```
{
  "messaging_product": "whatsapp",
  "to": "14085551234",
  "recipient": "US.13491208655302741918",
  "action": "connect",
  "session": {
    "sdp_type": "offer",
    "sdp": "<<RFC 8866 SDP>>"
  },
  "biz_opaque_callback_data": "0fS5cePMok"
}
```

#### Body parameters

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `to`<br>_Integer_ | **Required** (unless `recipient` is provided)<br>The number being called (callee). The user can be identified by phone number (`to`), BSUID (`recipient`), or both. If you include both, `to` takes precedence.<br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers)<br>[Learn how business-scoped user IDs apply to business-initiated call requests](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#businesses-initiated-call-requests) | `"17863476655"` |
| `recipient`<br>_String_ | **Optional**<br>The WhatsApp user’s business-scoped user ID (BSUID) or parent BSUID. Use this instead of, or in addition to, `to`. If you include both, `to` takes precedence.<br>[Learn more about business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) | `"US.13491208655302741918"` |
| `action`<br>_String_ | **Required**<br>The action being taken on the given call ID.<br>Values can be `connect` \| `pre_accept` \| `accept` \| `reject` \| `terminate` | `"connect"` |
| `session`<br>_JSON object_ | **Optional**<br>Contains the session description protocol (SDP) type and description language.<br>Requires two values:<br>`sdp_type` — ( _String_) **Required**<br>“offer”, to indicate SDP offer<br>`sdp` — ( _String_) **Required**<br>The SDP info of the device on the other end of the call. The SDP must be compliant with [RFC 8866⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdatatracker.ietf.org%2Fdoc%2Fhtml%2Frfc8866&h=AUBYO5BAkwKM97xoibuiZQpI8TPRqIXr6KHb7Pzmyu-AADqPjWsp9eWPqEBqoAPeoDmrVxNFF3aZboU75wuOrpG0wMTecEe0-Z3aLYMKtfL8Te6u0YSdTvQAJiyIv0-WwP3AzQ1HTzgxUz-HT_3iDeQQwk0).<br>[Learn more about Session Description Protocol (SDP)⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.rfc-editor.org%2Frfc%2Frfc8866.html&h=AUBYO5BAkwKM97xoibuiZQpI8TPRqIXr6KHb7Pzmyu-AADqPjWsp9eWPqEBqoAPeoDmrVxNFF3aZboU75wuOrpG0wMTecEe0-Z3aLYMKtfL8Te6u0YSdTvQAJiyIv0-WwP3AzQ1HTzgxUz-HT_3iDeQQwk0)<br>[View example SDP structures](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference#sdp-overview-and-sample-sdp-structures) | ```<br>"session" :<br>{<br>"sdp_type" : "offer",<br>"sdp" : "<<RFC 8866 SDP>>"<br>}<br>``` |
| `biz_opaque_callback_data`<br>_String_ | **Optional**<br>An arbitrary string you can pass in that is useful for tracking and logging purposes.<br>Any app subscribed to the “calls” webhook field on your Messaging account can receive this string, as it is included in the `calls` object within the subsequent [Call Terminate Webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#call-terminate-webhook) payload.<br>Cloud API does not process this field.<br>Maximum 512 characters | `"0fS5cePMok"` |
| `messaging_account_id`<br>_Integer_ | **Optional**<br>The ID of the Messaging account the call is placed from. Include it whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number. If your token has messaging access to exactly one Messaging account on that phone number, Meta selects it for you.<br>[Learn more about Messaging accounts and calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api) | `"102290129340398"` |

**Usernames and business-scoped user IDs:** When initiating a call, you can identify the recipient by phone number (`to`), BSUID (`recipient`), or both; the user’s phone number may be omitted if a `recipient` is provided. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

#### Success response

```
{
  "messaging_product": "whatsapp",
  "calls" : [{\
     "id" : "wacid.ABGGFjFVU2AfAgo6V",\
   }]
}
```

#### Error response

Possible errors that can occur:

- Invalid `<PHONE_NUMBER_ID>`
- Permissions/Authorization errors
- Request format validation errors, for example connection info, sdp, ice
- SDP validation errors
- Calling restriction errors

[View Calling API Error Codes and Troubleshooting for more information](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting)

[View general Cloud API Error Codes here](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

### Terminate call

Use this endpoint to terminate an active call.

This must be done even if there is an `RTCP BYE` packet in the media path. Ending the call this way also ensures pricing is more accurate.

When the WhatsApp user terminates the call, you do not have to call this endpoint. Once the call is successfully terminated, you receive a [Call Terminate Webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#call-terminate-webhook).

#### Request syntax

```
POST <PHONE_NUMBER_ID>/calls
```

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br>_Integer_ | **Required**<br>The business phone number which you are terminating a call from.<br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers) | `18274459827` |

#### Request body

```
{
  "messaging_product": "whatsapp",
  "call_id": "wacid.ABGGFjFVU2AfAgo6V-Hc5eCgK5Gh",
  "action": "terminate"
}
```

#### Body parameters

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `call_id`<br>_String_ | **Required**<br>The ID of the phone call.<br>For inbound calls, you receive a call ID from the [Call Connect webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#call-connect-webhook) when a WhatsApp user initiates the call. | `"wacid.ABGGFjFVU2AfAgo6V-Hc5eCgK5Gh"` |
| `action`<br>_String_ | **Required**<br>The action being taken on the given call ID.<br>Values can be `connect` \| `pre_accept` \| `accept` \| `reject` \| `terminate` | `"terminate"` |
| `messaging_account_id`<br>_Integer_ | **Optional**<br>The ID of the Messaging account that is handling this call. Include it whenever the access token you are sending with has messaging access to more than one Messaging account on the business phone number, and send the same value on every request for the call. Requests from a different Messaging account for a call that another Messaging account is already handling aren’t processed.<br>[Learn more about Messaging accounts and calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api) | `"102290129340398"` |

#### Success response

```
{
  "messaging_product": "whatsapp",
  "success" : true
}
```

#### Error response

Possible errors that can occur:

- Invalid `call_id`
- Invalid `<PHONE_NUMBER_ID>`
- The WhatsApp user has already terminated the call
- Reject call is already in progress
- Permissions/Authorization errors

[View Calling API Error Codes and Troubleshooting for more information](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting)

[View general Cloud API Error Codes here](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

## Webhooks for business-initiated calling

With all Calling API webhooks, there is a `"calls"` object inside the `"value"` object of the webhook response. The `"calls"` object contains metadata about the call that is used to action on each call placed or received by your business.

To receive Calling API webhooks, subscribe to the “calls” webhook field.

[Learn more about Cloud API webhooks here](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status)

### Call connect webhook

You receive a webhook notification in near real-time when a call initiated by your business is ready to connect to the WhatsApp user (an `SDP Answer`).

Critically, the webhook contains information required to establish a call connection via WebRTC.

Once you receive the Call Connect webhook, you can apply the `SDP Answer` received in the webhook to your WebRTC stack to initiate the media connection.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "16315553601",\
              "phone_number_id": "<PHONE_NUMBER_ID>"\
            },\
            "contacts": [\
              {\
                "profile": {\
                  "name": "<CALLEE_NAME>",\
                  "username": "<USERNAME>"\
                },\
                "wa_id": "16315553602",\
                "user_id": "<BSUID>",\
                "parent_user_id": "<PARENT_BSUID>"\
              }\
            ],\
            "calls": [\
              {\
                "id": "wacid.ABGGFjFVU2AfAgo6V-Hc5eCgK5Gh",\
                "to": "16315553601",\
                "to_user_id": "<BSUID>",\
                "to_parent_user_id": "<PARENT_BSUID>",\
                "from": "16315553602",\
                "event": "connect",\
                "timestamp": "1671644824",\
                "direction": "BUSINESS_INITIATED",\
                "session": {\
                  "sdp_type": "answer",\
                  "sdp": "<<RFC 8866 SDP>>"\
                }\
              }\
            ]\
          },\
          "field": "calls"\
        }\
      ]\
    }\
  ]
}
```

#### Webhook values for `"calls"`

| Placeholder | Description |
| --- | --- |
| `id`<br>_String_ | A unique ID for the call |
| `to`<br>_String_ | The number being called (callee). May be omitted if the user has adopted a username and the phone number cannot be included. |
| `to_user_id`<br>_String_ | The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user. |
| `to_parent_user_id`<br>_String_ | **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |
| `from`<br>_String_ | The number of the caller |
| `event`<br>_String_ | The calling event that this webhook is notifying the subscriber of |
| `timestamp`<br>_String_ | The UNIX timestamp of the webhook event |
| `direction`<br>_String_ | The direction of the call being made.<br>Can contain either:<br>`BUSINESS_INITIATED`, for calls initiated by your business.<br>`USER_INITIATED`, for calls initiated by a WhatsApp user. |
| `session`<br>_JSON object_ | **Optional**<br>Contains the session description protocol (SDP) type and description language.<br>Requires two values:<br>`sdp_type` — ( _String_) **Required**<br>“offer”, to indicate SDP offer<br>`sdp` — ( _String_) **Required**<br>The SDP info of the device on the other end of the call. The SDP must be compliant with [RFC 8866⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdatatracker.ietf.org%2Fdoc%2Fhtml%2Frfc8866&h=AUBYO5BAkwKM97xoibuiZQpI8TPRqIXr6KHb7Pzmyu-AADqPjWsp9eWPqEBqoAPeoDmrVxNFF3aZboU75wuOrpG0wMTecEe0-Z3aLYMKtfL8Te6u0YSdTvQAJiyIv0-WwP3AzQ1HTzgxUz-HT_3iDeQQwk0).<br>[Learn more about Session Description Protocol (SDP)⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.rfc-editor.org%2Frfc%2Frfc8866.html&h=AUBYO5BAkwKM97xoibuiZQpI8TPRqIXr6KHb7Pzmyu-AADqPjWsp9eWPqEBqoAPeoDmrVxNFF3aZboU75wuOrpG0wMTecEe0-Z3aLYMKtfL8Te6u0YSdTvQAJiyIv0-WwP3AzQ1HTzgxUz-HT_3iDeQQwk0)<br>[View example SDP structures](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference#sdp-overview-and-sample-sdp-structures) |
| `contacts`<br>_JSON object_ | `profile.name` — The display name of the callee.<br>`profile.username` — **Optional.** The username of the user, if the user has adopted a username.<br>`wa_id` — The WhatsApp ID of the callee. May be omitted if the user has adopted a username and the phone number cannot be included.<br>`user_id` — The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user.<br>`parent_user_id` — **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |

**Usernames and business-scoped user IDs:** The Call connect webhook may include `to_user_id`, `to_parent_user_id`, and `contacts` fields containing the user’s BSUID and username; the user’s phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

### Call status webhook

WhatsApp sends this webhook during the following calling events:

1. Ringing: When the WhatsApp user’s client device begins ringing
2. Accepted: When the WhatsApp user accepts the call
3. Rejected: When the WhatsApp user rejects the call. You also receive the call terminate webhook when the user rejects the call.

The webhook structure here is similar to the Status webhooks used for the Cloud API messages.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "16315553601",\
                   "phone_number_id": "<PHONE_NUMBER_ID>",\
              },\
              "statuses": [{\
                    "id": "wacid.ABGGFjFVU2AfAgo6V",\
                    "timestamp": "1671644824",\
                    "type": "call",\
                    "status": "[RINGING|ACCEPTED|REJECTED]",\
                    "recipient_id": "163155536021",\
                    "recipient_user_id": "<BSUID>",\
                    "recipient_parent_user_id": "<PARENT_BSUID>",\
                    "biz_opaque_callback_data": "random_string",\
               }]\
          },\
          "field": "calls"\
        }\
      ]\
    }\
  ]
}
```

[_Learn more about Cloud API status webhooks_](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status)

#### Webhook values for `"statuses"`

| Placeholder | Description |
| --- | --- |
| `id`<br>_String_ | A unique ID for the call |
| `timestamp`<br>_String_ | The UNIX timestamp of the webhook event |
| `type`<br>_String_ | The type of status event. For calling status webhooks, this is always `call`. |
| `recipient_id`<br>_String_ | The phone number of the WhatsApp user receiving the call. May be omitted if the user has adopted a username and the phone number cannot be included. |
| `recipient_user_id`<br>_String_ | The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user. |
| `recipient_parent_user_id`<br>_String_ | **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |
| `status`<br>_String_ | The current call status.<br>Possible values:<br>`RINGING`: Business initiated call is ringing the user<br>`ACCEPTED`: Business initiated call is accepted by the user<br>`REJECTED`: Business initiated call is rejected by the user |
| `biz_opaque_callback_data`<br>_String_ | Arbitrary string your business passes into the call for tracking and logging purposes.<br>Will only be returned if provided through [Initiate New Call API requests](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#initiate-a-new-call) |

**Usernames and business-scoped user IDs:** The Call status webhook may include `recipient_user_id` and `recipient_parent_user_id` fields containing the user’s BSUID; the user’s phone number (`recipient_id`) may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

### Call terminate webhook

WhatsApp sends a webhook notification whenever the call is terminated for any reason, such as when the WhatsApp user hangs up, or when the business uses the [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/calling-api) with an action of `terminate` or `reject`.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "16505553602",\
                   "phone_number_id": "<PHONE_NUMBER_ID>",\
              },\
               "calls": [\
                {\
                    "id": "wacid.ABGGFjFVU2AfAgo6V-Hc5eCgK5Gh",\
                    "to": "16315553601",\
                    "to_user_id": "<BSUID>",\
                    "to_parent_user_id": "<PARENT_BSUID>",\
                    "from": "16315553602",\
                    "event": "terminate",\
                    "direction": "BUSINESS_INITIATED",\
                    "biz_opaque_callback_data": "random_string",\
                    "timestamp": "1671644824",\
                    "status" : [FAILED | COMPLETED],\
                    "start_time" : "1671644824",\
                    "end_time" : "1671644944",\
                    "duration" : 120\
                }\
              ],\
              "contacts": [\
                {\
                    "profile": {\
                        "name": "<CALLEE_NAME>",\
                        "username": "<USERNAME>"\
                    },\
                    "wa_id": "<USER_PHONE_NUMBER>",\
                    "user_id": "<BSUID>",\
                    "parent_user_id": "<PARENT_BSUID>"\
                }\
              ],\
              "errors": [\
                {\
                    "code": INT_CODE,\
                    "message": "ERROR_TITLE",\
                    "href": "ERROR_HREF",\
                    "error_data": {\
                        "details": "ERROR_DETAILS"\
                    }\
                }\
              ]\
          },\
          "field": "calls"\
        }\
      ]\
    }\
  ]
}
```

#### Webhook values for `"calls"`

| Placeholder | Description |
| --- | --- |
| `id`<br>_String_ | A unique ID for the call |
| `to`<br>_String_ | The number being called (callee). May be omitted if the user has adopted a username and the phone number cannot be included. |
| `to_user_id`<br>_String_ | The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user. |
| `to_parent_user_id`<br>_String_ | **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |
| `from`<br>_String_ | The number of the caller |
| `event`<br>_String_ | The calling event that this webhook is notifying the subscriber of |
| `timestamp`<br>_String_ | The UNIX timestamp of the webhook event |
| `direction`<br>_String_ | The direction of the call being made.<br>Can contain either:<br>`BUSINESS_INITIATED`, for calls initiated by your business.<br>`USER_INITIATED`, for calls initiated by a WhatsApp user. |
| `status`<br>_String_ | The final status of the call.<br>Possible values:<br>`COMPLETED`: The call completed without unexpected errors. Even unanswered calls are considered completed but will not have a `start_time` or `end_time` or `duration`.<br>`FAILED`: The call did not connect or ended due to an error. See the `errors` object for details. |
| `start_time`<br>_String_ | The UNIX timestamp of when the call started.<br>Only present when the call was picked up by the other party. |
| `end_time`<br>_String_ | The UNIX timestamp of when the call ended.<br>Only present when the call was picked up by the other party. |
| `duration`<br>_Integer_ | Duration of the call in seconds.<br>Only present when the call was picked up by the other party. |
| `biz_opaque_callback_data`<br>_String_ | Arbitrary string your business passes into the call for tracking and logging purposes.<br>Will only be returned if provided through an [Initiate Call API request](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#initiate-call) or [Accept Call request](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference#accept-call) |
| `errors.code`<br>_Integer_ | The `errors` object is present only for failed calls when there is error information available. Code is one of the [calling error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#calling-error-codes) |
| `contacts`<br>_JSON object_ | `profile.name` — The display name of the callee.<br>`profile.username` — **Optional.** The username of the user, if the user has adopted a username.<br>`wa_id` — The WhatsApp ID of the callee. May be omitted if the user has adopted a username and the phone number cannot be included.<br>`user_id` — The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user.<br>`parent_user_id` — **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |

**Usernames and business-scoped user IDs:** The Call terminate webhook may include `to_user_id`, `to_parent_user_id`, and `contacts` fields containing the user’s BSUID and username; the user’s phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

## SDP overview and sample structures

Session Description Protocol (SDP) is a text-based format used to describe the characteristics of multimedia sessions, such as voice and video calls, in real-time communication applications. SDP provides a standardized way to describe the session’s media streams. The SDP description includes media type, codecs, protocols, and parameters for establishing and managing the session.

In the context of WebRTC, SDP is used to negotiate the media parameters between the sender and receiver, enabling them to agree on the specifics of the media exchange.

[View SDP sample structures for business-initiated calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference#sdp-overview-and-sample-sdp-structures)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *