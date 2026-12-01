<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/whatsapp-business-account-activities-api/v25.0.md -->
````
## Base URL

| URL | Description |
|-----|-------------|
| https://graph.facebook.com | Production Graph API server |

## APIs

| Method | Endpoint |
|--------|----------|
| GET | [/{Version}/{WABA-ID}/activities](#get-version-waba-id-activities) |

<jumplink id="get-version-waba-id-activities"></jumplink>
## GET /{Version}/{WABA-ID}/activities

Get WhatsApp Business Account Activities

Retrieve activity history for a WhatsApp Business Account.
Default fields returned: event_type, timestamp.

### Header Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| User-Agent | string |  | The user agent string identifying the client software making the request. |
| Authorization | string | ✓ | Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token. |

### Path Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| Version | string | ✓ | Graph API version |
| WABA-ID | string | ✓ | WhatsApp Business Account ID |

### Query Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| fields | string |  | Comma-separated list of fields to include in the response. Default fields: event_type, timestamp. Available fields: id, actor_business_id, actor_id, category, event_type, timestamp |
| limit | integer [min: 1, max: 100] |  | Maximum number of activity records to return per page |
| after | string |  | Cursor for pagination |
| before | string |  | Cursor for pagination |

### Responses

**200**

Successfully retrieved WhatsApp Business Account activities

**Content Type**: `application/json`

**Schema**: [ActivityList](#activitylist)

**400**

Bad Request - Invalid parameters or malformed request

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Invalid parameter",
        "type": "OAuthException",
        "code": 100,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**401**

Unauthorized - Invalid or missing access token

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Invalid OAuth access token",
        "type": "OAuthException",
        "code": 190,
        "error_subcode": 463,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**403**

Forbidden - Insufficient permissions

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Your app doesn't have permission to access this resource",
        "type": "OAuthException",
        "code": 200,
        "error_subcode": 1349174,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

# Components

## Schemas

<jumplink id="whatsappbusinessactivityhistory"></jumplink>
### WhatsAppBusinessActivityHistory

WhatsApp Business Account activity history record

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string |  | Unique identifier for the activity record |
| actor_business_id | string |  | ID of the business that performed the activity |
| actor_id | string |  | ID of the user or system that performed the activity |
| category | [WhatsAppBusinessAccountHistoryComponentType](#whatsappbusinessaccounthistorycomponenttype) |  |  |
| event_type | [WhatsAppBusinessAccountHistoryEventType](#whatsappbusinessaccounthistoryeventtype) |  |  |
| timestamp | integer (int64) |  | Unix timestamp when the activity occurred |

<jumplink id="whatsappbusinessaccounthistorycomponenttype"></jumplink>
### WhatsAppBusinessAccountHistoryComponentType

Category of the activity

**Type**: string

**Enum Values**: "ACCOUNT", "APP", "BILLING", "BUSINESS_PROFILE", "MESSAGE_TEMPLATE", "PAYMENT_CONFIGURATION", "PHONE_NUMBER", "USER", "WHATSAPP_BUSINESS_PAYMENT_TOS"

<jumplink id="whatsappbusinessaccounthistoryeventtype"></jumplink>
### WhatsAppBusinessAccountHistoryEventType

Specific event type of the activity

**Type**: string

**Enum Values**: "ACCOUNT_MIGRATED_FROM_OBO_TO_SHARED", "ACCOUNT_MIGRATION_FROM_OBO_TO_SHARED_INTENT", "ACCOUNT_REVIEW_STATUS_UPDATED", "ACCOUNT_SANDBOX_ELIGIBLE", "ACCOUNT_VERIFIED", "APP_INSTALLED", "APP_UNINSTALLED", "BILLING_ADDED", "BILLING_DELETED", "BILLING_UPDATED", "BOT_CREATED", "BOT_UPDATED", "BUSINESS_CAPABILITY_UPDATED", "BUSINESS_PRIMARY_LOCATION_COUNTRY_UPDATED", "BUSINESS_PROFILE_PICTURE_UPDATED", "BUSINESS_PROFILE_UPDATED", "CALLING_CONFIG_CHANGED", "CALLING_STATUS_CHANGED", "DATA_LOCALIZATION_SETTING_CHANGED", "DEFAULT", "MESSAGE_TEMPLATE_ADDED", "MESSAGE_TEMPLATE_DELETED", "MESSAGE_TEMPLATE_EDITED", "NAME_REVERFICATION_REQUESTED", "OFFICIAL_BUSINESS_ACCOUNT_REQUEST", "OTP_REQUESTED", "OTP_VERIFIED", "PARTNER_ADDED", "PARTNER_REMOVED", "PAYMENT_CONFIGURATION_UPDATED", "PHONE_MIGRATION_COMPLETED", "PHONE_MIGRATION_STARTED", "PHONE_NUMBER_ADDED", "PHONE_NUMBER_DELETED", "PHONE_NUMBER_DEREGISTERED_FROM_CLOUD_API", "PHONE_NUMBER_OBA_APPROVED", "PHONE_NUMBER_REGISTERED_ON_CLOUD_API", "SEARCH_STATUS_CHANGED_TO_NON_VISIBLE", "SEARCH_STATUS_CHANGED_TO_PENDING_VISIBLE", "SEARCH_STATUS_CHANGED_TO_VISIBLE", "TWO_STEP_VERIFICATION_PIN_CHANGED", "TWO_STEP_VERIFICATION_PIN_REMOVED", "TWO_STEP_VERIFICATION_PIN_RESET_REQUESTED", "USER_ADDED", "USER_DELETED", "USER_PERMISSION_ADDED", "USER_PERMISSION_UPDATED", "WELCOME_MESSAGE_SEQUENCE_ADDED", "WELCOME_MESSAGE_SEQUENCE_DELETED", "WELCOME_MESSAGE_SEQUENCE_UPDATED", "WHATSAPP_BUSINESS_PAYMENT_TOS_ACCEPTED"

<jumplink id="activitylist"></jumplink>
### ActivityList

Paginated list of WhatsApp Business Account activities

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| data | array of [WhatsAppBusinessActivityHistory](#whatsappbusinessactivityhistory) | ✓ | Array of activity records |
| paging | [Paging](#paging) |  |  |

<jumplink id="paging"></jumplink>
### Paging

Pagination information for activity results

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| cursors | [Cursors](#object-cursors-1) |  |  |
| previous | string |  | Graph API endpoint URL for the previous page of results |
| next | string |  | Graph API endpoint URL for the next page of results |

<jumplink id="graphapierror"></jumplink>
### GraphAPIError

Standard Graph API error response

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| error | [Error](#object-error-2) | ✓ |  |

## Inline Object Definitions

<jumplink id="object-cursors-1"></jumplink>
### Cursors

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| before | string |  | Cursor pointing to the start of the page of data |
| after | string |  | Cursor pointing to the end of the page of data |

<jumplink id="object-error-2"></jumplink>
### Error

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| message | string | ✓ | Human-readable error message |
| type | string | ✓ | Error category type |
| code | integer | ✓ | Numeric error code |
| error_subcode | integer |  | More specific error subcode when available |
| fbtrace_id | string |  | Unique identifier for debugging and support requests with Meta |
| is_transient | boolean |  | Indicates whether this error is temporary and the request should be retried |
| error_user_title | string |  | User-friendly error title for display purposes |
| error_user_msg | string |  | User-friendly error message for display purposes |

## Authentication

| Scheme | Type | Location |
|--------|------|----------|
| bearerAuth | HTTP Bearer | Header: `Authorization` |

### Usage Examples

- **bearerAuth**: Include `Authorization: Bearer your-token-here` in request headers

### Global Authentication Requirements

All endpoints require: bearerAuth
````