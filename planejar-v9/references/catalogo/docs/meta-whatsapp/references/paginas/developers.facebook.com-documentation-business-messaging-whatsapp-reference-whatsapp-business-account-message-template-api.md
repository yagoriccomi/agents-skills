<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api -->
WhatsApp Business Platform

# WhatsApp Cloud API - Message Template API

Version

v24.0v25.0

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api/v25.0.md/)

[Download OpenAPI spec](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api/v25.0.openapi.yaml/)

Was this helpful?

Create, retrieve, update, and delete message templates for WhatsApp Business.

Message templates are pre-approved message formats required for business-initiated

conversations outside the 24-hour customer service window.

## Base URL

| https://graph.facebook.com |

## Endpoints

| GET | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#get-version-waba-id-message-templates) |
| POST | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-waba-id-message-templates) |
| DELETE | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#delete-version-waba-id-message-templates) |
| GET | [/{Version}/{TEMPLATE\_ID}](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#get-version-template-id) |
| POST | [/{Version}/{TEMPLATE\_ID}](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#post-version-template-id) |

* * *

## GET /{Version}/{WABA-ID}/message\_templates

Retrieve message templates for a WhatsApp Business Account. Returns paginated

results with template details including status, category, components, and quality scores.

### Request Syntax

**GET**/{Version}/{WABA-ID}/message\_templates

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401403404500

* * *

```
{
  "templates_list": {
    "summary": "List of message templates",
    "value": {
      "data": [\
        {\
          "id": "1234567890123456",\
          "name": "hello_world",\
          "status": "APPROVED",\
          "category": "UTILITY",\
          "language": "en_US",\
          "parameter_format": "NAMED",\
          "message_send_ttl_seconds": 86400,\
          "is_primary_device_delivery_only": false,\
          "quality_score": {\
            "score": "GREEN",\
            "date": 1705312200\
          },\
          "source": "manual",\
          "components": [\
            {\
              "type": "HEADER",\
              "format": "TEXT",\
              "text": "Hello {{1}}"\
            },\
            {\
              "type": "BODY",\
              "text": "Welcome to our service, {{1}}!"\
            },\
            {\
              "type": "FOOTER",\
              "text": "Reply STOP to unsubscribe"\
            }\
          ]\
        },\
        {\
          "id": "2345678901234567",\
          "name": "order_update",\
          "status": "APPROVED",\
          "category": "UTILITY",\
          "sub_category": "ORDER_STATUS",\
          "language": "en_US",\
          "quality_score": {\
            "score": "GREEN",\
            "date": 1705312200\
          },\
          "source": "manual"\
        }\
      ],
      "paging": {
        "cursors": {
          "after": "QVFIUjJ5WjBpMGpJWXprYzVYaVhabW9PVks4ZD0"
        }
      }
    }
  }
}
```

Header Parameters

* * *

User-Agentstring

The user agent string identifying the client software making the request.

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version

WABA-IDstring·required

WhatsApp Business Account ID

Query Parameters

* * *

fieldsstring

Comma-separated list of fields to include in the response.

Available fields: id, ad\_account\_id, ad\_adset\_id, ad\_campaign\_id, ad\_id,

bid\_spec, category, components, correct\_category, cta\_url\_link\_tracking\_opted\_out,

degrees\_of\_freedom\_spec, display\_format, health\_status, is\_primary\_device\_delivery\_only,

is\_sms\_fallback\_enabled, language, last\_updated\_time, library\_template\_name,

message\_send\_ttl\_seconds, name, parameter\_format, previous\_category, quality\_score,

rejected\_reason, source, status, sub\_category

limitinteger \[min: 1\]

Maximum number of templates to return per page

afterstring

Cursor for next page of results

beforestring

Cursor for previous page of results

Responses

* * *

200

Successfully retrieved message templates

Content Type: application/json

Schema: MessageTemplatesResponse

Show child attributes

* * *

MessageTemplatesResponse

* * *

dataarray of MessageTemplate

Array of message templates

Show child attributes

* * *

data\[\]MessageTemplate

WhatsApp Business message template (HSM)

Show child attributes

* * *

idstring

Unique identifier for the message template

* * *

ad\_account\_idstring

Associated ad account ID for click-to-WhatsApp ad templates

* * *

ad\_adset\_idstring

Associated ad set ID

* * *

ad\_campaign\_idstring

Associated ad campaign ID

* * *

ad\_idstring

Associated ad group ID

* * *

bid\_specobject

Bid specification for marketing message templates

Show child attributes

* * *

bid\_strategystring

Bid strategy for the template

* * *

bid\_amountinteger

Bid amount in currency minor units

* * *

categoryWhatsAppBusinessHSMTag

Template category

* * *

componentsarray of object

Template components (header, body, footer, buttons)

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

typeOne of "BODY", "BUTTONS", "CAROUSEL", "FOOTER", "HEADER", "LIMITED\_TIME\_OFFER"

Component type

* * *

textstring

Text content of the component

* * *

formatOne of "DOCUMENT", "IMAGE", "LOCATION", "TEXT", "VIDEO"

Format of the header component

* * *

buttonsarray of object

Button components

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

typeOne of "CATALOG", "COPY\_CODE", "FLOW", "MPM", "OTP", "PHONE\_NUMBER", "QUICK\_REPLY", "URL"

Button type

* * *

textstring

Button label text

* * *

urlstring

URL for URL buttons

* * *

phone\_numberstring

Phone number for call buttons

* * *

otp\_typeOne of "COPY\_CODE", "ONE\_TAP", "ZERO\_TAP"

OTP button type for authentication templates

* * *

autofill\_textstring

Autofill button text for one-tap OTP buttons

* * *

package\_namestring

Android package name for one-tap OTP buttons

* * *

signature\_hashstring

Android app signature hash for one-tap OTP buttons

* * *

flow\_idstring

Flow ID for flow buttons

* * *

flow\_namestring

Flow name for flow buttons (alternative to flow\_id)

* * *

flow\_jsonstring

Inline flow JSON definition for flow buttons

* * *

flow\_actionOne of "data\_exchange", "navigate"

Flow action type

* * *

navigate\_screenstring

Screen ID to navigate to for flow buttons

* * *

add\_security\_recommendationboolean

Whether to add security recommendation text to authentication templates

* * *

code\_expiration\_minutesinteger

OTP code expiration time in minutes for authentication templates

* * *

exampleobject

Example values for template parameters

Show child attributes

* * *

header\_textarray of string

Example values for header text parameters

Show child attributes

* * *

header\_text\[\]string

* * *

header\_handlearray of string

Media handle IDs for header media examples

Show child attributes

* * *

header\_handle\[\]string

* * *

body\_textarray of array of string

Example values for body text parameters

Show child attributes

* * *

body\_text\[\]array of string

Show child attributes

* * *

body\_text\[\]\[\]string

* * *

correct\_categoryWhatsAppBusinessHSMTag

Template category

* * *

cta\_url\_link\_tracking\_opted\_outboolean

Whether CTA URL link tracking is opted out

* * *

degrees\_of\_freedom\_specobject

Marketing message creative degrees of freedom specification

* * *

display\_formatWhatsAppBusinessMessageDisplayFormat

Display format for the template

* * *

health\_statusobject

Health status information for the template

Show child attributes

* * *

can\_send\_messagestring

Whether messages can be sent using this template

* * *

is\_primary\_device\_delivery\_onlyboolean

Whether this template is restricted to primary device delivery only

* * *

is\_sms\_fallback\_enabledboolean

Whether SMS fallback is enabled for this template

* * *

languagestring

Language code of the template

* * *

last\_updated\_timeinteger (int64)

Unix timestamp when the template was last updated

* * *

library\_template\_namestring

Name of the library template this was created from

* * *

message\_send\_ttl\_secondsinteger (int64)

Time-to-live in seconds for messages sent using this template

* * *

namestring

Name of the template

* * *

parameter\_formatBusinessMessagingHSMParameterFormat

Parameter format for the template

* * *

previous\_categoryWhatsAppBusinessHSMTag

Template category

* * *

quality\_scoreobject

Quality score information for the template

Show child attributes

* * *

scoreWhatsAppBusinessHSMQualityScore

Quality score rating for the template

* * *

reasonstring

Reason for the current quality score

* * *

reasonsarray of string

List of reasons affecting the quality score

Show child attributes

* * *

reasons\[\]string

* * *

dateinteger (int64)

Unix timestamp of the quality score evaluation

* * *

rejected\_reasonWhatsAppBusinessHSMRejectionReason

Reason the template was rejected

* * *

sourceWhatsAppBusinessHSMSource

How the template was created

* * *

statusWhatsAppBusinessHSMStatus

Current status of the message template

* * *

sub\_categoryWhatsAppBusinessHSMTagSubCategory

Template sub-category for utility templates

* * *

pagingCursorPaging

Cursor-based pagination information

Show child attributes

* * *

cursorsobject

Show child attributes

* * *

beforestring

Cursor pointing to the start of the page

* * *

afterstring

Cursor pointing to the end of the page

* * *

nextstring

URL for the next page of results

* * *

previousstring

URL for the previous page of results

400

Bad Request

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

401

Unauthorized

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

403

Forbidden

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

404

Not Found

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

500

Internal Server Error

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401403404500

* * *

```
{
  "templates_list": {
    "summary": "List of message templates",
    "value": {
      "data": [\
        {\
          "id": "1234567890123456",\
          "name": "hello_world",\
          "status": "APPROVED",\
          "category": "UTILITY",\
          "language": "en_US",\
          "parameter_format": "NAMED",\
          "message_send_ttl_seconds": 86400,\
          "is_primary_device_delivery_only": false,\
          "quality_score": {\
            "score": "GREEN",\
            "date": 1705312200\
          },\
          "source": "manual",\
          "components": [\
            {\
              "type": "HEADER",\
              "format": "TEXT",\
              "text": "Hello {{1}}"\
            },\
            {\
              "type": "BODY",\
              "text": "Welcome to our service, {{1}}!"\
            },\
            {\
              "type": "FOOTER",\
              "text": "Reply STOP to unsubscribe"\
            }\
          ]\
        },\
        {\
          "id": "2345678901234567",\
          "name": "order_update",\
          "status": "APPROVED",\
          "category": "UTILITY",\
          "sub_category": "ORDER_STATUS",\
          "language": "en_US",\
          "quality_score": {\
            "score": "GREEN",\
            "date": 1705312200\
          },\
          "source": "manual"\
        }\
      ],
      "paging": {
        "cursors": {
          "after": "QVFIUjJ5WjBpMGpJWXprYzVYaVhabW9PVks4ZD0"
        }
      }
    }
  }
}
```

* * *

## POST /{Version}/{WABA-ID}/message\_templates

Create a new message template for a WhatsApp Business Account. Templates must be

approved before they can be used to send messages.

### Request Syntax

**POST**/{Version}/{WABA-ID}/message\_templates

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "name": "seasonal_promotion",
  "language": "en",
  "category": "MARKETING",
  "components": [\
    {\
      "type": "HEADER",\
      "format": "TEXT",\
      "text": "Our {{1}} is on!",\
      "example": {\
        "header_text": [\
          "Summer Sale"\
        ]\
      }\
    },\
    {\
      "type": "BODY",\
      "text": "Shop now through {{1}} and use code {{2}} to get {{3}} off.",\
      "example": {\
        "body_text": [\
          [\
            "25OFF",\
            "25%"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Use the buttons below to manage your subscriptions"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "QUICK_REPLY",\
          "text": "Unsubscribe from Promos"\
        },\
        {\
          "type": "QUICK_REPLY",\
          "text": "Unsubscribe from All"\
        }\
      ]\
    }\
  ]
}'
```

Select status code

200400401403500

* * *

```
{
  "marketing_template": {
    "summary": "Marketing template with quick reply buttons",
    "value": {
      "id": "1234567890123456",
      "status": "PENDING",
      "category": "MARKETING"
    }
  },
  "authentication_template": {
    "summary": "Authentication template response",
    "value": {
      "id": "2345678901234567",
      "status": "PENDING",
      "category": "AUTHENTICATION"
    }
  },
  "utility_template": {
    "summary": "Utility template response",
    "value": {
      "id": "3456789012345678",
      "status": "PENDING",
      "category": "UTILITY"
    }
  }
}
```

Header Parameters

* * *

User-Agentstring

The user agent string identifying the client software making the request.

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version

WABA-IDstring·required

WhatsApp Business Account ID

Request BodyRequired

* * *

Content Type: application/json

Schema: object

Show child attributes

* * *

namestring·required

Template name (lowercase alphanumeric and underscores only)

* * *

languagestring·required

Template language code

* * *

categoryWhatsAppBusinessHSMTag·required

Template category

* * *

parameter\_formatBusinessMessagingHSMParameterFormat

Parameter format for the template

* * *

componentsarray of object

Template components

Show child attributes

* * *

components\[\]object

* * *

allow\_category\_changeboolean

Allow Meta to reassign the template category

* * *

cta\_url\_link\_tracking\_opted\_outboolean

Opt out of CTA URL link tracking

* * *

message\_send\_ttl\_secondsinteger

Time-to-live for messages using this template

* * *

sub\_categoryWhatsAppBusinessHSMTagSubCategory

Template sub-category for utility templates

* * *

display\_formatWhatsAppBusinessMessageDisplayFormat

Display format for the template

* * *

library\_template\_namestring

Name of the library template to clone

* * *

library\_template\_button\_inputsarray of object

Button inputs for library template cloning

Show child attributes

* * *

library\_template\_button\_inputs\[\]object

* * *

library\_template\_body\_inputsobject

Body inputs for library template cloning

* * *

is\_primary\_device\_delivery\_onlyboolean

Restrict to primary device delivery only

* * *

send\_typeWhatsAppBusinessMarketingMessagesHSMSendType

Send type for marketing message templates

Responses

* * *

200

Template created successfully

Content Type: application/json

Schema: CreateTemplateResponse

Show child attributes

* * *

CreateTemplateResponse

* * *

idstring

ID of the created template

* * *

statusWhatsAppBusinessHSMStatus

Current status of the message template

* * *

categoryWhatsAppBusinessHSMTag

Template category

400

Bad Request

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

401

Unauthorized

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

403

Forbidden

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

500

Internal Server Error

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "name": "seasonal_promotion",
  "language": "en",
  "category": "MARKETING",
  "components": [\
    {\
      "type": "HEADER",\
      "format": "TEXT",\
      "text": "Our {{1}} is on!",\
      "example": {\
        "header_text": [\
          "Summer Sale"\
        ]\
      }\
    },\
    {\
      "type": "BODY",\
      "text": "Shop now through {{1}} and use code {{2}} to get {{3}} off.",\
      "example": {\
        "body_text": [\
          [\
            "25OFF",\
            "25%"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Use the buttons below to manage your subscriptions"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "QUICK_REPLY",\
          "text": "Unsubscribe from Promos"\
        },\
        {\
          "type": "QUICK_REPLY",\
          "text": "Unsubscribe from All"\
        }\
      ]\
    }\
  ]
}'
```

Select status code

200400401403500

* * *

```
{
  "marketing_template": {
    "summary": "Marketing template with quick reply buttons",
    "value": {
      "id": "1234567890123456",
      "status": "PENDING",
      "category": "MARKETING"
    }
  },
  "authentication_template": {
    "summary": "Authentication template response",
    "value": {
      "id": "2345678901234567",
      "status": "PENDING",
      "category": "AUTHENTICATION"
    }
  },
  "utility_template": {
    "summary": "Utility template response",
    "value": {
      "id": "3456789012345678",
      "status": "PENDING",
      "category": "UTILITY"
    }
  }
}
```

* * *

## DELETE /{Version}/{WABA-ID}/message\_templates

Delete message templates from a WhatsApp Business Account. Can delete by name

(all languages), by specific template ID, or by multiple template IDs.

### Request Syntax

**DELETE**/{Version}/{WABA-ID}/message\_templates

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request DELETE \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401500

* * *

```
{
  "success": true
}
```

Header Parameters

* * *

User-Agentstring

The user agent string identifying the client software making the request.

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version

WABA-IDstring·required

WhatsApp Business Account ID

Query Parameters

* * *

namestring

Template name to delete (deletes all languages if hsm\_id not specified)

hsm\_idstring

Specific template ID to delete (used with name for single-language deletion)

hsm\_idsstring

JSON array of template IDs to delete (max 100)

Responses

* * *

200

Templates deleted successfully

Content Type: application/json

Schema: SuccessResponse

Show child attributes

* * *

SuccessResponse

* * *

successboolean

Whether the operation was successful

400

Bad Request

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

401

Unauthorized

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

500

Internal Server Error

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

Select language

cURLJavaScriptPython

* * *

```
curl --request DELETE \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401500

* * *

```
{
  "success": true
}
```

* * *

## GET /{Version}/{TEMPLATE\_ID}

Retrieve a specific message template by its ID with all available fields.

### Request Syntax

**GET**/{Version}/{TEMPLATE\_ID}

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{TEMPLATE_ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401404500

* * *

```
{
  "approved_template": {
    "summary": "Approved marketing template",
    "value": {
      "id": "1234567890123456",
      "name": "seasonal_promotion",
      "status": "APPROVED",
      "category": "MARKETING",
      "language": "en_US",
      "parameter_format": "NAMED",
      "message_send_ttl_seconds": 86400,
      "is_primary_device_delivery_only": false,
      "is_sms_fallback_enabled": false,
      "last_updated_time": 1705312200,
      "source": "manual",
      "quality_score": {
        "score": "GREEN",
        "date": 1705312200
      },
      "components": [\
        {\
          "type": "BODY",\
          "text": "Hi {{1}}, check out our seasonal sale!"\
        }\
      ]
    }
  },
  "rejected_template": {
    "summary": "Rejected template",
    "value": {
      "id": "2345678901234567",
      "name": "bad_template",
      "status": "REJECTED",
      "category": "MARKETING",
      "language": "en_US",
      "rejected_reason": "PROMOTIONAL"
    }
  }
}
```

Header Parameters

* * *

User-Agentstring

The user agent string identifying the client software making the request.

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version

TEMPLATE\_IDstring·required

Message template ID

Query Parameters

* * *

fieldsstring

Comma-separated list of fields to include in the response.

Available fields: id, ad\_account\_id, ad\_adset\_id, ad\_campaign\_id, ad\_id,

bid\_spec, category, components, correct\_category, cta\_url\_link\_tracking\_opted\_out,

degrees\_of\_freedom\_spec, display\_format, health\_status, is\_primary\_device\_delivery\_only,

is\_sms\_fallback\_enabled, language, last\_updated\_time, library\_template\_name,

message\_send\_ttl\_seconds, name, parameter\_format, previous\_category, quality\_score,

rejected\_reason, source, status, sub\_category

Responses

* * *

200

Successfully retrieved message template

Content Type: application/json

Schema: MessageTemplate

Show child attributes

* * *

MessageTemplate

* * *

idstring

Unique identifier for the message template

* * *

ad\_account\_idstring

Associated ad account ID for click-to-WhatsApp ad templates

* * *

ad\_adset\_idstring

Associated ad set ID

* * *

ad\_campaign\_idstring

Associated ad campaign ID

* * *

ad\_idstring

Associated ad group ID

* * *

bid\_specobject

Bid specification for marketing message templates

Show child attributes

* * *

bid\_strategystring

Bid strategy for the template

* * *

bid\_amountinteger

Bid amount in currency minor units

* * *

categoryWhatsAppBusinessHSMTag

Template category

* * *

componentsarray of object

Template components (header, body, footer, buttons)

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

typeOne of "BODY", "BUTTONS", "CAROUSEL", "FOOTER", "HEADER", "LIMITED\_TIME\_OFFER"

Component type

* * *

textstring

Text content of the component

* * *

formatOne of "DOCUMENT", "IMAGE", "LOCATION", "TEXT", "VIDEO"

Format of the header component

* * *

buttonsarray of object

Button components

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

typeOne of "CATALOG", "COPY\_CODE", "FLOW", "MPM", "OTP", "PHONE\_NUMBER", "QUICK\_REPLY", "URL"

Button type

* * *

textstring

Button label text

* * *

urlstring

URL for URL buttons

* * *

phone\_numberstring

Phone number for call buttons

* * *

otp\_typeOne of "COPY\_CODE", "ONE\_TAP", "ZERO\_TAP"

OTP button type for authentication templates

* * *

autofill\_textstring

Autofill button text for one-tap OTP buttons

* * *

package\_namestring

Android package name for one-tap OTP buttons

* * *

signature\_hashstring

Android app signature hash for one-tap OTP buttons

* * *

flow\_idstring

Flow ID for flow buttons

* * *

flow\_namestring

Flow name for flow buttons (alternative to flow\_id)

* * *

flow\_jsonstring

Inline flow JSON definition for flow buttons

* * *

flow\_actionOne of "data\_exchange", "navigate"

Flow action type

* * *

navigate\_screenstring

Screen ID to navigate to for flow buttons

* * *

add\_security\_recommendationboolean

Whether to add security recommendation text to authentication templates

* * *

code\_expiration\_minutesinteger

OTP code expiration time in minutes for authentication templates

* * *

exampleobject

Example values for template parameters

Show child attributes

* * *

header\_textarray of string

Example values for header text parameters

Show child attributes

* * *

header\_text\[\]string

* * *

header\_handlearray of string

Media handle IDs for header media examples

Show child attributes

* * *

header\_handle\[\]string

* * *

body\_textarray of array of string

Example values for body text parameters

Show child attributes

* * *

body\_text\[\]array of string

Show child attributes

* * *

body\_text\[\]\[\]string

* * *

correct\_categoryWhatsAppBusinessHSMTag

Template category

* * *

cta\_url\_link\_tracking\_opted\_outboolean

Whether CTA URL link tracking is opted out

* * *

degrees\_of\_freedom\_specobject

Marketing message creative degrees of freedom specification

* * *

display\_formatWhatsAppBusinessMessageDisplayFormat

Display format for the template

* * *

health\_statusobject

Health status information for the template

Show child attributes

* * *

can\_send\_messagestring

Whether messages can be sent using this template

* * *

is\_primary\_device\_delivery\_onlyboolean

Whether this template is restricted to primary device delivery only

* * *

is\_sms\_fallback\_enabledboolean

Whether SMS fallback is enabled for this template

* * *

languagestring

Language code of the template

* * *

last\_updated\_timeinteger (int64)

Unix timestamp when the template was last updated

* * *

library\_template\_namestring

Name of the library template this was created from

* * *

message\_send\_ttl\_secondsinteger (int64)

Time-to-live in seconds for messages sent using this template

* * *

namestring

Name of the template

* * *

parameter\_formatBusinessMessagingHSMParameterFormat

Parameter format for the template

* * *

previous\_categoryWhatsAppBusinessHSMTag

Template category

* * *

quality\_scoreobject

Quality score information for the template

Show child attributes

* * *

scoreWhatsAppBusinessHSMQualityScore

Quality score rating for the template

* * *

reasonstring

Reason for the current quality score

* * *

reasonsarray of string

List of reasons affecting the quality score

Show child attributes

* * *

reasons\[\]string

* * *

dateinteger (int64)

Unix timestamp of the quality score evaluation

* * *

rejected\_reasonWhatsAppBusinessHSMRejectionReason

Reason the template was rejected

* * *

sourceWhatsAppBusinessHSMSource

How the template was created

* * *

statusWhatsAppBusinessHSMStatus

Current status of the message template

* * *

sub\_categoryWhatsAppBusinessHSMTagSubCategory

Template sub-category for utility templates

400

Bad Request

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

401

Unauthorized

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

404

Not Found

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

500

Internal Server Error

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

Select language

cURLJavaScriptPython

* * *

```
curl --request GET \
  --url 'https://graph.facebook.com/{Version}/{TEMPLATE_ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{}'
```

Select status code

200400401404500

* * *

```
{
  "approved_template": {
    "summary": "Approved marketing template",
    "value": {
      "id": "1234567890123456",
      "name": "seasonal_promotion",
      "status": "APPROVED",
      "category": "MARKETING",
      "language": "en_US",
      "parameter_format": "NAMED",
      "message_send_ttl_seconds": 86400,
      "is_primary_device_delivery_only": false,
      "is_sms_fallback_enabled": false,
      "last_updated_time": 1705312200,
      "source": "manual",
      "quality_score": {
        "score": "GREEN",
        "date": 1705312200
      },
      "components": [\
        {\
          "type": "BODY",\
          "text": "Hi {{1}}, check out our seasonal sale!"\
        }\
      ]
    }
  },
  "rejected_template": {
    "summary": "Rejected template",
    "value": {
      "id": "2345678901234567",
      "name": "bad_template",
      "status": "REJECTED",
      "category": "MARKETING",
      "language": "en_US",
      "rejected_reason": "PROMOTIONAL"
    }
  }
}
```

* * *

## POST /{Version}/{TEMPLATE\_ID}

Update an existing message template. Only approved or rejected templates can be edited.

### Request Syntax

**POST**/{Version}/{TEMPLATE\_ID}

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{TEMPLATE_ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "category": "MARKETING",
  "components": [\
    {\
      "type": "HEADER",\
      "format": "TEXT",\
      "text": "Fall Sale"\
    },\
    {\
      "type": "BODY",\
      "text": "Hi {{1}}, our Fall Sale is on! Use code {{2}} for {{3}} off.",\
      "example": {\
        "body_text": [\
          [\
            "25OFF",\
            "25%"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Not interested? Tap Stop Promotions"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "QUICK_REPLY",\
          "text": "Stop promotions"\
        }\
      ]\
    }\
  ]
}'
```

Select status code

200400401500

* * *

```
{
  "success": true
}
```

Header Parameters

* * *

User-Agentstring

The user agent string identifying the client software making the request.

Authorizationstring·required

Bearer token for API authentication. This should be a valid access token obtained through the appropriate OAuth flow or system user token.

Path Parameters

* * *

Versionstring·required

Graph API version

TEMPLATE\_IDstring·required

Message template ID to edit

Request BodyRequired

* * *

Content Type: application/json

Schema: object

Show child attributes

* * *

componentsarray of object

Updated template components

Show child attributes

* * *

components\[\]object

* * *

categoryWhatsAppBusinessHSMTag

Template category

* * *

parameter\_formatBusinessMessagingHSMParameterFormat

Parameter format for the template

* * *

allow\_category\_changeboolean

Allow Meta to reassign the template category

* * *

cta\_url\_link\_tracking\_opted\_outboolean

Opt out of CTA URL link tracking

* * *

message\_send\_ttl\_secondsinteger

Time-to-live for messages using this template

* * *

sub\_categoryWhatsAppBusinessHSMTagSubCategory

Template sub-category for utility templates

* * *

display\_formatWhatsAppBusinessMessageDisplayFormat

Display format for the template

* * *

is\_primary\_device\_delivery\_onlyboolean

Restrict to primary device delivery only

Responses

* * *

200

Template updated successfully

Content Type: application/json

Schema: SuccessResponse

Show child attributes

* * *

SuccessResponse

* * *

successboolean

Whether the operation was successful

400

Bad Request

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

401

Unauthorized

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

500

Internal Server Error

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

More specific error subcode

* * *

fbtrace\_idstring

Unique identifier for debugging

* * *

is\_transientboolean

Whether this error is temporary

* * *

error\_user\_titlestring

User-friendly error title

* * *

error\_user\_msgstring

User-friendly error message

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{TEMPLATE_ID}' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "category": "MARKETING",
  "components": [\
    {\
      "type": "HEADER",\
      "format": "TEXT",\
      "text": "Fall Sale"\
    },\
    {\
      "type": "BODY",\
      "text": "Hi {{1}}, our Fall Sale is on! Use code {{2}} for {{3}} off.",\
      "example": {\
        "body_text": [\
          [\
            "25OFF",\
            "25%"\
          ]\
        ]\
      }\
    },\
    {\
      "type": "FOOTER",\
      "text": "Not interested? Tap Stop Promotions"\
    },\
    {\
      "type": "BUTTONS",\
      "buttons": [\
        {\
          "type": "QUICK_REPLY",\
          "text": "Stop promotions"\
        }\
      ]\
    }\
  ]
}'
```

Select status code

200400401500

* * *

```
{
  "success": true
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