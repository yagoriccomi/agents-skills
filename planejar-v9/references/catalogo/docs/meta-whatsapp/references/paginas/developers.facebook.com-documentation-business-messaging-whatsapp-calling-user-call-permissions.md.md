<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions.md -->
````
# Obtain user call permissions

**Note:** Call permission related features are available only in regions where [business initiated calling is available](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling#availability).

## Overview

If you want to place a call to a WhatsApp user, your business must receive user permission first. When a WhatsApp user grants call permissions, they can be either temporary or permanent.

Your business does not have control over this permission; only the user can grant or revoke it, at any time. WhatsApp stores permanent permission data until the user revokes the permission.

### Quality-based business-initiated calling

Eligible business phone numbers in specific countries use a quality-based model that does not require prior call permission unless the WhatsApp user has declined permanent call permission or revoked previously granted permission. Only permanent call permissions are applicable; temporary call permissions and permissions granted through `callback_permission_status` are not used by the quality-based model.

[Learn about quality-based business-initiated calling, including availability and tier-based calling limits](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/business-initiated-calls#quality-based-business-initiated-calling).

You can obtain calling permission from a WhatsApp user in any of the following ways:

1. **Send a call permission request to the user** — Send a free-form or templated message requesting calling permission from the user. The user can choose between temporary or permanent.
1. **Callback permission is provided by the WhatsApp user** — The WhatsApp user automatically provides temporary call permissions by placing a call to the business. You must [enable the callback setting](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/call-settings#configure-update-business-phone-number-calling-settings) on the business phone number.
1. **WhatsApp user provides call permission via Business Profile** — The WhatsApp user provides call permissions to the business through their business profile.

### Limits (per business and WhatsApp user pair) {#limits--per-business---whatsapp-user-pair-}

* Temporary permissions are **granted for 7 calendar days (168 hours)**
  * Calculated as the number of seconds in a day multiplied by 7, from the time of the user's approval.
* Permanent permissions do not expire, but they have the same connected calls limit.
* Your business can make a maximum of **100 connected calls every 24 hours**
* These limits are on the **business phone number**

These limits are in place to protect WhatsApp users from unwanted calls.

**Warning:** When you test your WhatsApp Calling integration using public test numbers (PTNs) and sandbox accounts, Calling API restrictions are relaxed.

[Learn more about testing your WhatsApp Calling API integration](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling#testing-and-sandbox-accounts)

## Call permission request basics

You can proactively request a calling permission from a WhatsApp user by sending a permission request message, either as a:

* Free form interactive message
* Template message

The WhatsApp user may approve (temporary or permanent), decline, or simply not respond to a call permission request.

**With permissions, the WhatsApp user is in control.** Even if the user provides calling permission, they can revoke the granted permission at any time. Conversely, if the user declines a permission request, they can still grant calling permission, up until the permission request expires.

**A call permission request expires** when any of the following occurs:

* The WhatsApp user interacts with a subsequent new call permission request from the business
* 7 days after the permission was accepted or declined by the WhatsApp user
* 7 days after the permission was delivered if the WhatsApp user does not respond to the request

[View client UI behavior for expired permission requests](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions#call-permission-request-expiration-scenarios)

To ensure an optimal user experience around business initiated calling, the following limits are enforced:

1. **When sending a calling permission request message**
* Maximum of 1 permission request in 24 hours
* Maximum 2 permission requests within 7 days.
    * _These limits reset when any connected call (business-initiated/user-initiated) is made between the business and WhatsApp user._
    * _These limits apply toward permissions requests sent either as free form or template messages._

1. **When business-initiated calls go unanswered or are rejected**
* 2 consecutive unanswered calls result in a system message to reconsider an approved permission
* 4 consecutive unanswered calls result in an approved permission being automatically revoked. The user may again update this if they so choose.

[View client UI behavior for consecutive unanswered calls](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions#consecutive-unanswered-calls)

## Free form vs template call permission request message

**Note:** Call permission request messages are subject to [messaging charges](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)

A call permission request message can be sent to users in one of the following ways:

**Send a free form message**

* When you are within a customer service window with a WhatsApp user, you can send a free form message with a call permission request.
* The text body is optional. Include a text body to build context with the WhatsApp user. Free form calling permission request messages do not support header and footer sections.
* Since the customer service window is open, there is no need to create a conversation window.

**Create and send a template message**

* Sending a template message allows you to initiate a user conversation with a call permission request.
* Context (that is, a text body) is required when sending a template message with a call permission request.
* With template messages, you can further customize your permission request by adding a message header and footer.

## Client application UI experience

### Call permission request flow and sample messages

#### Allow calls

#### Temporarily allow calls

### Template message

With header, footer and body

With body only

With no text body

#### Free form message types

With no text body

With text body only

### Updating call permission on business profile
Users always have the option to change the permission using a new option on the business profile.

| Update call permission on business profile |
| --- |
|  |

### Consecutive unanswered calls

| Consecutive unanswered calls |
| --- |
| 2 consecutive unanswered calls — System message for user to update permission |
| 4 consecutive unanswered calls — Permissions automatically revoked |

### Call permission request expiration scenarios

Permission request expires after 7 days — User interacts with request

Permission request expires after 7 days — User does not interact

Previous permission request expires immediately — User does not interact / New call permission request is received

Previous permission request expires immediately — User allows / Interacts with the new request

## Send free form call permission request message

**Note:** Call permission request messages are subject to [messaging charges](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)

Use this endpoint to send a free form interactive message with a call permission request during a [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows). Cloud API sends a standard [message status webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) in response to this message send.

**Note:** The call permission request interactive object cannot be edited by the business. Only the message body can be customized.

[See how this message is rendered on the WhatsApp client](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions#call-permission-request-flow-and-sample-messages)

#### Request syntax

```https
POST <PHONE_NUMBER_ID>/messages
```

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br><br>_Integer_ | **Required**<br><br><br>The business phone number which you are sending messages from.<br><br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+18274459827` |

#### Request body

```https
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "recipient": "US.13491208655302741918",
  "type": "interactive",
  "interactive": {
    "type": "call_permission_request",
    "action": {
      "name": "call_permission_request"
    },
    "body": {
      "text": "We would like to call you to help support your query on Order No: ON-12853."
    }
  }
}
```

#### Body parameters

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `to`<br><br>_Integer_ | **Required** (unless `recipient` is provided)<br><br>The phone number of the WhatsApp user you are messaging<br><br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+17863476655` |
| `recipient`<br><br>_String_ | **Optional**<br><br>The WhatsApp user's business-scoped user ID (BSUID) or parent BSUID. Use this instead of, or in addition to, `to`. If you include both, `to` takes precedence.<br><br>[Learn more about business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) | `US.13491208655302741918` |
| `type`<br><br>_String_ | **Required**<br><br>The type of interactive message you are sending.<br><br>In this case, you are sending a `call_permission_request`.<br><br>[Learn more about interactive messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api) | `"call_permission_request"` |
| `action`<br><br>_String_ | **Required**<br><br>The action of your interactive message.<br><br>Must be `call_permission_request`. | `"call_permission_request"` |
| `body`<br><br>_String_ | **Optional**<br><br>The body of your message.<br><br>Although this field is optional, give the WhatsApp user context when you request permission to call them. | `"Allow us to call you so we can support you with your order."` |

#### Success response

```json
{
  "messaging_product": "whatsapp",
  "contacts": [{\
      "input": "+1-408-555-1234",\
      "wa_id": "14085551234",\
      "user_id": "<BSUID>",\
      "parent_user_id": "<PARENT_BSUID>"\
    }],
  "messages": [{\
      "id": "wamid.gBGGFlaCmZ9plHrf2Mh-o"\
    }]
}
```

[_Learn more about messaging success responses_](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api)

**Note:** **Usernames and business-scoped user IDs:** When sending a call permission request message, you can use the `recipient` field to identify the user by BSUID, and the response may include `user_id` and `parent_user_id` fields; the user's phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

#### Error response

Possible errors that can occur:

* Invalid `phone-number-id`
* Permissions/Authorization errors
* Rate limit reached
* Sending this message to users on older app versions will result in error webhook with error code [131026](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)
* Calling not enabled
* Calling restriction errors

[View general Cloud API Error Codes here](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

## Create and send call permission request template messages

**Note:** Call permission request messages are subject to [messaging charges](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)

Use these endpoints to create and send a call permission request message template.

Once your permission request template message is created, your business can send the template message to the user as a call permission request outside of a customer service window.

[Learn more about creating and managing message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

### Create message template

Use this endpoint to create a call permission request message template.

#### Request syntax

```https
POST/<WHATSAPP_BUSINESS_ACCOUNT_ID>/message_templates
```

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br><br>_String_ | **Required**<br><br>Your Messaging account ID.<br><br>[Learn how to find your Messaging account ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-api) | `"waba-90172398162498126"` |

#### Request body

```json
{
  "name": "sample_cpr_template",
  "language": "en",
  "category": "[MARKETING|UTILITY]",
  "components": [\
     {\
      "type": "HEADER",\
      "text": "Support of Order No: {{1}}",\
      "example": {\
        "body_text": [\
          [\
            "ON-12345"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "BODY",\
      "text": "We would like to call you to help support your query on Order No: {{1}} for the item {{2}}.",\
      "example": {\
        "body_text": [\
          [\
            "ON-12345",\
            "Avocados"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Talk to you soon!"\
    },\
    {\
      "type": "call_permission_request"\
    }\
  ]
}
```

#### Body parameters

Creating and managing template messages can be done both through Cloud API and the Meta Business Suite interface.

When creating your call permission request template, ensure you configure `type` as `call_permission_request`.

[Learn more about creating and managing message templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `type`<br><br>_String_ | **Required**<br><br>The type of template message you are creating.<br><br>In this case, you are creating a `call_permission_request`. | `"call_permission_request"` |

#### Template status response

```https
{
  "id": "<ID>",
  "status": "<STATUS>",
  "category": "<CATEGORY>"
}
```

[_Learn more about template status response_](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-status)

#### Error response

Possible errors that can occur:

* Invalid Messaging account id
* Permissions/Authorization errors
* Template structure/component validation alerts

[View general Cloud API Error Codes here](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

### Send message template

Use this endpoint to send a call permission request message template

The following is a simplified sample of the send template message request, however you can [learn more about how to send message templates here.](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

#### Request syntax

```https
POST/<PHONE_NUMBER_ID>/messages
```

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br><br>_String_ | **Required**<br><br>The business phone number which you are sending a message from.<br><br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+18762639988` |

#### Request body

```https
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>", // The WhatsApp user who will receive the template message
  "recipient": "US.13491208655302741918",
  "type": "template",
  "template": {
    "name": "sample_cpr_template", // The call permission request template name
    "language": {
      "code": "en"
    },
    "components": [ // Body text parameters such as customer name and order number\
      {\
        "type": "body",\
        "parameters": [\
          {\
            "type": "text",\
            "text": "John Smith"\
          },\
          {\
            "type": "text",\
            "text": "order #1522"\
          }\
        ]\
      }\
    ]
  }
}
```

[Learn more about sending template messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)

**Note:** **Usernames and business-scoped user IDs:** When sending a call permission request template message, you can use the `recipient` field to identify the user by BSUID instead of a phone number; the user's phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

## Get current call permission state

Use this endpoint to get the call permission state for a business phone number with a single WhatsApp user. You can identify the user by their phone number (`user_wa_id`) or by their business-scoped user ID (`recipient`).

### Request syntax

```https
GET /<PHONE_NUMBER_ID>/call_permissions?user_wa_id=<WHATSAPP_USER_PHONE_NUMBER>
```

Or, using a BSUID:

```https
GET /<PHONE_NUMBER_ID>/call_permissions?recipient=<BSUID>
```

### Request parameters

| Parameter | Description | Sample Value |
| --- | --- | --- |
| `<PHONE_NUMBER_ID>`<br><br>_String_ | **Required**<br><br>The business phone number you are fetching permissions against.<br><br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+18762639988` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br><br>_Integer_ | **Required** (unless `recipient` is provided)<br><br>The phone number of the WhatsApp user who you are requesting call permissions from.<br><br>[Learn more about formatting phone numbers in Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/whatsapp-business-account-phone-number-api) | `+13057765456` |
| `recipient`<br><br>_String_ | **Optional**<br><br>The business-scoped user ID (BSUID) or parent BSUID of the WhatsApp user. Use this instead of `user_wa_id`.<br><br>[Learn more about business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) | `US.13491208655302741918` |

#### Response body

```https
{
  "messaging_product": "whatsapp",
  "permission": {
    "status": "temporary",
    "expiration_time": 1745343479
  },
  "actions": [\
    {\
      "action_name": "send_call_permission_request",\
      "can_perform_action": true,\
      "limits": [\
        {\
          "time_period": "PT24H",\
          "max_allowed": 1,\
          "current_usage": 0,\
        },\
        {\
          "time_period": "P7D",\
          "max_allowed": 2,\
          "current_usage": 1,\
        }\
      ]\
    },\
    {\
      "action_name": "start_call",\
      "can_perform_action": false,\
      "limits": [\
        {\
          "time_period": "PT24H",\
          "max_allowed": 5,\
          "current_usage": 5,\
          "limit_expiration_time": 1745622600,\
        }\
      ]\
    }\
  ]
}
```

#### Response parameters

| Parameter | Description |
| --- | --- |
| `permission`<br><br>_JSON Object_ | The permission object contains two values:<br><br>`status` _(String)_ — The current status of the permission.<br><br>Can be either:<br><br>* `"no_permission"`<br>* `"temporary"`<br>* `"permanent"`<br><br>**Warning:** For business phone numbers that use quality-based business-initiated calling, the API returns `"permanent"` when no call permission is stored. This represents the default callable state and does not mean the WhatsApp user explicitly approved permanent permission. An approved permanent permission returns `"permanent"`, a valid temporary permission returns `"temporary"`, and a declined permission returns `"no_permission"`.<br><br>`expiration` _(Integer)_ — The Unix time at which the permission will expire in UTC timezone.<br><br>If the permission is permanent, this field won't be present. |
| `actions`<br><br>_JSON Object_ | A list of actions a business phone number may undertake to facilitate a call permission or a business initiated call.<br><br>Current actions are:<br><br>`send_call_permission_request`: Represents the action of sending new call permissions request messages to the WhatsApp user.<br><br>`start_call`: Represents the action of establishing a new call with the WhatsApp user. Establishing a new call means that the call was successfully picked up by the WhatsApp user.<br><br>For example, `send_call_permission_request` having a `can_perform_action` of `true` means that your business can send a call permission request to the WhatsApp user in question.<br><br>`can_perform_action` (_Boolean_) —<br><br>A flag indicating whether the action can be performed now, taking into account all limits. |
| `limits`<br><br>_JSON Object_ | A list of time-bound restrictions for the given `action_name`.<br><br>Each `action_name` has 1 or more restrictions depending on the timeframe.<br><br>For example, a business can only send 2 permission requests in a 24-hour period.<br><br>`limits` contains the following fields:<br><br>`time_period` (_String_) — The span of time in which the limit applies, represented in the ISO 8601 format.<br><br>`max_allowed` (_Integer_) — The maximum number of actions allowed within the specified time period.<br><br>`current_usage` (_Integer_) — The current number of actions the business has taken within the specified time period.<br><br>`limit_expiration_time` (_Integer_) — The Unix time at which the limit will expire in UTC timezone.<br><br>If `current_usage` is under the max allowed for the limit, this field won't be present. |

#### Error response

Possible errors that can occur:

* Invalid `phone-number-id`
* If the WhatsApp user phone number is uncallable, the API returns `no_permission`.
* Permissions/Authorization errors.
* Rate limit reached. A maximum of 100 requests in a 1 second window can be made to the API.
* Calling is not enabled for the business phone number.

[View Calling API Error Codes and Troubleshooting for more information](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting)

[View general Cloud API Error Codes here](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/error-codes)

**Note:** **Usernames and business-scoped user IDs:** When querying call permission state, you can use the `recipient` parameter to identify the user by BSUID instead of a phone number; the user's phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

## User call permission reply webhook

WhatsApp delivers this webhook whenever a user selects or updates their calling permissions. The webhook could be in response to a call permission request sent by the business, or the user could be proactively making a decision.

The webhook fields values change depending on the circumstances of the user permission decision:

* the user accepts or rejects the request
* the user approves permission by responding to a request or by calling the business
* the user permission is an automatic callback permission in response to a user-initiated call
* the user permission is automatically revoked in response to 4 consecutive unanswered business-initiated calls

Lastly, the user can grant permanent calling permission to the business, which is represented in the `is_permanent` parameter.

**Note:** No webhook is sent when a temporary permission expires. The `expiration_timestamp` field included in the accepted permission webhook indicates the time this permission will expire. Alternatively the current permission state can be queried from the [get current call permission state](#get-current-call-permission-state) endpoint.

#### Webhook sample

```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "{timestamp}",\
    "context": {\
          "from": "{customer_phone_number}",\
          "id": "wamid.gBGGFlaCmZ9plHrf2Mh-o"\
    },\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"accept",\
            "is_permanent":false,\
            "expiration_timestamp": "{timestamp}",\
            "response_source": "user_action"\
       }\
    }\
 ],
. . .
}
```

#### Webhook values

| Placeholder | Description |
| --- | --- |
| `WHATSAPP_USER_PHONE_NUMBER`<br><br>_String_ | The phone number of the WhatsApp user. May be omitted if the user has adopted a username and the phone number cannot be included. |
| `from_user_id`<br><br>_String_ | The [BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id) of the WhatsApp user. |
| `from_parent_user_id`<br><br>_String_ | **Optional.** The [parent BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#parent-business-scoped-user-ids) of the WhatsApp user. Only included if parent BSUIDs are enabled. |
| `context.id`<br><br>_String_ | Can be either of two values<br><br>* Message ID of the permission request message sent by the business to the WhatsApp user. Shows when a permission decision is made by the user in response to a call permission request.<br>* Call ID of the missed call placed by the business to the WhatsApp user. Shows when callback permission is enabled in settings and the user calls the business. |
| `response`<br><br>_String_ | The WhatsApp user's response to the call permission request message<br><br>Can be `accept` or `reject` |
| `is_permanent`<br><br>_Boolean_ | Indicates if the permission is permanent or not. For temporary permission this will always be false. |
| `expiration_timestamp`<br><br>_String_ | Time in seconds when this call permission expires if the WhatsApp user approved it |
| `response_source`<br><br>_String_ | The source of this permission<br><br>Possible values for accepted call permissions are:<br><br>* `user_action`: User approved or rejected the permission<br>* `automatic`: An automatic permission approval due to the WhatsApp user initiating the call |

**Note:** **Usernames and business-scoped user IDs:** Call permission reply webhooks may include `from_user_id` and `from_parent_user_id` to identify the user by BSUID; the user's phone number may be omitted. For details, see [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids#business-scoped-user-id).

#### Webhook sample scenarios

| Scenario | Webhook sample |
| --- | --- |
| The WhatsApp user approves a temporary call permission from a call permission request message | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "context": {\
          "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
          "id": "wamid.gBGGFlaCmZ9plHrf2Mh-o"\
    },\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"accept",\
            "is_permanent":false,\
            "expiration_timestamp": "1768550400",\
            "response_source": "user_action"\
       }\
    }\
 ],
. . .
}
``` |
| The WhatsApp user approves a permanent call permission from a call permission request message | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "context": {\
          "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
          "id": "wamid.gBGGFlaCmZ9plHrf2Mh-o"\
    },\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"accept",\
            "is_permanent":true,\
            "response_source": "user_action"\
       }\
    }\
 ],
. . .
}
``` |
| The WhatsApp user approves a permanent call permission from the business profile | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"accept",\
            "is_permanent":true,\
            "response_source": "user_action"\
       }\
    }\
 ],
. . .
}
``` |
| The WhatsApp user rejects a call permission after receiving a call permission request message | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "context": {\
          "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
          "id": "wamid.gBGGFlaCmZ9plHrf2Mh-o"\
    },\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"reject",\
            "response_source": "user_action"\
       }\
    }\
 ],
. . .
}
``` |
| An automatic temporary callback permission is granted to the business when the WhatsApp user calls the business | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "context": {\
          "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
          "id": "wacid.gBGGF4lasdnlasdHrf2Mh-o"\
    },\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"accept",\
            "is_permanent":false,\
            "expiration_timestamp": "1768550400",\
            "response_source": "automatic"\
       }\
    }\
 ],
. . .
}
``` |
| A call permission is automatically revoked when a business makes 4 consecutive unanswered calls to the WhatsApp user | ```https
{
. . .

"messages": [{\
    "from": "<WHATSAPP_USER_PHONE_NUMBER>",\
    "from_user_id": "<BSUID>",\
    "from_parent_user_id": "<PARENT_BSUID>",\
    "id": "wamid.sH0kFlaCGg0xcvZbgmg90lHrg2dL",\
    "timestamp": "1767168000",\
    "interactive": {\
       "type":  "call_permission_reply",\
        "call_permission_reply": {\
            "response":"reject",\
            "response_source": "automatic"\
       }\
    }\
 ],
. . .
}
``` |
````