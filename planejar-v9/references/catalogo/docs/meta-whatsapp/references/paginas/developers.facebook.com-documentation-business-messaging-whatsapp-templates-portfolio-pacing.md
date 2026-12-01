<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/portfolio-pacing -->
WhatsApp Business Platform

Was this helpful?

# Business portfolio pacing

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/portfolio-pacing.md)

This feature is being released gradually over the coming weeks so may not apply to you immediately.

Business portfolio pacing is a template message delivery batching mechanism that allows time to gather feedback on any template sent as part of a large-scale messaging campaign.

Note that business portfolio pacing is different from [template pacing](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-pacing), which only affects marketing and utility templates.

Business portfolio pacing applies to:

- business portfolios that have sent less than 500K template messages collectively, across all of their business phone numbers, within a moving 365-day lookback period
- business portfolios that are currently being monitored for suspicious activity (for example, for violating our [WhatsApp Business Messaging Policy⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fbusiness.whatsapp.com%2Fpolicy&h=AUA1x5I_-gL1_OUPc5Quu01f7tiLQVDoF4gKJuDhSiGKo4ef0BOqb9OiOIqcU8rSyNNe4tiMU3Iivd5rXQRVOCCGv9emp4QrpJljGtAOL6GUIVFPl6hDXZGkFkQ62kFZjZeYhcYu0Ygv8w) or [WhatsApp Messaging Guidelines⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fmessaging-guidelines&h=AUA1x5I_-gL1_OUPc5Quu01f7tiLQVDoF4gKJuDhSiGKo4ef0BOqb9OiOIqcU8rSyNNe4tiMU3Iivd5rXQRVOCCGv9emp4QrpJljGtAOL6GUIVFPl6hDXZGkFkQ62kFZjZeYhcYu0Ygv8w))

If pacing applies to your business portfolio and you attempt to send a large number of templates within a short period of time using any of your portfolio’s business phone numbers:

- an initial set of messages will be processed normally
- subsequent messages will be held, and the `message_status` property in API responses will be set to `held_for_quality_assessment`

We will then deliver messages in batches, monitoring feedback before releasing each new batch. If feedback suggests suspicious activity, all remaining held messages will be dropped, and a [status messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) webhook with `status` set to `failed` and `code` set to `135000` will be triggered for each dropped message. Portfolio admins will be informed of dropped messages by Meta Business Suite notification, WhatsApp Manager banner, and email.

In addition, the business portfolio will be prevented from sending or creating templates while it undergoes further review. If messaging activity has been found to violate our policies or guidelines, it may be fully disabled. Portfolio admins will be notified of any enforcement actions and will have the option to appeal any decisions.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *