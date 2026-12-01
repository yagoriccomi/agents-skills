WhatsApp Business Platform

# WhatsApp Cloud API - Register API

Version

v23.0

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/register-api/v23.0.md/)

[Download OpenAPI spec](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/register-api/v23.0.openapi.yaml/)

Was this helpful?

[WhatsApp Cloud API](https://developers.facebook.com/docs/whatsapp/cloud-api), hosted by Meta, is the official WhatsApp Business Platform API used for business messaging. This collection contains common queries, sample responses, and links to supporting documentation that can help you quickly get started with the API.

## \#\# Cloud API Overview

Cloud API allows medium and large businesses to communicate with customers at scale. Using the API, businesses can build systems that connect thousands of customers with agents or bots, enabling both programmatic and manual communication. Additionally, businesses can integrate the API with numerous backend systems, such as CRM and marketing platforms.

[https://developers.facebook.com/docs/whatsapp/cloud-api/overview](https://developers.facebook.com/docs/whatsapp/cloud-api/overview)

## \#\# Getting Started with Cloud API

To use the API and this collection you must have a Meta business portfolio, a WhatsApp Business Account, and a business phone number. If you complete the steps in the Cloud API [Get Started](https://developers.facebook.com/docs/whatsapp/cloud-api/get-started) guide, these assets will be created for you.

## \#\# Get Started as a Solution Partner

[This guide](https://developers.facebook.com/docs/whatsapp/solution-providers/get-started-for-solution-partners) goes over the steps Solution Partners need to take in order to offer the Cloud API to their customers.

## \#\# Migrating from On-Premises API to Cloud API

[This guide explains how to migrate](https://developers.facebook.com/docs/whatsapp/cloud-api/guides/migrating-from-onprem-to-cloud) business phone numbers from On-Premises API to Cloud API.

## \#\# Environment

This collection has a corresponding WhatsApp Cloud API Postman [environment](https://l.facebook.com/l.php?u=https%3A%2F%2Flearning.postman.com%2Fdocs%2Fsending-requests%2Fmanaging-environments%2F&h=AUBiie72K6dOtVtSF086NQGUxk5IwhbLBEx4OOSQzmWgLD5jK7MNDZMzcV9r4qrMNwact650N6wJPYXpsy9OBE11sMgfHlOQtYOEgixIUsnQPHE5st60iaPfKzLY0au1PYe3w1OX2KB3Ow) which you must select when using the collection. Set current values for the variables defined in this environment if you wish to use the collection to perform queries.

You can find most of these values in the [WhatsApp Manager](https://business.facebook.com/wa/manage/home/) or the WhatsApp \> Getting Started panel in the [app dashboard](https://developers.facebook.com/apps). However, if you have an access token and your business portfolio ID, you can use queries in the collection to get the remaining values.

## \#\# Access tokens

The API supports both user and system user access tokens. You can get a user access token by loading your app in the [app dashboard](https://developers.facebook.com/apps) and navigating to the WhatsApp > Getting Started panel. Alternatively you can use the [Graph API Explorer](https://developers.facebook.com/tools/explorer/) to generate one.

Since user access tokens expire after 24 hours, you'll likely want to generate a system user access token, which lasts up to 60 days (or permanently, if you wish). See [Access Tokens](https://developers.facebook.com/docs/whatsapp/business-management-api/get-started#access-tokens) to learn how to create a system user and system user access token.

Once you have your token, save it as a current value in the environment.

## \#\# Business portfolio ID

You can get your business portfolio ID by signing into the [Meta Business Suite](https://business.facebook.com/). The ID appears in the URL as the `business_id` query string parameter value. Once you save this as a current value in the environment, go to the WhatsApp Business Account (WABA) folder and run the Get all owned WABAs query. This will return your WABA ID, which you can save to your environment and then use to determine your business phone number ID.

## \#\# Permissions

The API only relies on two permissions:

whatsapp\_business\_management

whatsapp\_business\_messaging

Note that if you get a user access token from the app dashboard, your app will automatically be granted these permissions (by you, on your behalf), so you can use the token to test right away.

Queries that target your business portfolio require the business\_management permission, which you may also need based on your business use case. Most developers do not need this permission, however, as accessing your business portfolio is uncommon, and the Meta Business Suite provides nearly all of this functionality anyway.

## \#\# Access token debugger

You can paste any token you generate into the [access token debugger](https://developers.facebook.com/tools/debug/accesstoken/) to see what type of token it is and what permission you have granted to your app.

## \#\# Pagination

Endpoints that return lists/collections may [paginate results](https://developers.facebook.com/docs/graph-api/results) (you'll see previous and next properties in the response). Use the URLs from these properties to get the previous or next set of results. Note that if you click one of these links in Postman, it will open a new query in a new tab which you must save before running (otherwise it can't read your environment variables), so you may wish to cut and paste the URL and run the query in the same tab in which it was returned.

## Base URL

| https://graph.facebook.com |

## Endpoints

| POST | [/{Version}/{Phone-Number-ID}/register](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/register-api#post-version-phone-number-id-register) |
| POST | [/{Version}/{Phone-Number-ID}/deregister](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/register-api#post-version-phone-number-id-deregister) |

* * *

## POST /{Version}/{Phone-Number-ID}/register

With your phone number’s ID in hand, you can register it. In the registration API call, you perform two actions at the same time:

Register the phone.

Enable [two-step verification](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2Fgeneral%2Fverification%2Fabout-two-step-verification&h=AUBiie72K6dOtVtSF086NQGUxk5IwhbLBEx4OOSQzmWgLD5jK7MNDZMzcV9r4qrMNwact650N6wJPYXpsy9OBE11sMgfHlOQtYOEgixIUsnQPHE5st60iaPfKzLY0au1PYe3w1OX2KB3Ow) by setting a 6-digit registration code — you must set this code on your end. Save and memorize this code as it can be requested later. Setting up two-factor authentication is a requirement to use the Cloud API.

Embedded Signup Users

A phone number must be registered within 14 days after going through the Embedded Signup flow. If the phone number is not registered during that window, the phone number must go through the Embedded Signup flow again prior to registration.

### Request Syntax

**POST**/{Version}/{Phone-Number-ID}/register

Try it

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{Phone-Number-ID}/register' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "backup": {
    "data": "BACKUP_DATA",
    "password": "P455w0rd##"
  },
  "messaging_product": "whatsapp",
  "pin": "123678"
}'
```

Select status code

200

* * *

```
{
  "Migrate Account": {
    "value": {
      "success": "true"
    }
  },
  "Register Phone": {
    "value": {
      "success": true
    }
  },
  "Register Phone Number": {
    "value": {
      "success": "true"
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

Phone-Number-IDstring·required

Request BodyOptional

* * *

Content Type: application/json

Schema: object

Show child attributes

* * *

backupobject

Show child attributes

* * *

datastring

* * *

passwordstring

* * *

messaging\_productstring

* * *

pinstring

Responses

* * *

With your phone number’s ID in hand, you can register it. In the registration API call, you perform two actions at the same time:

Register the phone.

Enable [two-step verification](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2Fgeneral%2Fverification%2Fabout-two-step-verification&h=AUBiie72K6dOtVtSF086NQGUxk5IwhbLBEx4OOSQzmWgLD5jK7MNDZMzcV9r4qrMNwact650N6wJPYXpsy9OBE11sMgfHlOQtYOEgixIUsnQPHE5st60iaPfKzLY0au1PYe3w1OX2KB3Ow) by setting a 6-digit registration code — you must set this code on your end. Save and memorize this code as it can be requested later. Setting up two-factor authentication is a requirement to use the Cloud API.

Embedded Signup Users

A phone number must be registered within 14 days after going through the Embedded Signup flow. If the phone number is not registered during that window, the phone number must go through the Embedded Signup flow again prior to registration.

200

Register Phone Number / Register Phone / Migrate Account

Content Type: application/json

Schema: object

Show child attributes

* * *

successMust be any of: string, boolean, string

Show child attributes

* * *

string

* * *

boolean

* * *

string

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{Phone-Number-ID}/register' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "backup": {
    "data": "BACKUP_DATA",
    "password": "P455w0rd##"
  },
  "messaging_product": "whatsapp",
  "pin": "123678"
}'
```

Select status code

200

* * *

```
{
  "Migrate Account": {
    "value": {
      "success": "true"
    }
  },
  "Register Phone": {
    "value": {
      "success": true
    }
  },
  "Register Phone Number": {
    "value": {
      "success": "true"
    }
  }
}
```

* * *

## POST /{Version}/{Phone-Number-ID}/deregister

To deregister your phone, make a POST call to `{{Phone-Number-ID}}/deregister`. Deregister Phone removes a previously registered phone. You can always re-register your phone using by repeating the registration process.

#### Response

A successful response returns:

```
{
    "success": true
}
```

### Request Syntax

**POST**/{Version}/{Phone-Number-ID}/deregister

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{Phone-Number-ID}/deregister' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: text/plain' \
  --data '""'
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

Phone-Number-IDstring·required

Request BodyOptional

* * *

Content Type: text/plain

Responses

* * *

To deregister your phone, make a POST call to `{{Phone-Number-ID}}/deregister`. Deregister Phone removes a previously registered phone. You can always re-register your phone using by repeating the registration process.

#### Response

A successful response returns:

```
{
    "success": true
}
```

200

Successfully deregistered the specified phone number.

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{Phone-Number-ID}/deregister' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: text/plain' \
  --data '""'
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *