<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api -->
WhatsApp Business Platform

# WhatsApp Cloud API - Template API

Version

v23.0

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api/v23.0.md/)

[Download OpenAPI spec](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api/v23.0.openapi.yaml/)

Was this helpful?

Create, retrieve, update, and delete message templates.

Manage pre-approved message formats for business-initiated conversations.

Includes template submission, localization, and quality score metrics.

## Base URL

| https://graph.facebook.com |

## Endpoints

| GET | [/{Version}/{TEMPLATE\_ID}](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#get-version-template-id) |
| POST | [/{Version}/{TEMPLATE\_ID}](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#post-version-template-id) |
| GET | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#get-version-waba-id-message-templates) |
| POST | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#post-version-waba-id-message-templates) |
| DELETE | [/{Version}/{WABA-ID}/message\_templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/template-api#delete-version-waba-id-message-templates) |

* * *

## GET /{Version}/{TEMPLATE\_ID}

Guide: [Message Templates](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/overview)

Guide: [How To Monitor Quality Signals](https://developers.facebook.com/docs/whatsapp/guides/how-to-monitor-quality-signals)

Endpoint reference: [WhatsApp Message Template](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-hsm/)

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

200

* * *

```
{
  "Example response": {
    "value": {
      "category": "MARKETING",
      "components": [\
        {\
          "format": "TEXT",\
          "text": "Fall Sale",\
          "type": "HEADER"\
        },\
        {\
          "example": {\
            "body_text": [\
              [\
                "FALL25"\
              ]\
            ]\
          },\
          "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
          "type": "BODY"\
        },\
        {\
          "text": "Not interested in any of our sales? Tap Stop Promotions",\
          "type": "FOOTER"\
        },\
        {\
          "buttons": [\
            {\
              "text": "Stop promotions",\
              "type": "QUICK_REPLY"\
            }\
          ],\
          "type": "BUTTONS"\
        }\
      ],
      "id": "920070352646140",
      "language": "en_US",
      "name": "2023_april_promo",
      "status": "APPROVED"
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

TEMPLATE\_IDstring·required

Responses

* * *

200

Example response

Content Type: application/json

Schema: object

Show child attributes

* * *

categorystring

* * *

componentsarray of object

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

buttonsarray of object

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

textstring

* * *

typestring

* * *

exampleobject

Show child attributes

* * *

body\_textarray of array of string

Show child attributes

* * *

body\_text\[\]array of string

Show child attributes

* * *

body\_text\[\]\[\]string

* * *

formatstring

* * *

textstring

* * *

typestring

* * *

idstring

* * *

languagestring

* * *

namestring

* * *

statusstring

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

200

* * *

```
{
  "Example response": {
    "value": {
      "category": "MARKETING",
      "components": [\
        {\
          "format": "TEXT",\
          "text": "Fall Sale",\
          "type": "HEADER"\
        },\
        {\
          "example": {\
            "body_text": [\
              [\
                "FALL25"\
              ]\
            ]\
          },\
          "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
          "type": "BODY"\
        },\
        {\
          "text": "Not interested in any of our sales? Tap Stop Promotions",\
          "type": "FOOTER"\
        },\
        {\
          "buttons": [\
            {\
              "text": "Stop promotions",\
              "type": "QUICK_REPLY"\
            }\
          ],\
          "type": "BUTTONS"\
        }\
      ],
      "id": "920070352646140",
      "language": "en_US",
      "name": "2023_april_promo",
      "status": "APPROVED"
    }
  }
}
```

* * *

## POST /{Version}/{TEMPLATE\_ID}

Guide: [Message Templates](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/overview)

Guide: [How To Monitor Quality Signals](https://developers.facebook.com/docs/whatsapp/guides/how-to-monitor-quality-signals)

Endpoint reference: [WhatsApp Message Template](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-hsm/)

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
      "format": "TEXT",\
      "text": "Fall Sale",\
      "type": "HEADER"\
    },\
    {\
      "example": {\
        "body_text": [\
          [\
            "FALL25"\
          ]\
        ]\
      },\
      "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
      "type": "BODY"\
    },\
    {\
      "text": "Not interested in any of our sales? Tap Stop Promotions",\
      "type": "FOOTER"\
    },\
    {\
      "buttons": [\
        {\
          "text": "Stop promotions",\
          "type": "QUICK_REPLY"\
        }\
      ],\
      "type": "BUTTONS"\
    }\
  ],
  "language": "en_US",
  "name": "2023_april_promo"
}'
```

Select status code

200

* * *

```
{
  "Example response": {
    "value": {
      "success": true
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

TEMPLATE\_IDstring·required

Request BodyOptional

* * *

Content Type: application/json

Schema: object

Show child attributes

* * *

categorystring

* * *

componentsarray of object

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

buttonsarray of object

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

textstring

* * *

typestring

* * *

exampleobject

Show child attributes

* * *

body\_textarray of array of string

Show child attributes

* * *

body\_text\[\]array of string

Show child attributes

* * *

body\_text\[\]\[\]string

* * *

formatstring

* * *

textstring

* * *

typestring

* * *

languagestring

* * *

namestring

Responses

* * *

200

Example response

Content Type: application/json

Schema: object

Show child attributes

* * *

successboolean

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
      "format": "TEXT",\
      "text": "Fall Sale",\
      "type": "HEADER"\
    },\
    {\
      "example": {\
        "body_text": [\
          [\
            "FALL25"\
          ]\
        ]\
      },\
      "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
      "type": "BODY"\
    },\
    {\
      "text": "Not interested in any of our sales? Tap Stop Promotions",\
      "type": "FOOTER"\
    },\
    {\
      "buttons": [\
        {\
          "text": "Stop promotions",\
          "type": "QUICK_REPLY"\
        }\
      ],\
      "type": "BUTTONS"\
    }\
  ],
  "language": "en_US",
  "name": "2023_april_promo"
}'
```

Select status code

200

* * *

```
{
  "Example response": {
    "value": {
      "success": true
    }
  }
}
```

* * *

## GET /{Version}/{WABA-ID}/message\_templates

Guide: [Message Templates](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/overview)

Guide: [How To Monitor Quality Signals](https://developers.facebook.com/docs/whatsapp/guides/how-to-monitor-quality-signals)

Endpoint reference: [WhatsApp Business Account > Message Templates](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/message_templates/)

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

200

* * *

```
{
  "Example response": {
    "value": {
      "data": [\
        {\
          "category": "MARKETING",\
          "components": [\
            {\
              "format": "TEXT",\
              "text": "Hello World",\
              "type": "HEADER"\
            },\
            {\
              "text": "Welcome and congratulations!! This message demonstrates your ability to send a message notification from WhatsApp Business Platform’s Cloud API. Thank you for taking the time to test with us.",\
              "type": "BODY"\
            },\
            {\
              "text": "WhatsApp Business API Team",\
              "type": "FOOTER"\
            }\
          ],\
          "id": "1192339204654487",\
          "language": "en_US",\
          "name": "hello_world",\
          "previous_category": "ACCOUNT_UPDATE",\
          "status": "APPROVED"\
        },\
        {\
          "category": "MARKETING",\
          "components": [\
            {\
              "format": "TEXT",\
              "text": "Fall Sale",\
              "type": "HEADER"\
            },\
            {\
              "example": {\
                "body_text": [\
                  [\
                    "FALL25"\
                  ]\
                ]\
              },\
              "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
              "type": "BODY"\
            },\
            {\
              "text": "Not interested in any of our sales? Tap Stop Promotions",\
              "type": "FOOTER"\
            },\
            {\
              "buttons": [\
                {\
                  "text": "Stop promotions",\
                  "type": "QUICK_REPLY"\
                }\
              ],\
              "type": "BUTTONS"\
            }\
          ],\
          "id": "920070352646140",\
          "language": "en_US",\
          "name": "2023_april_promo",\
          "status": "APPROVED"\
        }\
      ],
      "paging": {
        "cursors": {
          "after": "MjQZD",
          "before": "MAZDZD"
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

WABA-IDstring·required

Query Parameters

* * *

namestring

Responses

* * *

200

Example response / Example response

Content Type: application/json

Schema: object

Show child attributes

* * *

dataarray of object

Show child attributes

* * *

data\[\]object

Show child attributes

* * *

categorystring

* * *

componentsarray of object

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

buttonsarray of object

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

textstring

* * *

typestring

* * *

exampleobject

Show child attributes

* * *

body\_textarray of array of string

Show child attributes

* * *

body\_text\[\]array of string

Show child attributes

* * *

body\_text\[\]\[\]string

* * *

formatstring

* * *

textstring

* * *

typestring

* * *

idstring

* * *

languagestring

* * *

namestring

* * *

statusstring

* * *

pagingobject

Show child attributes

* * *

cursorsobject

Show child attributes

* * *

afterstring

* * *

beforestring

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

200

* * *

```
{
  "Example response": {
    "value": {
      "data": [\
        {\
          "category": "MARKETING",\
          "components": [\
            {\
              "format": "TEXT",\
              "text": "Hello World",\
              "type": "HEADER"\
            },\
            {\
              "text": "Welcome and congratulations!! This message demonstrates your ability to send a message notification from WhatsApp Business Platform’s Cloud API. Thank you for taking the time to test with us.",\
              "type": "BODY"\
            },\
            {\
              "text": "WhatsApp Business API Team",\
              "type": "FOOTER"\
            }\
          ],\
          "id": "1192339204654487",\
          "language": "en_US",\
          "name": "hello_world",\
          "previous_category": "ACCOUNT_UPDATE",\
          "status": "APPROVED"\
        },\
        {\
          "category": "MARKETING",\
          "components": [\
            {\
              "format": "TEXT",\
              "text": "Fall Sale",\
              "type": "HEADER"\
            },\
            {\
              "example": {\
                "body_text": [\
                  [\
                    "FALL25"\
                  ]\
                ]\
              },\
              "text": "Hi {{1}}, our Fall Sale is on! Use promo code {{2}} Get an extra 25% off every order above $350!",\
              "type": "BODY"\
            },\
            {\
              "text": "Not interested in any of our sales? Tap Stop Promotions",\
              "type": "FOOTER"\
            },\
            {\
              "buttons": [\
                {\
                  "text": "Stop promotions",\
                  "type": "QUICK_REPLY"\
                }\
              ],\
              "type": "BUTTONS"\
            }\
          ],\
          "id": "920070352646140",\
          "language": "en_US",\
          "name": "2023_april_promo",\
          "status": "APPROVED"\
        }\
      ],
      "paging": {
        "cursors": {
          "after": "MjQZD",
          "before": "MAZDZD"
        }
      }
    }
  }
}
```

* * *

## POST /{Version}/{WABA-ID}/message\_templates

Guide: [Authentication Templates with OTP Buttons](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/authentication-templates/authentication-templates)

Guide: [Message Templates](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/overview)

Guide: [How To Monitor Quality Signals](https://developers.facebook.com/docs/whatsapp/guides/how-to-monitor-quality-signals)

Endpoint reference: [WhatsApp Business Account > Message Templates](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/message_templates/)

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
  "category": "MARKETING",
  "components": [\
    {\
      "text": "Check out this new offer",\
      "type": "body"\
    },\
    {\
      "buttons": [\
        {\
          "flow_action": "navigate",\
          "flow_json": "{\"version\":\"5.0\",\"screens\":[{\"id\":\"WELCOME_SCREEN\",\"layout\":{\"type\":\"SingleColumnLayout\",\"children\":[{\"type\":\"TextHeading\",\"text\":\"Hello World\"},{\"type\":\"Footer\",\"label\":\"Complete\",\"on-click-action\":{\"name\":\"complete\",\"payload\":{}}}]},\"title\":\"Welcome\",\"terminal\":true,\"success\":true,\"data\":{}}]}",\
          "navigate_screen": "WELCOME_SCREEN",\
          "text": "Check out this offer!",\
          "type": "FLOW"\
        }\
      ],\
      "type": "BUTTONS"\
    }\
  ],
  "language": "en_US",
  "name": "<TEMPLATE_NAME>"
}'
```

Select status code

200

* * *

```
{
  "Create Flow Template Message by Flow JSON": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Create Flow Template Message by ID": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Create Flow Template Message by Name": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Example response": {
    "value": {
      "category": "UTILITY",
      "id": "1689556908129832",
      "status": "PENDING"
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

WABA-IDstring·required

Request BodyOptional

* * *

Content Type: application/json

Schema: object

Show child attributes

* * *

categorystring

* * *

componentsarray of object

Show child attributes

* * *

components\[\]object

Show child attributes

* * *

buttonsarray of object

Show child attributes

* * *

buttons\[\]object

Show child attributes

* * *

flow\_actionstring

* * *

flow\_idstring

* * *

navigate\_screenstring

* * *

textstring

* * *

typestring

* * *

textstring

* * *

typestring

* * *

languagestring

* * *

namestring

Responses

* * *

200

Example response / Example response / Example response / Example response / Example response / Example response / Example response / Example response / Create Flow Template Message by Name / Create Flow Template Message by Flow JSON / Create Flow Template Message by ID

Content Type: application/json

Schema: object

Show child attributes

* * *

categorystring

* * *

idstring

* * *

statusstring

Select language

cURLJavaScriptPython

* * *

```
curl --request POST \
  --url 'https://graph.facebook.com/{Version}/{WABA-ID}/message_templates' \
  --header 'Authorization: Bearer <Token>' \
  --header 'Content-Type: application/json' \
  --data '{
  "category": "MARKETING",
  "components": [\
    {\
      "text": "Check out this new offer",\
      "type": "body"\
    },\
    {\
      "buttons": [\
        {\
          "flow_action": "navigate",\
          "flow_json": "{\"version\":\"5.0\",\"screens\":[{\"id\":\"WELCOME_SCREEN\",\"layout\":{\"type\":\"SingleColumnLayout\",\"children\":[{\"type\":\"TextHeading\",\"text\":\"Hello World\"},{\"type\":\"Footer\",\"label\":\"Complete\",\"on-click-action\":{\"name\":\"complete\",\"payload\":{}}}]},\"title\":\"Welcome\",\"terminal\":true,\"success\":true,\"data\":{}}]}",\
          "navigate_screen": "WELCOME_SCREEN",\
          "text": "Check out this offer!",\
          "type": "FLOW"\
        }\
      ],\
      "type": "BUTTONS"\
    }\
  ],
  "language": "en_US",
  "name": "<TEMPLATE_NAME>"
}'
```

Select status code

200

* * *

```
{
  "Create Flow Template Message by Flow JSON": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Create Flow Template Message by ID": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Create Flow Template Message by Name": {
    "value": {
      "category": "MARKETING",
      "id": "template-1",
      "status": "PENDING"
    }
  },
  "Example response": {
    "value": {
      "category": "UTILITY",
      "id": "1689556908129832",
      "status": "PENDING"
    }
  }
}
```

* * *

## DELETE /{Version}/{WABA-ID}/message\_templates

Guide: [Message Templates](https://developers.facebook.com/docs/business-messaging/whatsapp/templates/overview)

Guide: [How To Monitor Quality Signals](https://developers.facebook.com/docs/whatsapp/guides/how-to-monitor-quality-signals)

Endpoint reference: [WhatsApp Business Account > Message Templates](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-account/message_templates/)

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

200

* * *

```
{
  "Example response": {
    "value": {
      "success": true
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

WABA-IDstring·required

Query Parameters

* * *

namestring

hsm\_idstring

Template ID

Responses

* * *

200

Example response / Example response

Content Type: application/json

Schema: object

Show child attributes

* * *

successboolean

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

200

* * *

```
{
  "Example response": {
    "value": {
      "success": true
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