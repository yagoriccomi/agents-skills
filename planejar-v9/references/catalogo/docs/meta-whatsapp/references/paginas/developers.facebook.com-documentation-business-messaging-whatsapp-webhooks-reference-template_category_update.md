<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/template_category_update -->
WhatsApp Business Platform

Was this helpful?

# template\_category\_update webhook reference

Updated: Jun 17, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/template_category_update.md)

This reference describes trigger events and payload contents for the Messaging account **template\_category\_update** webhook.

The **template\_category\_update** webhook notifies you of changes to template’s [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization).

## Triggers

- The existing category of a WhatsApp template is going to be changed by an [automated process](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#how-we-update-a-template-s-category-after-initial-approval).
- The existing category of a WhatsApp template is changed manually or by an [automated process](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#how-we-update-a-template-s-category-after-initial-approval).

## Syntax

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<WHATSAPP_BUSINESS_ACCOUNT_ID>",\
      "time": <WEBHOOK_TRIGGER_TIMESTAMP>,\
      "changes": [\
        {\
          "field": "template_category_update",\
          "value": {\
            "message_template_id": <TEMPLATE_ID>,\
            "message_template_name": "<TEMPLATE_NAME>",\
            "message_template_language": "<TEMPLATE_LANGUAGE>",\
\
            <!-- impending category change notifications only -->\
            "correct_category": "<CORRECT_CATEGORY>",\
            "new_category": "<CURRENT_CATEGORY>",\
            "category_update_timestamp": <CATEGORY_UPDATE_TIMESTAMP>\
\
            <!-- completed category change notifications only -->\
            "previous_category": "<PREVIOUS_CATEGORY>",\
            "new_category": "<NEW_CATEGORY>"\
\
          }\
        }\
      ]\
    }\
  ]
}
```

## Parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<CORRECT_CATEGORY>`<br>_String_ | The category that the template will be [recategorized](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#how-we-update-a-template-s-category-after-initial-approval) as in 24 hours. | `MARKETING` |
| `<CURRENT_CATEGORY>`<br>_String_ | The template’s current [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-categories). | `MARKETING` |
| `<NEW_CATEGORY>`<br>_String_ | The template’s new [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-categories). | `MARKETING` |
| `<CATEGORY_UPDATE_TIMESTAMP>`<br>_Integer_ | The Unix timestamp (in seconds) indicating when the template’s category will be updated to the `<CORRECT_CATEGORY>` specified in the webhook. This value represents the moment the update is scheduled to occur. | `1760711433` |
| `<PREVIOUS_CATEGORY>`<br>_String_ | The template’s previous [category](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview#template-categories). | `UTILITY` |
| `<TEMPLATE_ID>`<br>_Integer_ | Template ID. | `278077987957091` |
| `<TEMPLATE_LANGUAGE>`<br>_String_ | Template [language and locale code](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/supported-languages). | `en-US` |
| `<TEMPLATE_NAME>`<br>_String_ | Template name. | `welcome_template` |
| `<WEBHOOK_TRIGGER_TIMESTAMP>`<br>_Integer_ | Unix timestamp indicating when the webhook was triggered. | `1739321024` |
| `<WHATSAPP_BUSINESS_ACCOUNT_ID>`<br>_String_ | Messaging account ID. | `102290129340398` |

## Examples

This example webhook describes a template that will be recategorized as `MARKETING` in 24 hours. Note that `new_category` indicates its _current_ category:

```
{
 "entry": [\
   {\
     "id": "102290129340398",\
     "time": 1746082800,\
     "changes": [\
       {\
         "field": "template_category_update",\
         "value": {\
           "message_template_id": 278077987957091,\
           "message_template_name": "welcome_template",\
           "message_template_language": "en-US",\
           "new_category": "UTILITY",\
           "correct_category": "MARKETING",\
           "category_update_timestamp": 1746169200\
         }\
       }\
     ]\
   }\
 ],
 "object": "whatsapp_business_account"
}
```

This example webhook describes a template that has been recategorized as `MARKETING`:

```
{
 "entry": [\
   {\
     "id": "102290129340398",\
     "time": 1746169200,\
     "changes": [\
       {\
         "field": "template_category_update",\
         "value": {\
           "message_template_id": 278077987957091,\
           "message_template_name": "welcome_template",\
           "message_template_language": "en-US",\
           "previous_category": "UTILITY",\
           "new_category": "MARKETING"\
         }\
       }\
     ]\
   }\
 ],
 "object": "whatsapp_business_account"
}
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *