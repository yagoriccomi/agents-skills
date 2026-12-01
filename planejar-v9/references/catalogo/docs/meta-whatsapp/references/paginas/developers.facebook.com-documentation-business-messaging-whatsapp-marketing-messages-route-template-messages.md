<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/route-template-messages -->
WhatsApp Business Platform

Was this helpful?

# Route template messages by category

Updated: Sep 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/route-template-messages.md)

To help ensure that marketing template messages are always sent to `/marketing_messages`, maintain an up-to-date mapping of message templates and their latest category. Follow the [template category guidelines](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization#template-category-guidelines) and ensure that your content matches the category you select to avoid category changes.

A template’s category can change after approval if WhatsApp determines that its content does not match the template category guidelines. For example, a template created as `UTILITY` can be updated to `MARKETING` if its content is promotional. Use the latest category to select the send endpoint:

| Latest category | Endpoint |
| --- | --- |
| `MARKETING` | `/<PHONE_NUMBER_ID>/marketing_messages` |
| All other supported categories | `/<PHONE_NUMBER_ID>/messages` |

## Recommended implementation

1. **Build the mapping.** Store the Messaging account ID, template ID, template name, language or locale, and latest category in persistent storage. Cache the mapping for fast access.
2. **Add every new template.** Create or update its entry when the category is available. Retrieve current categories with the [Message Templates API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-account/message-template-api#get-version-waba-id-message-templates).
3. **Keep categories current.** Subscribe to the [template category update webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/template_category_update). Update the active mapping and cache only after the completed notification, using `new_category`. Treat an impending notification as monitoring information; do not route on `correct_category`.
4. **Route every send request.** Look up the category by Messaging account ID, template name, and language or locale. Follow the endpoint mapping above for all supported categories. If the mapping is missing, retrieve the category before sending.
5. **Handle in-flight category changes.** After the Messaging account is fully onboarded, set [`disable_marketing_messages_on_cloud_api`](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/send-marketing-messages#disable-marketing-messages-on-cloud-api) to `true`. Then `/messages` rejects marketing templates with error `131063`; refresh the category and retry through `/marketing_messages`. If an appeal changes a marketing template to utility, `/marketing_messages` rejects it; refresh and retry through `/messages`. Retry only after a confirmed failure, and make retries idempotent.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *