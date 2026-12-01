<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/automatic-events-api -->
WhatsApp Business Platform

Was this helpful?

# Automatic Events API

Updated: Oct 29, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/automatic-events-api.md)

**Embedded Signup v2 and v3 will be deprecated on October 15, 2026**, including their public preview versions. Migrate your integration to [v4](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/version-4) before that date to avoid disruption. See [Versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/versions) for the full upgrade path.

Business customers who access Embedded Signup can opt in to automatic event identification:

![Embedded Signup opt-in screen for automatic event identification](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/503425036_1029531339304862_7305936950282438326_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=SqPPGWHWKJEQ7kNvwFa4wd-&_nc_oc=AdorK71WckG8jw7RjkV4_ystKc1oVogNBrXoSJzXvn3R7eSbxnU7NQtdNUJo9w9etA0&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=5VP8XPxKpr1BOXfd3YmRdA&_nc_ss=7b289&oh=00_AQQASARHNhbGkP98LjriTNr13Xb_PzjuVU8k-gneXp2n3g&oe=6B18B80D)

If a business customer opts in, Meta uses a combination of regex and natural language processing to analyze the customer’s new message threads originating from Click-to-WhatsApp ads. If our analysis determines that a lead gen or purchase event occurred, an [automatic\_events](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/automatic_events) webhook is triggered, describing the event. You can then report the event for the customer using the [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api) so the customer can use it on a Meta surface (in 2026, see [Limitations](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/automatic-events-api/#limitations) below).

To learn more about how this feature works, see these [additional resources⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fmeta.highspot.com%2Fitems%2F6839e4fecd0bb354418ee7ec&h=AUCtkZocUclT6q9ZWGiXq61h57JCwN1gEwppi42AsyYcl2ruQ_m6Al3gBmLm4d8mgfU09aLwoYZRPRHGDl8F5KT9grOoUr5gM8s-tn18kpvTY4h7Fw7K0FfS_V1t7Ms8DTsiCRdjHJRg2Q).

## Limitations

- Automatic event identification is a new feature. Your business customers won’t see or use automatic events reported via Conversions API in Meta surfaces until 2026. However, you can surface this information to your customers using your own solution before then. This allows them to review their own customers’ needs, preferences, and ad performance.
- Automatic event identification is not available to business customers in the European Union, United Kingdom, Japan, or South Korea.

## Requirements

- You have already [implemented](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/implementation) Embedded Signup and are able to onboard business customers who complete the flow.
- Your [webhook server](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint) is successfully processing webhooks.

## Setup

Automatic event identification is available as an opt-in feature to all business customers automatically. To receive event notifications, you must subscribe your app to the **automatic\_events** webhook field. However, as soon as you do this, you may begin receiving these webhooks before you can process them. Therefore, complete these steps using a test app before moving your code to production and subscribing your production app to the webhook field.

### Step 1: Subscribe to the automatic\_events webhook field

Navigate to the [App Dashboard](https://developers.facebook.com/apps) \> **WhatsApp** \> **Configuration** panel and subscribe to the [automatic\_events](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/automatic_events) webhook field.

If you created your app using the **Connect with customers through WhatsApp** use case, navigate to [App Dashboard](https://developers.facebook.com/apps) \> **Use cases** \> **Customize** \> **Configuration** instead.

### Step 2: Adjust your webhook callback

Adjust your webhook callback code so that it can successfully process **automatic\_events** webhook payloads.

#### Lead gen event structure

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
            "automatic_events": [\
              {\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "event_name": "LeadSubmitted",\
                "timestamp": <WEBHOOK_TRIGGER_TIMESTAMP>,\
                "ctwa_clid": "<CLICK_ID>"\
              }\
            ]\
          },\
          "field": "automatic_events"\
        }\
      ]\
    }\
  ]
}
```

#### Lead gen event example

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "automatic_events": [\
              {\
                "id": "wamid.HBgLMTIwNjY3NzQ3OTgVAgASGBQzQUY3MDVCQzFBODE5ODU4MUZEOQA=",\
                "event_name": "LeadSubmitted",\
                "timestamp": 1749069089,\
                "ctwa_clid": "Afc3nYt4TTydumlFFsatFz8bR2yHCtVA92Veu_zDE4DgAI-QqCwM6eC3-K3lTGHRiLxRTVXFEsdyKQQSa-2obZyuGBq_EYypt_OwbMihBV0pbUoRmrGnEjwFTHop-Px0TfA"\
              }\
            ]\
          },\
          "field": "automatic_events"\
        }\
      ]\
    }\
  ]
}
```

#### Purchase event structure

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
            "automatic_events": [\
              {\
                "id": "<WHATSAPP_MESSAGE_ID>",\
                "event_name": "Purchase",\
                "timestamp": <WEBHOOK_TRIGGER_TIMESTAMP>,\
                "ctwa_clid": "<CLICK_ID>"\
              }\
            ]\
          },\
          "field": "automatic_events"\
        }\
      ]\
    }\
  ]
}
```

#### Purchase event example

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "102290129340398",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "15550783881",\
              "phone_number_id": "106540352242922"\
            },\
            "automatic_events": [\
              {\
                "id": "wamid.HBgLMTIwNjY3NzQ3OTgVAgARGBIwRkU4NDI5Nzk3RjZDMzE2RUMA",\
                "event_name": "Purchase",\
                "timestamp": 1749069131,\
                "ctwa_clid": "Afc3nYt4TTydumlFFsatFz8bR2yHCtVA92Veu_zDE4DgAI-QqCwM6eC3-K3lTGHRiLxRTVXFEsdyKQQSa-2obZyuGBq_EYypt_OwbMihBV0pbUoRmrGnEjwFTHop-Px0TfA"\
              }\
            ]\
          },\
          "field": "automatic_events"\
        }\
      ]\
    }\
  ]
}
```

Purchase event webhooks no longer include a `custom_data` object with `currency` and `value`.

### Step 3: Trigger webhooks

To send a sample **automatic\_events** webhook to your webhook callback, click **Test** next to the **automatic\_events** field in the same **Configuration** panel you used in Step 1, then click **Send to server**. The sample payload uses placeholder values, so it doesn’t match every field in the structures above. Confirm that your webhook callback receives and processes it.

### Step 4: Report each event using Conversions API (optional)

You can optionally report each event using the [Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging). Include any relevant values from the event webhook, as appropriate.

See [Send events via Conversions API](https://developers.facebook.com/documentation/ads-commerce/conversions-api/business-messaging#send-events-via-the-conversions-api-2) for additional information about reporting events.

#### Lead gen syntax

```
curl 'https://graph.facebook.com/<API_VERSION>/<DATASET_ID>/events' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "data": [\
    {\
      "event_name": "LeadSubmitted",\
      "event_time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "action_source": "business_messaging",\
      "messaging_channel": "whatsapp",\
      "user_data": {\
        "ctwa_clid": "<CLICK_ID>"\
      },\
      "messaging_outcome_data": {\
        "outcome_type": "automatic_events"\
      }\
    }\
  ]
}
'
```

#### Purchase event syntax

```
curl 'https://graph.facebook.com/<API_VERSION>/<DATASET_ID>/events' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "data": [\
    {\
      "event_name": "Purchase",\
      "event_time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "action_source": "business_messaging",\
      "messaging_channel": "whatsapp",\
      "user_data": {\
        "ctwa_clid": "<CLICK_ID>"\
      },\
      "custom_data": {\
        "currency": "<CURRENCY_CODE>",\
        "value": <AMOUNT>\
      },\
      "messaging_outcome_data": {\
        "outcome_type": "automatic_events"\
      }\
    }\
  ]
}
'
```

## Enabling and disabling via Meta Business Suite

Business customers who have already been onboarded via Embedded Signup can enable automatic event identification using Meta Business Suite.

![A WhatsApp account selected in the Meta Business Suite settings panel, with the Summary tab showing phone number information and a Privacy and data sharing toggle for automatic event identification](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/818353750_1615231293668852_396692592741753282_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=DhNgPEWPVNUQ7kNvwGGSGAy&_nc_oc=AdqTG7X2abaqZoge6HeioSYrDeEXbwyzKDFmL92YvW0yHcg_yblLluv6As0_4zyYmpo&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=5VP8XPxKpr1BOXfd3YmRdA&_nc_ss=7b289&oh=00_AQQM1O3XkmjqwU6qDqQeCc10t9PmAKZpdbqFHZM4zNvhZw&oe=6B18D5D7)

If a business customer who you have already onboarded wants to enable this feature, you can send them these instructions:

1. Access Meta Business Suite at [https://business.facebook.com⁠](https://business.facebook.com/).
2. Navigate to **Settings** \> **Accounts** \> **WhatsApp accounts** and click the WhatsApp account for the business phone number you want to change.
3. Scroll down to **Privacy and data sharing** in the **Summary** tab.
4. Use the **Automatically identify order, lead & other events from conversations in this account** toggle to enable or disable automatic event identification as desired.

The setting applies to all partners with access to that WhatsApp account.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *