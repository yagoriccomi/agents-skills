<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api -->
WhatsApp Business Platform

# WhatsApp Business Account - Migration Intent API

Version

v23.0

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api/v23.0.md/)

[Download OpenAPI spec](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api/v23.0.openapi.yaml/)

Was this helpful?

API for managing Migration Intent operations for WhatsApp Business Accounts.

This endpoint allows authorized applications to manage migration intent operations for

WhatsApp Business Accounts, facilitating seamless account migrations between different

business management contexts and solution providers.

Prerequisites:

WhatsApp Business Account must exist and be accessible to the requesting app

Requesting app must have `whatsapp_business_management` permission with completed App Review

System user access token with appropriate business management permissions

Valid WABA ID that belongs to your app or partnership

Valid solution configuration for migration operations

Use Cases:

Facilitate WhatsApp Business Account migrations between solution providers

Manage account transitions from one business context to another

Coordinate migration operations for multi-partner solution environments

Handle business account ownership and management transitions

Support solution provider migrations and data transfers

Security & Privacy:

Migration operations respect app ownership and partnership boundaries

Only authorized apps can perform migration operations

All migration operations are logged and auditable

All requests require valid authentication tokens with appropriate permissions

Operations are subject to business validation and approval workflows

## Base URL

| https://graph.facebook.com |

## Endpoints

| GET | [/{Version}/{Migration-Intent-ID}](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api#get-version-migration-intent-id) |
| POST | [/{Version}/{WABA-ID}/migration\_intent](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/migration-intent-api#post-version-waba-id-migration-intent) |

* * *

## GET /{Version}/{Migration-Intent-ID}

Retrieve details for a specific Migration Intent Node. This endpoint provides

comprehensive information about the migration intent, including current status,

source and destination WABA details, solution information, and operation history.

Use Cases:

Monitor status of ongoing migration operations

Retrieve migration intent configuration details

Audit migration operation progress

Verify migration parameters and settings

Response Fields:

The response includes the complete Migration Intent Node with all available

fields including id, waba, destination\_waba, solution, status, and timestamps.

### Request Syntax

**GET**/{Version}/{Migration-Intent-ID}

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{Migration-Intent-ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401403404429500

* * *

```
{
  "pending_migration": {
    "summary": "Pending migration intent",
    "value": {
      "id": "1234567890123456",
      "waba": {
        "id": "1234567890123456",
        "name": "Source Business Account",
        "status": "ACTIVE",
        "timezone_id": "1",
        "message_template_namespace": "58e6d318_b627_4112_b9c7_2961197553ea"
      },
      "destination_waba": {
        "id": "2345678901234567",
        "name": "Destination Business Account",
        "status": "ACTIVE",
        "timezone_id": "1",
        "message_template_namespace": "ba30dd89_2ebd_41e4_b805_f2c05ae04cc9"
      },
      "solution": {
        "id": "3456789012345678",
        "name": "My Business Solution",
        "partner_id": "4567890123456789",
        "status": "ACTIVE"
      },
      "status": "PENDING",
      "created_time": "2024-01-15T10:30:00Z",
      "updated_time": "2024-01-15T14:45:00Z"
    }
  }
}
```

Header Parameters

* * *

User-Agentstring

Identifies the client application, SDK, and spec version being used. This header is used to track adoption of the Business Messaging OpenAPI specification and its specific versions. It enables Meta to monitor API usage, adoption rates, and deprecation timelines.

Format patterns: - OpenAPI Spec: Meta-Business-Messaging-SDK/{ver};spec={spec-ver} - Third-party SDK: {Generator}/{ver} Meta-Business-Messaging-SDK/{spec-ver} - Native Meta SDK: Meta-Business-Messaging-SDK-{Lang}/{version}

Examples: - Meta-Business-Messaging-SDK/1.0.0;spec=2025-09-30 - Swagger-Codegen/1.0.0 Meta-Business-Messaging-SDK/2025-09-30 - Meta-Business-Messaging-SDK-Python/2.1.0

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version to use for this request. Determines the API behavior and available features.

Migration-Intent-IDstring·required

Migration Intent Node ID. This ID identifies the specific migration intent

configuration to retrieve.

Query Parameters

* * *

fieldsstring

Comma-separated list of fields to include in the response. If not specified,

default fields (id, waba, destination\_waba, solution, status) will be returned.

Responses

* * *

200

Successfully retrieved migration intent details

Content Type: application/json

Schema: MigrationIntentNode

Show child attributes

* * *

MigrationIntentNode

* * *

idstring·required

Unique identifier for the Migration Intent Node

* * *

wabaWhatsAppBusinessAccount·required

WhatsApp Business Account information

Show child attributes

* * *

idstring·required

WhatsApp Business Account ID

* * *

namestring·required

Business account name

* * *

statusOne of "ACTIVE", "INACTIVE", "PENDING"

Current status of the business account

* * *

timezone\_idstring

Timezone ID for the business account

* * *

message\_template\_namespacestring

Message template namespace for the business account

* * *

destination\_wabaWhatsAppBusinessAccount·required

WhatsApp Business Account information

Show child attributes

* * *

idstring·required

WhatsApp Business Account ID

* * *

namestring·required

Business account name

* * *

statusOne of "ACTIVE", "INACTIVE", "PENDING"

Current status of the business account

* * *

timezone\_idstring

Timezone ID for the business account

* * *

message\_template\_namespacestring

Message template namespace for the business account

* * *

solutionWhatsAppBusinessSolution·required

WhatsApp Business Solution information

Show child attributes

* * *

idstring·required

Solution ID

* * *

namestring·required

Solution name

* * *

partner\_idstring

Partner ID associated with the solution

* * *

statusOne of "ACTIVE", "INACTIVE", "PENDING"

Current status of the solution

* * *

statusMigrationStatus·required

Status of the migration intent

* * *

created\_timestring (date-time)

Timestamp when the migration intent was created (ISO 8601 format)

* * *

updated\_timestring (date-time)

Timestamp when the migration intent was last updated (ISO 8601 format)

400

Bad Request - Invalid parameters or malformed request

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

401

Unauthorized - Invalid or missing access token

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

403

Forbidden - Insufficient permissions or access denied

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

404

Not Found - Migration Intent ID does not exist or is not accessible

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

429

Too Many Requests - Rate limit exceeded

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

500

Internal Server Error - Unexpected server error

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{Migration-Intent-ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401403404429500

* * *

```
{
  "pending_migration": {
    "summary": "Pending migration intent",
    "value": {
      "id": "1234567890123456",
      "waba": {
        "id": "1234567890123456",
        "name": "Source Business Account",
        "status": "ACTIVE",
        "timezone_id": "1",
        "message_template_namespace": "58e6d318_b627_4112_b9c7_2961197553ea"
      },
      "destination_waba": {
        "id": "2345678901234567",
        "name": "Destination Business Account",
        "status": "ACTIVE",
        "timezone_id": "1",
        "message_template_namespace": "ba30dd89_2ebd_41e4_b805_f2c05ae04cc9"
      },
      "solution": {
        "id": "3456789012345678",
        "name": "My Business Solution",
        "partner_id": "4567890123456789",
        "status": "ACTIVE"
      },
      "status": "PENDING",
      "created_time": "2024-01-15T10:30:00Z",
      "updated_time": "2024-01-15T14:45:00Z"
    }
  }
}
```

* * *

## POST /{Version}/{WABA-ID}/migration\_intent

Create a new migration intent for a WhatsApp Business Account.

This endpoint allows authorized solution providers to initiate migration operations

for business accounts, facilitating transfers between different solution providers

or business contexts.

Use Cases:

Initiate account migration process between solution providers

Request transfer of business account management

Schedule migration operations for future execution

Coordinate multi-partner migration transitions

Rate Limiting:

Standard Graph API rate limits apply. Use appropriate retry logic with exponential backoff.

Migration Process:

Create migration intent with appropriate parameters

System validates migration eligibility and permissions

Intent enters PENDING status awaiting approvals

Business and partner notifications are triggered

Upon approval, migration operation is scheduled or executed

Status updates are provided throughout the process

### Request Syntax

**POST**/{Version}/{WABA-ID}/migration\_intent

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/migration_intent' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "destination_waba_id": "2345678901234567",
  "solution_id": "3456789012345678",
  "migration_reason": "Migrating account to new solution provider for better service",
  "preserve_data": true,
  "metadata": {
    "business_approval_id": "approval_789012",
    "migration_type": "solution_transfer"
  }
}'
```

Select status code

200400401403404422429500

* * *

```
{
  "migration_initiated": {
    "summary": "Migration intent successfully initiated",
    "value": {
      "success": true,
      "migration_intent_id": "migration_123456789",
      "status": "PENDING",
      "estimated_completion_time": "2024-12-01T12:00:00Z",
      "approval_required": true,
      "next_steps": [\
        "Await business approval",\
        "Confirm migration settings",\
        "Schedule data transfer"\
      ]
    }
  },
  "migration_scheduled": {
    "summary": "Migration intent successfully scheduled",
    "value": {
      "success": true,
      "migration_intent_id": "migration_987654321",
      "status": "APPROVED",
      "estimated_completion_time": "2024-12-01T10:00:00Z",
      "approval_required": false,
      "next_steps": [\
        "Automatic execution at scheduled time"\
      ]
    }
  }
}
```

Header Parameters

* * *

User-Agentstring

Identifies the client application, SDK, and spec version being used. This header is used to track adoption of the Business Messaging OpenAPI specification and its specific versions. It enables Meta to monitor API usage, adoption rates, and deprecation timelines.

Format patterns: - OpenAPI Spec: Meta-Business-Messaging-SDK/{ver};spec={spec-ver} - Third-party SDK: {Generator}/{ver} Meta-Business-Messaging-SDK/{spec-ver} - Native Meta SDK: Meta-Business-Messaging-SDK-{Lang}/{version}

Examples: - Meta-Business-Messaging-SDK/1.0.0;spec=2025-09-30 - Swagger-Codegen/1.0.0 Meta-Business-Messaging-SDK/2025-09-30 - Meta-Business-Messaging-SDK-Python/2.1.0

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version to use for this request. Determines the API behavior and available features.

WABA-IDstring·required

WhatsApp Business Account ID. This ID identifies the source WABA for which the

migration intent is being created.

Request BodyRequired

* * *

Content Type: application/json

Schema: MigrationIntentRequest

Show child attributes

* * *

MigrationIntentRequest

* * *

destination\_waba\_idstring·required

Destination WhatsApp Business Account ID for migration

* * *

solution\_idstring·required

Unique identifier for the WhatsApp Business Solution

* * *

migration\_reasonstring·required

Reason for the migration

* * *

scheduled\_execution\_timestring (date-time)

Scheduled time for migration execution (ISO 8601 format)

* * *

preserve\_databoolean

Whether to preserve existing account data during migration

* * *

metadataMap<string, any>

Additional metadata for the migration operation

Responses

* * *

200

Successfully created migration intent

Content Type: application/json

Schema: MigrationIntentResponse

Show child attributes

* * *

MigrationIntentResponse

* * *

successboolean·required

Indicates if the migration intent operation was successful

* * *

migration\_intent\_idstring·required

Unique identifier for the migration intent request

* * *

statusMigrationStatus

Status of the migration intent

* * *

estimated\_completion\_timestring (date-time)

Estimated completion time for the migration operation (ISO 8601 format)

* * *

approval\_requiredboolean

Indicates if additional approval is required for the operation

* * *

next\_stepsarray of string

List of next steps required to complete the migration operation

Show child attributes

* * *

next\_steps\[\]string

400

Bad Request - Invalid parameters or malformed request

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

401

Unauthorized - Invalid or missing access token

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

403

Forbidden - Insufficient permissions or access denied

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

404

Not Found - WABA ID, Destination WABA ID, or Solution ID does not exist or is not accessible

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

422

Unprocessable Entity - Request parameters are valid but cannot be processed

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

429

Too Many Requests - Rate limit exceeded

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

500

Internal Server Error - Unexpected server error

Content Type: application/json

Schema: GraphAPIError

Show child attributes

* * *

GraphAPIError

* * *

errorobject·required

Show child attributes

* * *

messagestring·required

Human-readable error message

* * *

typestring·required

Error category type

* * *

codeinteger·required

Numeric error code

* * *

error\_subcodeinteger

More specific error subcode when available

* * *

fbtrace\_idstring

Unique identifier for debugging and support requests with Meta

* * *

is\_transientboolean

Indicates whether this error is temporary and the request should be retried

* * *

error\_user\_titlestring

User-friendly error title for display purposes

* * *

error\_user\_msgstring

User-friendly error message for display purposes

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/migration_intent' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "destination_waba_id": "2345678901234567",
  "solution_id": "3456789012345678",
  "migration_reason": "Migrating account to new solution provider for better service",
  "preserve_data": true,
  "metadata": {
    "business_approval_id": "approval_789012",
    "migration_type": "solution_transfer"
  }
}'
```

Select status code

200400401403404422429500

* * *

```
{
  "migration_initiated": {
    "summary": "Migration intent successfully initiated",
    "value": {
      "success": true,
      "migration_intent_id": "migration_123456789",
      "status": "PENDING",
      "estimated_completion_time": "2024-12-01T12:00:00Z",
      "approval_required": true,
      "next_steps": [\
        "Await business approval",\
        "Confirm migration settings",\
        "Schedule data transfer"\
      ]
    }
  },
  "migration_scheduled": {
    "summary": "Migration intent successfully scheduled",
    "value": {
      "success": true,
      "migration_intent_id": "migration_987654321",
      "status": "APPROVED",
      "estimated_completion_time": "2024-12-01T10:00:00Z",
      "approval_required": false,
      "next_steps": [\
        "Automatic execution at scheduled time"\
      ]
    }
  }
}
```

## Authentication

| Method | How to send it |
| --- | --- |
| Authorization header | `Authorization: Bearer {bearer-token}` |

### Global Authentication Requirements

All endpoints require:

`Authorization: Bearer {bearer-token}`

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *