<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/track-landing-page-views -->
WhatsApp Business Platform

Was this helpful?

# Tracking landing page view events

Updated: Sep 23, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/track-landing-page-views.md)

_Available using Marketing Messages API for WhatsApp (MM API for WhatsApp) and Ads Manager only_

Meta delivers a webhook payload when a WhatsApp user taps a link in your marketing message and the landing page opens in the In-App Browser. You can subscribe to this webhook to measure how many WhatsApp users reached your landing page, not just how many tapped the link.

A landing page view corresponds to a [click event](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/track-click-events) with the same `tracking_token`. Meta does not guarantee which of the two events arrives first, and a landing page view can arrive without a matching click event, so do not require the click event to have arrived first.

Both correlation keys can be absent. When `tracking_token` is missing, use `click_id`, which identifies the click that opened the In-App Browser and appears on both payloads. When neither key is present, the landing page view cannot be correlated to a click event.

## Limitations

- This feature is currently in limited availability
- Landing page view events are only available for tracking links created in the last 7 days

## Webhooks

To receive this webhook, subscribe to the `whatsapp_business_account` webhook topic. Meta delivers the webhook payload on the `messages` field, as shown in the following example. If you already receive click events, you do not need to add a subscription.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "<BUSINESS_DISPLAY_PHONE_NUMBER>",\
              "phone_number_id": "<BUSINESS_PHONE_NUMBER_ID>"\
            },\
            "user_actions": [\
              {\
                "action_type": "landing_page_view",\
                "timestamp": "<UNIX_TIMESTAMP_SECONDS>",\
                "marketing_messages_link_click_data": {\
                  "tracking_token": "<TRACKING_TOKEN>",\
                  "click_id": "<CLICK_ID>"\
                }\
              }\
            ]\
          },\
          "field": "messages"\
        }\
      ]\
    }\
  ]
}
```

| Field Name | Field Type | Field Description |
| --- | --- | --- |
| `action_type` | **Required**<br>String | Name of the action. Set to `landing_page_view`. |
| `timestamp` | **Required**<br>String | Unix timestamp, in seconds, of when Meta recorded the landing page view. |
| `marketing_messages_link_click_data.tracking_token` | **Optional**<br>String | Internal Meta token for processing and tracking. Use it to match the landing page view to the click event for the same marketing message. This key is omitted when a token is not available. |
| `marketing_messages_link_click_data.click_id` | **Optional**<br>String | The unique identifier for the click that opened the In-App Browser. This key is omitted when a click identifier is not available, so check whether the key is present rather than checking for a `null` value. |

### Payload container name

Landing page view data arrives in the `marketing_messages_link_click_data` object, the same container used by click events. This object holds the payload for every user action on a marketing message. The name reflects its original click-only use. Use `action_type` to determine which action a payload describes.

The `click_component` and `product_id` fields apply to click events only. A landing page view payload does not include them.

### Handling new action types

The `action_type` field is an open enum, which means Meta may add new values over time without it being a breaking change. Your webhook handler must ignore action types it does not recognize rather than treating them as an error.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *