<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/partner_solutions -->
WhatsApp Business Platform

Was this helpful?

# partner\_solutions webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/partner_solutions.md)

This reference describes trigger events and payload contents for the Messaging account **partner\_solutions** webhook.

The **partner\_solutions webhook** describes changes to the status of a [Multi-Partner Solution](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/multi-partner-solutions).

## Triggers

- A multi-partner solution is saved as a draft (solution\_status: `DRAFT`).
- A multi-partner solution request is sent to a partner (solution\_status: `INITIATED`).
- A multi-partner solution partner accepts a solution request (solution\_status: `ACTIVE`).
- A multi-partner solution partner rejects a solution request (solution\_status: `REJECTED`).
- A multi-partner solution partner requests deactivation of a solution.
- A multi-partner solution is deactivated (solution\_status: `DEACTIVATED`).

## Syntax

```
{
  "entry": [\
    {\
      "changes": [\
        {\
          "field": "partner_solutions",\
          "value": {\
            "event": "<EVENT>",\
            "solution_id": "<SOLUTION_ID>",\
            "solution_status": "<SOLUTION_STATUS>"\
          }\
        }\
      ],\
      "id": "<BUSINESS_PORTFOLIO_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<BUSINESS_PORTFOLIO_ID>`<br>_String_ | Business portfolio ID. | `506914307656634` |
| `<EVENT>`<br>_String_ | Change event. Values can be:<br>`SOLUTION_CREATED` \- Indicates a new solution was saved as a draft or sent as a request to a partner.<br>`SOLUTION_UPDATED` \- Indicates an existing solution has been updated. | `SOLUTION_CREATED` |
| `<SOLUTION_ID>`<br>_String_ | Solution ID. | `774485461512159` |
| `<SOLUTION_STATUS>`<br>_String_ | Solution status. Values can be:<br>`ACTIVE` \- The solution partner accepted the solution request and the solution can now be used.<br>`DEACTIVATED` \- The solution is deactivated.<br>`DRAFT` \- The solution is drafted but an invitation request has not been sent to a partner.<br>`INITIATED` \- The solution is created and the invitation request sent, but it has not been accepted or rejected yet.<br>`PENDING_DEACTIVATION` \- The solution owner requested deactivation of the solution but the solution partner has yet to accept or decline the deactivation request.<br>`REJECTED` \- The solution partner has rejected the solution request. | `INITIATED` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |

## Example

```
{
  "entry": [\
    {\
      "changes": [\
        {\
          "field": "partner_solutions",\
          "value": {\
            "event": "SOLUTION_CREATED",\
            "solution_id": "774485461512159",\
            "solution_status": "INITIATED"\
          }\
        }\
      ],\
      "id": "506914307656634",\
      "time": 1739321024\
    }\
  ],
  "object": "whatsapp_business_account"
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *