<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/schedules-api/v25.0.md -->
````
## Base URL

| URL | Description |
|-----|-------------|
| https://graph.facebook.com | Production Graph API server |

## APIs

| Method | Endpoint |
|--------|----------|
| GET | [/{Version}/{WABA-ID}/schedules](#get-version-waba-id-schedules) |
| POST | [/{Version}/{WABA-ID}/schedules](#post-version-waba-id-schedules) |

<jumplink id="get-version-waba-id-schedules"></jumplink>
## GET /{Version}/{WABA-ID}/schedules

Get WhatsApp Business Account Schedules

Retrieve campaign schedules associated with a WhatsApp Business Account.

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
| fields | string |  | Comma-separated list of fields to include in the response. Default fields: name, description, delivery_time, status. Available fields: id, name, description, delivery_time, status |
| limit | integer [min: 1, max: 100] |  | Maximum number of schedules to return per page |
| after | string |  | Cursor for pagination - retrieve records after this cursor |
| before | string |  | Cursor for pagination - retrieve records before this cursor |

### Responses

**200**

Successfully retrieved WhatsApp Business Account schedules

**Content Type**: `application/json`

**Schema**: [WhatsAppBusinessCampaignSchedulesConnection](#whatsappbusinesscampaignschedulesconnection)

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

Forbidden - Insufficient permissions or access denied

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Your app doesn't have permission to access this WhatsApp Business Account",
        "type": "OAuthException",
        "code": 200,
        "error_subcode": 1349174,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

<jumplink id="post-version-waba-id-schedules"></jumplink>
## POST /{Version}/{WABA-ID}/schedules

Create WhatsApp Business Account Schedule

Create a new campaign schedule for a WhatsApp Business Account.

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

### Request Body (Required)

**Content Type**: `application/json`

**Schema**: [ScheduleCreateRequest](#schedulecreaterequest)

### Responses

**200**

Successfully created schedule

**Content Type**: `application/json`

**Schema**: [ScheduleCreateResponse](#schedulecreateresponse)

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
        "message": "Your app doesn't have permission to access this WhatsApp Business Account",
        "type": "OAuthException",
        "code": 200,
        "error_subcode": 1349174,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

# Components

## Schemas

<jumplink id="whatsappbusinesscampaignschedule"></jumplink>
### WhatsAppBusinessCampaignSchedule

WhatsApp Business Account campaign schedule

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string |  | Unique identifier for the schedule |
| delivery_time | integer (int64) |  | Unix timestamp for scheduled delivery time |
| description | string |  | Description of the schedule |
| name | string |  | Name of the schedule |
| status | [WhatsAppBusinessCampaignScheduleStatus](#whatsappbusinesscampaignschedulestatus) |  |  |

<jumplink id="whatsappbusinesscampaignschedulestatus"></jumplink>
### WhatsAppBusinessCampaignScheduleStatus

Current status of the campaign schedule

**Type**: string

**Enum Values**: "COMPLETED", "FAILED", "SCHEDULED", "SENDING"

<jumplink id="whatsappbusinesscampaignschedulesconnection"></jumplink>
### WhatsAppBusinessCampaignSchedulesConnection

Paginated collection of WhatsApp Business Account campaign schedules

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| data | array of [WhatsAppBusinessCampaignSchedule](#whatsappbusinesscampaignschedule) | ✓ | Array of schedule records |
| paging | [CursorPaging](#cursorpaging) |  |  |

<jumplink id="cursorpaging"></jumplink>
### CursorPaging

Cursor-based pagination information

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| cursors | [Cursors](#object-cursors-1) |  |  |
| previous | string |  | URL for the previous page of results |
| next | string |  | URL for the next page of results |

<jumplink id="schedulecreaterequest"></jumplink>
### ScheduleCreateRequest

Request payload for creating a new campaign schedule

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| hsm_id | string | ✓ | Template (HSM) ID for the campaign |
| audience_id | string | ✓ | Audience ID for the campaign |
| waba_cs_id | string | ✓ | WABA customer status ID (phone number) |
| description | string | ✓ | Description of the schedule |
| name | string | ✓ | Name of the schedule |
| delivery_time | integer (int64) | ✓ | Unix timestamp for scheduled delivery time |

<jumplink id="schedulecreateresponse"></jumplink>
### ScheduleCreateResponse

Response after successfully creating a schedule

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string | ✓ | Unique identifier for the created schedule |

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
| before | string |  | Cursor pointing to the start of the page |
| after | string |  | Cursor pointing to the end of the page |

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