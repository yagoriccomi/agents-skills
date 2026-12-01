<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi -->
WhatsApp Flows

Was this helpful?

# Flows API

Updated: Jun 16, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi.md)

The Flows API is a [Graph API](https://developers.facebook.com/docs/graph-api) that enables you to perform a variety of operations with Flows.

## Postman collection

You can use the [Flows API postman collection⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.postman.com%2Fmeta%2Fworkspace%2Fwhatsapp-business-platform%2Fdocumentation%2F24926895-7bf51205-92ed-49d1-af4a-0130cf84b6f6&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ) to make API requests and generate code in different languages.

## Troubleshooting

See the [troubleshooting](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#troubleshooting) section for help with debugging API issues.

## Variables required for API calls

The following variables are required in these API calls.

| Key | Value |
| --- | --- |
| BASE-URL | Base URL for Facebook Graph API<br>Example: https://graph.facebook.com/v18.0 |
| ACCESS-TOKEN | User access token for authentication. This can be retrieved by copying the _Temporary access token_ from your app which expires in 24 hours.<br>Alternatively, you can generate a [System User Access Token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens). |
| WABA-ID | This can be retrieved by copying the _WhatsApp Business account ID_ from your app. |
| FLOW-ID | ID of a Flow returned after calling [Create a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi#create). |

## API requests

### Creating a Flow

New Flows are by default created in `DRAFT` status and you can make changes to the Flow by uploading a JSON file.

You can create a new published Flow in a single request by specifying the `flow_json` and `publish` parameters.

**Sample Request**

```
curl -X POST '{BASE-URL}/{WABA-ID}/flows' \
--header 'Authorization: Bearer {ACCESS-TOKEN}' \
--header "Content-Type: application/json" \
--data '{
  "name": "My first flow",
  "categories": [ "OTHER" ],
  "flow_json" : "{\"version\":\"5.0\",\"screens\":[{\"id\":\"WELCOME_SCREEN\",\"layout\":{\"type\":\"SingleColumnLayout\",\"children\":[{\"type\":\"TextHeading\",\"text\":\"Hello World\"},{\"type\":\"Footer\",\"label\":\"Complete\",\"on-click-action\":{\"name\":\"complete\",\"payload\":{}}}]},\"title\":\"Welcome\",\"terminal\":true,\"success\":true,\"data\":{}}]}",
  "publish" : true
}'
```

| Parameter | Description | Optional |
| --- | --- | --- |
| `name` _string_ | Flow name |  |
| `categories` _array_ | A list of Flow categories. Multiple values are possible, but at least one is required. Choose the values which represent your business use case. The list of values:<br>- `SIGN_UP`<br>- `SIGN_IN`<br>- `APPOINTMENT_BOOKING`<br>- `LEAD_GENERATION`<br>- `CONTACT_US`<br>- `CUSTOMER_SUPPORT`<br>- `SURVEY`<br>- `OTHER` |  |
| `flow_json` _string_ | Flow’s JSON encoded as string. | ✓ |
| `publish` _boolean_ | Indicates whether Flow should also get published. Only works if `flow_json` is also provided with valid Flow JSON. | ✓ |
| `clone_flow_id` _string_ | ID of source Flow to clone. You must have permission to access the specified Flow. | ✓ |
| `endpoint_uri` _string_ | The URL of the WA Flow Endpoint. Starting from Flow JSON version 3.0 this property should be specified only via API. Do not provide this field if you are cloning a Flow with Flow JSON version below 3.0. | ✓ |

**Sample Response**

```
{
   "id": "<Flow-ID>",
   "success": true,
   "validation_errors": [\
    {\
      "error": "INVALID_PROPERTY_VALUE" ,\
      "error_type": "FLOW_JSON_ERROR",\
      "message": "Invalid value found for property 'type'.",\
      "line_start": 10,\
      "line_end": 10,\
      "column_start": 21,\
      "column_end": 34,\
      "pointers": [\
       {\
         "line_start": 10,\
         "line_end": 10,\
         "column_start": 21,\
         "column_end": 34,\
         "path": "screens [0]. layout.children [0].type"\
       }\
      ]\
    }\
  ]
}
```

### Updating Flow’s metadata

After you have created your Flow, you can update the name or categories using the update request.

**Sample Request**

```
curl -X POST '{BASE-URL}/{FLOW-ID}' \
--header 'Authorization: Bearer {ACCESS-TOKEN}' \
--header "Content-Type: application/json" \
--data '{
  "name": "New flow name"
}'
```

| Parameter | Description | Optional |
| --- | --- | --- |
| `name` _string_ | Flow name | ✓ |
| `categories` _array_ | A list of Flow categories. Missing value will keep existing categories. If provided, one value is required. | ✓ |
| `endpoint_uri` _string_ | The URL of the WA Flow Endpoint. Starting from Flow JSON version 3.0 this property should be specified via API or via the Builder UI. Do not provide this field if you are updating a Flow with Flow JSON version below 3.0. | ✓ |
| `application_id` _string_ | The ID of the Meta application which will be connected to the Flow. All the flows with endpoints need to have an Application connected to them. | ✓ |

**Sample Response**

```
{
  "success": true
}
```

### Updating a Flow’s Flow JSON

To update Flow JSON for a specified Flow, use this request. Note that the file must be attached as form-data.

**Sample Request**

```
curl -X POST '{BASE-URL}/{FLOW_ID}/assets' \
--header 'Authorization: Bearer {ACCESS-TOKEN}' \
--form 'file=@"/path/to/file";type=application/json' \
--form 'name="flow.json"' \
--form 'asset_type="FLOW_JSON"' # file must be attached as form-data
```

| Parameter | Description | Optional |
| --- | --- | --- |
| `name` _string_ | Flow asset name. The value must be `flow.json` |  |
| `asset_type` _string_ | Asset type. The value must be `FLOW_JSON` |  |
| `file` _json_ | File with the JSON content. The size is limited to 10 MB |  |

**Sample Response**

Every update request will return validation errors in the Flow JSON, if any.

```
{
  "success": true,
  "validation_errors": [\
    {\
      "error": "INVALID_PROPERTY_VALUE" ,\
      "error_type": "FLOW_JSON_ERROR",\
      "message": "Invalid value found for property 'type'.",\
      "line_start": 10,\
      "line_end": 10,\
      "column_start": 21,\
      "column_end": 34,\
      "pointers": [\
       {\
         "line_start": 10,\
         "line_end": 10,\
         "column_start": 21,\
         "column_end": 34,\
         "path": "screens [0]. layout.children [0].type"\
       }\
      ]\
    }\
  ]
}
```

### Visualizing and interacting with your Flow using the Web Preview

In order to visualize the Flows created, you can generate a web preview URL with this request. The preview URL is public and can be shared with different stakeholders to visualize the Flow. You can also interact with it in a similar way users will interact on their phones adding the URL parameters described in the table below.

The final screens will render slightly differently for the end user. Always test on a mobile device before publishing a Flow.

**Sample Request**

```
curl '{BASE-URL}/{FLOW-ID}?fields=preview.invalidate(false)' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
  "preview": {
    "preview_url": "https://business.facebook.com/wa/manage/flows/550.../preview/?token=b9d6....",
    "expires_at": "2023-05-21T11:18:09+0000"
  },
  "id": "flow-1"
}
```

The `preview_url` can also be embedded as an iframe into an existing website using the following code (replace url with the one returned by the API):

```
<iframe src="https://business.facebook.com/wa/manage/flows/550.../preview/?token=b9d6...." width="430" height="800" ></iframe>
```

| Field | Description |
| --- | --- |
| preview\_url | Link for the preview page. This link does not require login and can be shared with stakeholders, but the link will expire in 30 days, or if you call the API with `invalidate=true` which will generate a new link. |
| expires\_at | Time when the link will expire and you need to call the API again to get a new link (30 days from link creation). |

The following parameters can be added to the generated URL to configure the interactive Web Preview:

| URL Parameter | Description |
| --- | --- |
| interactive<br>_boolean_ | If `true`, the preview will run in interactive mode.<br>Defaults to `false`. |
| flow\_token<br>_string_ | The `flow_token` will be sent as part of each request.<br>You should always verify that token on your server to block any other unexpected requests.<br>Required for Flows with endpoint.<br>See [Sending a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow). |
| flow\_action<br>_navigate \| data\_exchange_ | First action when Flow starts. `data_exchange` if it will make a request to the endpoint, or `navigate` if it won’t (this will also require `flow_action_payload` to be provided).<br>See [Sending a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow). |
| flow\_action\_payload<br>_string_ | Initial screen data in JSON format, escaped using [encodeURIComponent⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdeveloper.mozilla.org%2Fen-US%2Fdocs%2FWeb%2FJavaScript%2FReference%2FGlobal_Objects%2FencodeURIComponent&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ).<br>Required if `flow_action` is `navigate`. Should be omitted otherwise.<br>See [Sending a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow). |
| phone\_number<br>_string_ | Phone number that will be used to send the Flow, from which the public key will be used to encrypt the request payload.<br>Required for Flows with endpoint.<br>See [Sending a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow). |
| debug<br>_string_ | Show actions in a separate panel while interacting with the preview.<br>It will be ignored if `interactive` is not `true`. |

**Sample URL**

```
https://business.facebook.com/wa/manage/flows/550.../preview/?token=b9d6...&interactive=true&flow_action=navigate&flow_action_payload=%7B%22screen%22%3A%22FIRST_SCREEN%22%2C%22data%22%3A%7B%22screen_heading%22%3A%22hello%20world%22%7D%7D&debug=true
```

### Deleting a Flow

While a Flow is in `DRAFT` status, it can be deleted. Use this request for that purpose.

**Sample Request**

```
curl -X DELETE '{BASE-URL}/{FLOW-ID}' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
  "success": true
}
```

### Retrieving a List of Flows

To retrieve a list of Flows under a Messaging account, use the following request.

**Sample Request**

```
curl '{BASE-URL}/{WABA-ID}/flows' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
    "data": [\
    {\
        "id": "flow-1",\
        "name": "flow 1",\
        "status": "DRAFT",\
        "categories": [ "CONTACT_US" ],\
        "validation_errors": []\
    },\
    {\
        "id": "flow-2",\
        "name": "flow 2",\
        "status": "PUBLISHED",\
        "categories": [ "SURVEY" ],\
        "validation_errors": []\
    },\
    {\
        "id": "flow-3",\
        "name": "flow 3",\
        "status": "DRAFT",\
        "categories": [ "LEAD_GENERATION" ],\
        "validation_errors": []\
    }\
    ],
    "paging": {
        "cursors": {
            "before": "QVFI...",
            "after": "QVFI..."
        }
    }
}
```

### Retrieving Flow details

This request will return a single Flow’s details. By default it will return the fields `id`,`name`, `status`, `categories`, `validation_errors`. You can request other fields by using the `fields` param in the request. The request example below includes all possible fields.

**Sample Request**

```
curl '{BASE-URL}/{FLOW-ID}?fields=id,name,categories,preview,status,validation_errors,json_version,data_api_version,endpoint_uri,whatsapp_business_account,application,health_status' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

To check that a flow can be used with a specific phone number, you can use the optional `health_status.phone_number(PHONE_NUMBER_ID)` parameter.

**Sample Response**

```
{
  "id": "<Flow-ID>",
  "name": "<Flow-Name>",
  "status": "DRAFT",
  "categories": [ "LEAD_GENERATION" ],
  "validation_errors": [],
  "json_version": "3.0",
  "data_api_version": "3.0",
  "endpoint_uri": "https://example.com",
  "preview": {
    "preview_url": "https://business.facebook.com/wa/manage/flows/55000..../preview/?token=b9d6.....",
    "expires_at": "2023-05-21T11:18:09+0000"
  },
  "whatsapp_business_account": {
    ...
  },
  "application": {
    ...
  },
  "health_status": {
    "can_send_message": "BLOCKED",
    "entities": [\
      {\
        "entity_type": "FLOW",\
        "id": "<Flow-ID>",\
        "can_send_message": "BLOCKED",\
        "errors": [\
          {\
            "error_code": 131000,\
            "error_description": "endpoint_uri: You need to set the endpoint URI before you can send or publish a flow.",\
            "possible_solution": "/documentation/business-messaging/whatsapp/flows/guides/flowjson#top-level-flow-json-properties"\
          },\
          {\
            "error_code": 131000,\
            "error_description": "app_check: You need to connect a Meta app to the flow before you can send or publish it.",\
            "possible_solution": "/docs/development/create-an-app"\
          }\
        ]\
      },\
      {\
        "entity_type": "WABA",\
        "id": "<WABA-ID>",\
        "can_send_message": "AVAILABLE"\
      },\
      {\
        "entity_type": "BUSINESS",\
        "id": "<Business-ID>",\
        "can_send_message": "AVAILABLE"\
      },\
      {\
        "entity_type": "APP",\
        "id": "<App-ID>",\
        "can_send_message": "LIMITED",\
        "additional_info": [\
          "Your app is not subscribed to the message webhook. This means you will not receive any messages sent to your phone number."\
        ]\
      }\
    ]
  }
}
```

| Field | Description | Returned by default |
| --- | --- | --- |
| `id` _string_ | The unique ID of the Flow. | ✓ |
| `name` _string_ | The user-defined name of the Flow which is not visible to users. | ✓ |
| `status` _string_ | `DRAFT`: This is the initial status. The Flow is still under development. The Flow can only be sent with `"mode": "draft"` for testing.<br>`PUBLISHED`: You have marked the Flow as published so now it can be sent to customers. This Flow cannot be deleted or updated afterwards.<br>`DEPRECATED`: You have marked the Flow as deprecated (since it cannot be deleted after publishing). This prevents sending and opening the Flow, to allow you to retire your endpoint. Deprecated Flows cannot be deleted or restored to a previous state.<br>`BLOCKED`: Monitoring detected that the endpoint is unhealthy and set the status to Blocked. The Flow cannot be sent or opened in this state; you need to fix the endpoint to get it back to Published state (more details in [Flows Health and Monitoring](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring)).<br>`THROTTLED`: Monitoring detected that the endpoint is unhealthy and set the status to Throttled. Flows with throttled status can be opened, however only 10 messages of the Flow could be sent per hour. You need to fix the endpoint to get it back to the `PUBLISHED` state (more details in [Flows Health and Monitoring](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring)). | ✓ |
| `categories` _array_ | A list of flow categories. | ✓ |
| `validation_errors` _array_ | A list of errors in the Flow.<br>**All errors must be fixed before the Flow can be published.** | ✓ |
| `json_version` _string_ | The version you specified in the Flow JSON asset uploaded. |  |
| `data_api_version` _string_ | The version of the Data API you specified in the Flow JSON asset uploaded. Only for Flows with an Endpoint. |  |
| `data_channel_uri` _string_ | **\[DEPRECATED in API v19.0 \] Use `endpoint_uri` field instead.**<br>The URL of the WA Flow Endpoint you specified via API or in the Builder UI. |  |
| `endpoint_uri` _string_ | The URL of the WA Flow Endpoint you specified via API or in the Builder UI. |  |
| `preview` _object_ | The URL to the web preview page to visualize the flow and its expiry time. |  |
| `whatsapp_business_account` _object_ | The Messaging account which owns the Flow. |  |
| `application` _object_ | The Facebook developer application used to create the Flow initially. |  |
| `health_status` _object_ | A summary of the Flows health status.<br>When you attempt to send a Flow, multiple nodes are involved, including the app, the business portfolio that owns or has claimed it, a WABA and Flow.<br>Each of these nodes can have one of the following health statuses assigned to the `can_send_message` property:<br>- `AVAILABLE`: Indicates that the node meets all requirements.<br>- `LIMITED`: Indicates that the node meets requirements, but has some limitations. If a given node has this value, [additional info](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/health-status#additional-info-property) will be included.<br>- `BLOCKED`: Indicates that the node does not meet one or more messaging requirements. If a given node has this value, the [errors property](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/health-status#errors-property) will be included which describes the error and a possible solution.<br>**Flow node**<br>The Flow node will have the `can_send_message` property set to:<br>- `LIMITED`: If published Flow is in [`THROTTLED` state](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring).<br>- `BLOCKED`:<br>  <br>  - If unpublished Flow has one of the [publishing checks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring#publishing-checks) failing.<br>  - If published Flow is in `BLOCKED` or `DEPRECATED` [state](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring).<br>For more details about other nodes and rest of the properties see [Messaging Health Status page](https://developers.facebook.com/documentation/business-messaging/whatsapp/support/health-status#messaging-health-status-2). |  |

### Retrieving a Flow’s list of assets

Returns all assets attached to a specified Flow.

**Sample Request**

```
curl '{BASE-URL}/{FLOW-ID}/assets' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
  "data": [\
    {\
      "name": "flow.json",\
      "asset_type": "FLOW_JSON",\
      "download_url": "https://scontent.xx.fbcdn.net/m1/v/t0.57323-24/An_Hq0jnfJ..."\
    }\
  ],
  "paging": {
    "cursors": {
      "before": "QVFIU...",
      "after": "QVFIU..."
    }
  }
}
```

### Publishing a Flow

This request updates the status of the Flow to “PUBLISHED”. You can either edit this flow in the future and turn it back to the “DRAFT” state, or create a new flow by specifying the existing Flow ID as the `clone_flow_id` parameter. For more details, visit the [Lifecycle of a Flow](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/lifecycle) page.

You can publish your Flow once you have ensured that:

- Your business is [verified](https://developers.facebook.com/docs/development/release/business-verification) and maintains a [high message quality](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-quality).

- All validation errors and [publishing checks](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/healthmonitoring#publishing-checks) have been resolved.
- The Flow meets the [design principles](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices) of WhatsApp Flows
- The Flow complies with [WhatsApp Terms of Service⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fterms-of-service%2F%3Flang%3Den&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ), the [WhatsApp Business Messaging Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F933578044281252&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ) and, if applicable, the [WhatsApp Commerce Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fcommerce-policy%2F%3Flang%3Den&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ)

**Sample Request**

```
curl -X POST '{BASE-URL}/{FLOW-ID}/publish' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
  "success": true
}
```

### Deprecating a Flow

Once a Flow is published, it cannot be modified or deleted, but can be marked as deprecated.

**Sample Request**

```
curl -X POST '{BASE-URL}/{FLOW-ID}/deprecate' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Sample Response**

```
{
  "success": true
}
```

### Migrate Flows

Migrate Flows from one WhatsApp Business account (WABA) to another. Migration doesn’t move the source Flows, it creates copies of them with the same names in the destination WABA.

**Notes:**

- You can specify specific Flow names to migrate, or choose to migrate all Flows in source WABA.
- Flows can only be migrated between WABAs owned by the same Meta business.
- If a Flow exists with the same name in the destination WABA, it will be skipped and the API will return an error message for that Flow. Other Flows in the same request will be copied.
- The migrated Flow will be published if the original Flow is published, otherwise it will be in draft state.
- New Flows under destination WABA will have new Flow IDs.

#### Request syntax

```
curl -X POST '{BASE-URL}/<DESTINATION_WABA_ID>/migrate_flows?source_waba_id=<SOURCE_WABA_ID>
&source_flow_names=<SOURCE_FLOW_NAMES>' \
--header 'Authorization: Bearer {ACCESS-TOKEN}'
```

**Parameters**

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<DESTINATION_WABA_ID>` _WhatsApp Business Account ID_ | **Required.**<br>Destination WhatsApp Business account ID. | `104996122399160` |
| `<SOURCE_WABA_ID>` _WhatsApp Business Account ID_ | **Required.**<br>Source WhatsApp Business account ID. | `102290129340398` |
| `<SOURCE_FLOW_NAMES>`<br>_Array_ | **Optional.**<br>List of specific Flow names to migrate. If not specified, it will migrate all flows in source WABA. Only 100 Flows can be migrated in a request. | \[ “appointment-booking”, “lead-gen” \] |

#### Response

```
{
  "migrated_flows": [\
    {\
      "source_name": "appointment-booking",\
      "source_id": "1234",\
      "migrated_id": "5678"\
    }\
  ],
  "failed_flows": [\
    {\
      "source_name": "lead-gen",\
      "error_code": "4233041",\
      "error_message": "Flows Migration Error: Flow with the same name exists in destination WABA."\
    }\
  ]
}
```

## Troubleshooting

| Issue | Potential cause | Steps to resolve |
| --- | --- | --- |
| Received a permission error while calling the API | Insufficient Permissions | You can check your permissions with the following link (replace Messaging account ID and Business ID with your values)<br>https://business.facebook.com/settings/whatsapp-business-accounts/{waba-id}?business\_id={business-id}<br>To use Flows API you need **Message templates (view and manage)** and **Phone Numbers (view and manage)** permissions. |
|  | Incorrect Access Token | Use the Access Token Debugger tool to verify your token permissions<br>[https://developers.facebook.com/tools/debug/accesstoken](https://developers.facebook.com/tools/debug/accesstoken)<br>In _Scopes_ field, you should have **whatsapp\_business\_management, whatsapp\_business\_messaging**. And under _Granular Scopes_ section you should see your Messaging account ID under both **whatsapp\_business\_management** and **whatsapp\_business\_messaging**<br>After you verify access token, please try to make basic request with the token, like `GET /waba-id` or `GET /flow-id`. |
|  | Invalid request syntax | Use the [Postman Collection⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.postman.com%2Fmeta%2Fworkspace%2Fwhatsapp-business-platform%2Fdocumentation%2F24926895-7bf51205-92ed-49d1-af4a-0130cf84b6f6&h=AUClcRpf6ggw0yTB9EBWZjjKBJj3A0gj6m9C9TJ3LtdVVthnvOsm9Fnz63HdMLECRXMIhC-9zUmTwT0LnPVYTxeBEWNp7nWJ8X4_jhCIIQAXsD1dAgq2NxBz6ZeyhCdX5bjeFKjiHO_0tQ) to make the same request. |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *