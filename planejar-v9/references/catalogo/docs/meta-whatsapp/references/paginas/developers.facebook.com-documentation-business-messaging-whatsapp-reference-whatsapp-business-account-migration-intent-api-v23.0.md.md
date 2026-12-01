<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api/v23.0.md -->
````
## Base URL

| URL | Description |
|-----|-------------|
| https://graph.facebook.com | Production Graph API server |

## APIs

| Method | Endpoint |
|--------|----------|
| GET | [/{Version}/{Migration-Intent-ID}](#get-version-migration-intent-id) |
| POST | [/{Version}/{WABA-ID}/migration_intent](#post-version-waba-id-migration-intent) |

<jumplink id="get-version-migration-intent-id"></jumplink>
## GET /{Version}/{Migration-Intent-ID}

Get Migration Intent Details

Retrieve details for a specific Migration Intent Node. This endpoint provides
comprehensive information about the migration intent, including current status,
source and destination WABA details, solution information, and operation history.

**Use Cases:**
- Monitor status of ongoing migration operations
- Retrieve migration intent configuration details
- Audit migration operation progress
- Verify migration parameters and settings

**Response Fields:**
The response includes the complete Migration Intent Node with all available
fields including id, waba, destination_waba, solution, status, and timestamps.

### Header Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| User-Agent | string |  | Identifies the client application, SDK, and spec version being used. This header is used to track adoption of the Business Messaging OpenAPI specification and its specific versions. It enables Meta to monitor API usage, adoption rates, and deprecation timelines. Format patterns: - OpenAPI Spec: Meta-Business-Messaging-SDK/{ver};spec={spec-ver} - Third-party SDK: {Generator}/{ver} Meta-Business-Messaging-SDK/{spec-ver} - Native Meta SDK: Meta-Business-Messaging-SDK-{Lang}/{version} Examples: - Meta-Business-Messaging-SDK/1.0.0;spec=2025-09-30 - Swagger-Codegen/1.0.0 Meta-Business-Messaging-SDK/2025-09-30 - Meta-Business-Messaging-SDK-Python/2.1.0 |
| Authorization | string | ✓ | Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token. |

### Path Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| Version | string | ✓ | Graph API version to use for this request. Determines the API behavior and available features. |
| Migration-Intent-ID | string | ✓ | Migration Intent Node ID. This ID identifies the specific migration intent configuration to retrieve. |

### Query Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| fields | string |  | Comma-separated list of fields to include in the response. If not specified, default fields (id, waba, destination_waba, solution, status) will be returned. |

### Responses

**200**

Successfully retrieved migration intent details

**Content Type**: `application/json`

**Schema**: [MigrationIntentNode](#migrationintentnode)

**400**

Bad Request - Invalid parameters or malformed request

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Invalid parameter: Migration-Intent-ID must be a valid numeric string",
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
        "message": "Your app doesn't have permission to access this migration intent",
        "type": "OAuthException",
        "code": 200,
        "error_subcode": 1349174,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "error_user_title": "Permission Denied",
        "error_user_msg": "Your app doesn't have permission to access this resource"
    }
}\n```

**404**

Not Found - Migration Intent ID does not exist or is not accessible

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Migration Intent not found",
        "type": "GraphMethodException",
        "code": 803,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**429**

Too Many Requests - Rate limit exceeded

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Application request limit reached",
        "type": "OAuthException",
        "code": 4,
        "error_subcode": 2446079,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "is_transient": true
    }
}\n```

**500**

Internal Server Error - Unexpected server error

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "An unexpected error occurred. Please retry your request",
        "type": "GraphMethodException",
        "code": 2,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "is_transient": true
    }
}\n```

<jumplink id="post-version-waba-id-migration-intent"></jumplink>
## POST /{Version}/{WABA-ID}/migration_intent

Create Migration Intent

Create a new migration intent for a WhatsApp Business Account.
This endpoint allows authorized solution providers to initiate migration operations
for business accounts, facilitating transfers between different solution providers
or business contexts.

**Use Cases:**
- Initiate account migration process between solution providers
- Request transfer of business account management
- Schedule migration operations for future execution
- Coordinate multi-partner migration transitions

**Rate Limiting:**
Standard Graph API rate limits apply. Use appropriate retry logic with exponential backoff.

**Migration Process:**
1. Create migration intent with appropriate parameters
2. System validates migration eligibility and permissions
3. Intent enters PENDING status awaiting approvals
4. Business and partner notifications are triggered
5. Upon approval, migration operation is scheduled or executed
6. Status updates are provided throughout the process

### Header Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| User-Agent | string |  | Identifies the client application, SDK, and spec version being used. This header is used to track adoption of the Business Messaging OpenAPI specification and its specific versions. It enables Meta to monitor API usage, adoption rates, and deprecation timelines. Format patterns: - OpenAPI Spec: Meta-Business-Messaging-SDK/{ver};spec={spec-ver} - Third-party SDK: {Generator}/{ver} Meta-Business-Messaging-SDK/{spec-ver} - Native Meta SDK: Meta-Business-Messaging-SDK-{Lang}/{version} Examples: - Meta-Business-Messaging-SDK/1.0.0;spec=2025-09-30 - Swagger-Codegen/1.0.0 Meta-Business-Messaging-SDK/2025-09-30 - Meta-Business-Messaging-SDK-Python/2.1.0 |
| Authorization | string | ✓ | Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token. |

### Path Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| Version | string | ✓ | Graph API version to use for this request. Determines the API behavior and available features. |
| WABA-ID | string | ✓ | WhatsApp Business Account ID. This ID identifies the source WABA for which the migration intent is being created. |

### Request Body (Required)

**Content Type**: `application/json`

**Schema**: [MigrationIntentRequest](#migrationintentrequest)

### Responses

**200**

Successfully created migration intent

**Content Type**: `application/json`

**Schema**: [MigrationIntentResponse](#migrationintentresponse)

**400**

Bad Request - Invalid parameters or malformed request

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Invalid parameter: destination_waba_id must be a valid numeric string",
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
        "message": "Your app doesn't have permission to create migration intent for this WABA",
        "type": "OAuthException",
        "code": 200,
        "error_subcode": 1349174,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "error_user_title": "Permission Denied",
        "error_user_msg": "Your app doesn't have permission to access this resource"
    }
}\n```

**404**

Not Found - WABA ID, Destination WABA ID, or Solution ID does not exist or is not accessible

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "WhatsApp Business Account, Destination WABA, or Solution not found",
        "type": "GraphMethodException",
        "code": 803,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**422**

Unprocessable Entity - Request parameters are valid but cannot be processed

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Migration intent cannot be created for WABA in current state",
        "type": "GraphMethodException",
        "code": 100,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**429**

Too Many Requests - Rate limit exceeded

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Application request limit reached",
        "type": "OAuthException",
        "code": 4,
        "error_subcode": 2446079,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "is_transient": true
    }
}\n```

**500**

Internal Server Error - Unexpected server error

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "An unexpected error occurred. Please retry your request",
        "type": "GraphMethodException",
        "code": 2,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "is_transient": true
    }
}\n```

# Components

## Schemas

<jumplink id="migrationintentnode"></jumplink>
### MigrationIntentNode

WhatsApp Business Account Migration Intent Node

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string | ✓ | Unique identifier for the Migration Intent Node |
| waba | [WhatsAppBusinessAccount](#whatsappbusinessaccount) | ✓ |  |
| destination_waba | [WhatsAppBusinessAccount](#whatsappbusinessaccount) | ✓ |  |
| solution | [WhatsAppBusinessSolution](#whatsappbusinesssolution) | ✓ |  |
| status | [MigrationStatus](#migrationstatus) | ✓ |  |
| created_time | string (date-time) |  | Timestamp when the migration intent was created (ISO 8601 format) |
| updated_time | string (date-time) |  | Timestamp when the migration intent was last updated (ISO 8601 format) |

<jumplink id="whatsappbusinessaccount"></jumplink>
### WhatsAppBusinessAccount

WhatsApp Business Account information

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string | ✓ | WhatsApp Business Account ID |
| name | string | ✓ | Business account name |
| status | One of "ACTIVE", "INACTIVE", "PENDING" |  | Current status of the business account |
| timezone_id | string |  | Timezone ID for the business account |
| message_template_namespace | string |  | Message template namespace for the business account |

<jumplink id="whatsappbusinesssolution"></jumplink>
### WhatsAppBusinessSolution

WhatsApp Business Solution information

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string | ✓ | Solution ID |
| name | string | ✓ | Solution name |
| partner_id | string |  | Partner ID associated with the solution |
| status | One of "ACTIVE", "INACTIVE", "PENDING" |  | Current status of the solution |

<jumplink id="migrationstatus"></jumplink>
### MigrationStatus

Status of the migration intent

**Type**: string

**Enum Values**: "PENDING", "IN_PROGRESS", "COMPLETED", "FAILED", "CANCELLED", "APPROVED", "REJECTED"

<jumplink id="migrationintentrequest"></jumplink>
### MigrationIntentRequest

Request payload for migration intent operations

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| destination_waba_id | string | ✓ | Destination WhatsApp Business Account ID for migration |
| solution_id | string | ✓ | Unique identifier for the WhatsApp Business Solution |
| migration_reason | string | ✓ | Reason for the migration |
| scheduled_execution_time | string (date-time) |  | Scheduled time for migration execution (ISO 8601 format) |
| preserve_data | boolean |  | Whether to preserve existing account data during migration |
| metadata | [Metadata](#object-metadata-1) |  | Additional metadata for the migration operation |

<jumplink id="migrationintentresponse"></jumplink>
### MigrationIntentResponse

Response for migration intent operations

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| success | boolean | ✓ | Indicates if the migration intent operation was successful |
| migration_intent_id | string | ✓ | Unique identifier for the migration intent request |
| status | [MigrationStatus](#migrationstatus) |  |  |
| estimated_completion_time | string (date-time) |  | Estimated completion time for the migration operation (ISO 8601 format) |
| approval_required | boolean |  | Indicates if additional approval is required for the operation |
| next_steps | array of string |  | List of next steps required to complete the migration operation |

<jumplink id="graphapierror"></jumplink>
### GraphAPIError

Standard Graph API error response

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| error | [Error](#object-error-2) | ✓ |  |

## Inline Object Definitions

<jumplink id="object-metadata-1"></jumplink>
### Metadata

Additional metadata for the migration operation

**Additional Properties**: Allowed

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

All endpoints require: **bearerAuth**
````