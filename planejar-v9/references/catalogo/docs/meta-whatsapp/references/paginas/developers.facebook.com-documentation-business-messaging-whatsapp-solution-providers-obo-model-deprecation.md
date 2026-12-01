<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/obo-model-deprecation -->
WhatsApp Business Platform

Was this helpful?

# On-Behalf-Of account ownership model deprecation

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/obo-model-deprecation.md)

We have deprecated the On-Behalf-Of (“OBO”) account ownership model and replaced it with [partner-initiated Messaging account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation). All existing WhatsApp accounts created under the OBO model should have been transferred to clients by October 1, 2025. Post 1st October 2025, all the eligible OBO accounts will be auto-migrated in batches through the end of 2025.

## Deprecation timeline

![OBO deprecation timeline: Mar 24 2025 sunset announcement, 6-month transition window, Sep 30 OBO onboarding deprecated, Oct 1 last day to migrate OBO WABA](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/485146176_691212949947759_244674574159890376_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TPM_iKVp4YYQ7kNvwEFx3Mq&_nc_oc=Adp33VRTrQd63R1Sd4PloHqbHTEX3il0ZxyIWaA3Unee_RnnECLXT8qZ40qZLzD87UU&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ifho7T8hxUCSZWtjR0XT5w&_nc_ss=7b289&oh=00_AQS56JlXl4QUD8S8b4WXPIX3Ul1mJYS4qrN3xJOGBspHOg&oe=6B18A202)

- **March 24, 2025**: [partner-initiated Messaging account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation) is made available to all Solution Partners.
- **September 29, 2025**: last day to onboard clients to the OBO model.
- **October 1, 2025**: last day to transfer ownership of OBO model WhatsApp accounts to clients.

## Payment methods

Partner-initiated account creation does not support automatic payment setup. Instead, you must share your credit line with the client via the API. See [Partner-initiated Messaging account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation) for details.

## Multi-Partner Solutions

Clients cannot be onboarded to a Multi-Partner Solution as part of the
partner-initiated account creation process, but can be added to an MPS afterwards. See [Partner-initiated Messaging account creation](https://developers.facebook.com/documentation/business-messaging/whatsapp/solution-providers/partner-initiated-waba-creation) for details.

## Marketing Messages API for WhatsApp

Existing OBO model WhatsApp accounts need to be transferred to clients if you want to use their Messaging accounts with the Marketing Messages API for WhatsApp, but this can be done as part of the [Marketing Messages API for WhatsApp onboarding process](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/onboarding#onboard-via-a-partner-using-whatsapp-manager).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *