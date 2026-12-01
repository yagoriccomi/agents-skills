<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/extended-credits-api/v25.0.md -->
````
## Base URL

| URL | Description |
|-----|-------------|
| https://graph.facebook.com | Production Graph API server |

## APIs

| Method | Endpoint |
|--------|----------|
| GET | [/{Version}/{Business-ID}/extendedcredits](#get-version-business-id-extendedcredits) |

<jumplink id="get-version-business-id-extendedcredits"></jumplink>
## GET /{Version}/{Business-ID}/extendedcredits

Get Extended Credit Lines

Retrieve extended credit line information for a business account, including
balances, credit availability, ownership, and billing details.

### Header Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| User-Agent | string |  | The user agent string identifying the client software making the request. |
| Authorization | string | ✓ | Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token. |

### Path Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| Version | string | ✓ | Graph API version |
| Business-ID | string | ✓ | The unique identifier of the Meta Business Portfolio |

### Query Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| fields | string |  | Comma-separated list of fields to include in the response. Available fields: id, credit_type, balance, credit_available, max_balance, online_max_balance, allocated_amount, partition_from, owner_business, owner_business_name, is_automated_experience, legal_entity_name, send_bill_to_biz_name, liable_biz_name, receiving_credit_allocation_config, is_access_revoked, is_shared_credit_line_enabled_for_mpa |
| order_by_is_owned_credential | boolean |  | When true, reorders results so owning credentials appear before receiving credentials. |

### Responses

**200**

Extended credit lines retrieved successfully

**Content Type**: `application/json`

**Schema**: [ExtendedCreditsResponse](#extendedcreditsresponse)

**400**

Bad Request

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

Unauthorized

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Invalid OAuth access token",
        "type": "OAuthException",
        "code": 190,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**403**

Forbidden

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Insufficient permissions to access extended credits",
        "type": "OAuthException",
        "code": 200,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**404**

Not Found

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "Business not found",
        "type": "GraphMethodException",
        "code": 803,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn"
    }
}\n```

**500**

Internal Server Error

**Content Type**: `application/json`

**Schema**: [GraphAPIError](#graphapierror)

**Example**:\n```json\n{
    "error": {
        "message": "An unexpected error occurred",
        "type": "GraphMethodException",
        "code": 2,
        "fbtrace_id": "AXsgnV2Cm3ZMGF3dF_cfYIn",
        "is_transient": true
    }
}\n```

# Components

## Schemas

<jumplink id="extendedcreditline"></jumplink>
### ExtendedCreditLine

Extended credit line associated with a business account

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string |  | Unique identifier for the extended credit line |
| credit_type | [ExtendedCreditType](#extendedcredittype) |  |  |
| balance | [CurrencyAmount](#currencyamount) |  |  |
| credit_available | [CurrencyAmount](#currencyamount) |  |  |
| max_balance | [CurrencyAmount](#currencyamount) |  |  |
| online_max_balance | [CurrencyAmount](#currencyamount) |  |  |
| allocated_amount | [CurrencyAmount](#currencyamount) |  |  |
| partition_from | string |  | Partition source for the credit line |
| owner_business | [Owner_business](#object-owner_business-1) |  | Business that owns this credit line |
| owner_business_name | string |  | Name of the business that owns this credit line |
| is_automated_experience | boolean |  | Whether this credit line uses automated experience |
| legal_entity_name | string |  | Legal entity name associated with the credit line |
| send_bill_to_biz_name | string |  | Name of the business to send bills to |
| liable_biz_name | string |  | Name of the liable business |
| receiving_credit_allocation_config | [Receiving_credit_allocation_config](#object-receiving_credit_allocation_config-2) |  | Credit allocation configuration for receiving credentials |
| is_access_revoked | boolean |  | Whether access to this credit line has been revoked |
| is_shared_credit_line_enabled_for_mpa | boolean |  | Whether shared credit line is enabled for managed partner accounts |

<jumplink id="extendedcredittype"></jumplink>
### ExtendedCreditType

Type of extended credit

**Type**: string

**Enum Values**: "ADS_BUSINESS", "ADS_SEQUENTIAL", "APP2USER", "PAY_LATER", "UNSPECIFIED", "WHATSAPP_BUSINESS"

<jumplink id="currencyamount"></jumplink>
### CurrencyAmount

Currency amount with formatting details

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| amount | string |  | Formatted currency amount |
| amount_in_hundredths | string |  | Amount in hundredths (minor currency units) |
| currency | string |  | ISO 4217 currency code |
| offsetted_amount | string |  | Offset amount in minor currency units |

<jumplink id="extendedcreditsresponse"></jumplink>
### ExtendedCreditsResponse

Response containing the list of extended credit lines

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| data | array of [ExtendedCreditLine](#extendedcreditline) |  | Array of extended credit line entries |
| paging | [CursorPaging](#cursorpaging) |  |  |

<jumplink id="cursorpaging"></jumplink>
### CursorPaging

Cursor-based pagination information

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| cursors | [Cursors](#object-cursors-3) |  |  |
| previous | string |  | URL for the previous page of results |
| next | string |  | URL for the next page of results |

<jumplink id="graphapierror"></jumplink>
### GraphAPIError

Standard Graph API error response

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| error | [Error](#object-error-4) | ✓ |  |

## Inline Object Definitions

<jumplink id="object-owner_business-1"></jumplink>
### Owner_business

Business that owns this credit line

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string |  | Unique identifier for the owning business |
| name | string |  | Name of the owning business |

<jumplink id="object-receiving_credit_allocation_config-2"></jumplink>
### Receiving_credit_allocation_config

Credit allocation configuration for receiving credentials

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| id | string |  | Unique identifier for the allocation config |
| partition_type | string |  | Type of credit allocation partition |
| currency_amount | [CurrencyAmount](#currencyamount) |  |  |

<jumplink id="object-cursors-3"></jumplink>
### Cursors

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| before | string |  | Cursor pointing to the start of the page |
| after | string |  | Cursor pointing to the end of the page |

<jumplink id="object-error-4"></jumplink>
### Error

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| message | string | ✓ | Human-readable error message |
| type | string | ✓ | Error category type |
| code | integer | ✓ | Numeric error code |
| error_subcode | integer |  | More specific error subcode |
| fbtrace_id | string |  | Unique identifier for debugging |
| is_transient | boolean |  | Whether this error is temporary |

## Authentication

| Scheme | Type | Location |
|--------|------|----------|
| bearerAuth | HTTP Bearer | Header: `Authorization` |

### Usage Examples

- **bearerAuth**: Include `Authorization: Bearer your-token-here` in request headers

### Global Authentication Requirements

All endpoints require: bearerAuth
````