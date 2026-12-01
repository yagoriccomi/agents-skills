<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/webhooks -->
WhatsApp Business Platform

Was this helpful?

# Webhooks for Groups API

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/webhooks.md)

In order to receive webhook notifications for metadata about your groups, please subscribe to the following webhook fields:

- `group_lifecycle_update`
- `group_participants_update`
- `group_settings_update`
- `group_status_update`

## `group_lifecycle_update` webhooks

A `group_lifecycle_update` webhook is triggered when a group is either created or deleted.

### Group create succeed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "group_id": "GROUP_ID",\
                "type": "group_create",\
                "request_id": "REQUEST_ID",\
                "subject": "test invite link",\
                "invite_link": "https://chat.whatsapp.com/LINK_ID",\
                "join_approval_mode": "JOIN_APPROVAL_MODE"\
              }\
            ]\
          },\
          "field": "group_lifecycle_update"\
        }\
      ]\
    }\
  ]
}
```

### Group create fail

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
          {\
                    "timestamp": "TIMESTAMP",\
                    "type": "group_create",\
                    "subject": "GROUP_SUBJECT",\
                    "description": "GROUP_DESCRIPTION",\
                    "request_id": "REQUEST_ID",\
                    "group_id": "GROUP_ID",\
                    "errors": [\
                      {\
                        "code": "ERROR_CODE",\
                        "message": "ERROR_MESSAGE",\
                        "title": "ERROR_TITLE",\
                        "error_data": {\
                          "details": "ERROR_DETAILS"\
                        }\
                      }\
                    ]\
          }\
               ]\
            },\
          "field": "group_lifecycle_update"\
        }\
      ]\
    }\
  ]
}
```

### Delete group succeed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_delete",\
                    "request_id": "REQUEST_ID",\
                 }\
               ]\
          },\
          "field": "group_lifecycle_update"\
        }\
      ]\
    }\
  ]
}
```

### Delete group fails

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_delete",\
                    "request_id": "REQUEST_ID",\
                    "errors": [\
                      {\
                        "code": "ERROR_CODE",\
                        "message": "ERROR_MESSAGE",\
                        "title": "ERROR_TITLE",\
                        "error_data": {\
                          "details": "ERROR_DETAILS"\
                        }\
                      }\
                    ]\
                 }\
               ]\
          },\
          "field": "group_lifecycle_update"\
        }\
      ]\
    }\
  ]
}
```

## `group_participants_update` webhooks

A `group_participants_update` webhook is triggered when a WhatsApp user joins a group with an invite link, requests to join a group, cancels their request, or when one or more join requests are approved.

Use `user_id` to identify group participants. `wa_id` is omitted when the user has adopted a username and their phone number is unavailable. If you removed a participant using their BSUID, `input` is set to the BSUID. `failed_participants` objects include `input` and `user_id` when available, and `errors` when a participant-specific error applies. They never include `wa_id`, `parent_user_id`, or `username`. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids).

### User joined group using invite link succeed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_participants_add",\
                    "reason": "invite_link",\
                    "added_participants": [\
                        {\
                          "wa_id": "WHATSAPP_ID", // omitted if the user's phone number is unavailable\
                          "user_id": "BSUID",\
                          "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                          "username": "USERNAME" // only included if user has adopted a username\
                        },\
                    ]\
                 }\
              ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### User accepts or cancels join request

- **For join requests:**`GROUP_REQUEST_TYPE` is set to `group_join_request_created`.
- **For cancel requests:**`GROUP_REQUEST_TYPE` is set to `group_join_request_revoked`.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "group_id": "GROUP_ID",\
                "type": "GROUP_REQUEST_TYPE",\
                "reason": "REASON_FOR_REQUEST_OUTCOME",\
                "join_request_id": "JOIN_REQUEST_ID",\
                "wa_id": "WHATSAPP_USER_ID", // omitted if user's phone number is unavailable\
                "user_id": "BSUID",\
                "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                "username": "USERNAME" // only included if user has adopted a username\
              }\
            ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### Join request approved

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": WEBHOOK_TRIGGER_TIMESTAMP,\
                "group_id": "GROUP_ID",\
                "type": "group_participants_add",\
                "reason": "invite_link",\
                "added_participants": [\
                  {\
                    "input": "WHATSAPP_USER_PHONE_NUMBER",\
                    "wa_id": "WHATSAPP_USER_ID", // omitted if the user's phone number is unavailable\
                    "user_id": "BSUID",\
                    "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                    "username": "USERNAME" // only included if user has adopted a username\
                  },\
                  //Additional added participants here, if approved in bulk.\
                ]\
              }\
            ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### Group participant remove succeed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_participants_remove",\
                    "request_id": "REQUEST_ID",\
                    "removed_participants": [\
                        // User 1 removed successfully\
                        {\
                          "input": "PHONE_NUMBER or BSUID",\
                          "wa_id": "WHATSAPP_ID", // omitted if the user's phone number is unavailable\
                          "user_id": "BSUID",\
                          "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                          "username": "USERNAME" // only included if user has adopted a username\
                        },\
                        {\
                          "input": "PHONE_NUMBER or BSUID"\
                        },\
                        ...\
                    ]\
                 }\
                 "initiated_by": "business"\
              ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### Group participant remove with participants partially fails

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_participants_remove",\
                    "request_id": "REQUEST_ID",\
                    "initiated_by": "business",\
                    "removed_participants": [\
                      // User 1 removed successfully\
                      {\
                        "input": "PHONE_NUMBER or BSUID",\
                        "wa_id": "WHATSAPP_ID", // omitted if the user's phone number is unavailable\
                        "user_id": "BSUID",\
                        "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                        "username": "USERNAME" // only included if user has adopted a username\
                      },\
                      // Additional users removed successfully\
                      ...\
                    ],\
                    "failed_participants": [\
                      // User 2 not removed due to errors\
                      {\
                        "input": "PHONE_NUMBER or BSUID",\
                        "user_id": "BSUID",\
                        "errors": [\
                          {\
                            "code": "ERROR_CODE",\
                            "message": "ERROR_MESSAGE",\
                            "title": "ERROR_TITLE",\
                            "error_data": {\
                              "details": "ERROR_DETAILS"\
                            }\
                          }\
                        ]\
                      }\
                    ],\
                    "errors": [\
                      {\
                        "code": "ERROR_CODE",\
                        "message": "Failed to remove some participants from the group",\
                        "title": "Not All Participants Remove Succeeded",\
                        "error_data": {\
                          "details": "ERROR_DETAILS"\
                        }\
                      }\
                    ]\
                 }\
                 "initiated_by": "business"\
              ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### Group participant remove fails

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_participants_remove",\
                    "request_id": "REQUEST_ID",\
                    "failed_participants": [\
                      {\
                        "input": "PHONE_NUMBER or BSUID",\
                        "user_id": "BSUID"\
                      },\
                      {\
                        "input": "PHONE_NUMBER or BSUID",\
                        "user_id": "BSUID"\
                      },\
                      // Additional users failed to be removed\
                      ...\
                    ],\
                    "errors": [\
                      {\
                        "code": "ERROR_CODE",\
                        "message": "ERROR_MESSAGE",\
                        "title": "ERROR_TITLE",\
                        "error_data": {\
                          "details": "ERROR_DETAILS"\
                        }\
                      }\
                    ]\
                 }\
                 "initiated_by": "business"\
              ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

### Group participant leaves webhook

This webhook is sent when a group participant leaves the group. The `initiated_by` field is set to `participant`, and the `removed_participants` list identifies the participant who left the group.

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
              "messaging_product": "whatsapp",\
              "metadata": {\
                   "display_phone_number": "DISPLAY_PHONE_NUMBER",\
                   "phone_number_id": "PHONE_NUMBER_ID",\
              },\
               "groups": [\
                  {\
                    "timestamp": "TIMESTAMP",\
                    "group_id": "GROUP_ID",\
                    "type": "group_participants_remove",\
                    "removed_participants": [\
                      {\
                        "wa_id": "WHATSAPP_ID", // omitted if the user's phone number is unavailable\
                        "user_id": "BSUID",\
                        "parent_user_id": "PARENT_BSUID", // only included if parent BSUIDs enabled\
                        "username": "USERNAME" // only included if user has adopted a username\
                      }\
                    ]\
                 }\
                 "initiated_by": "participant"\
               ]\
          },\
          "field": "group_participants_update"\
        }\
      ]\
    }\
  ]
}
```

## `group_settings_update` webhooks

### Group settings update succeed

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_NUMBER",\
              "phone_number_id": "PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "group_id": "GROUP_ID",\
                "type": "group_settings_update",\
                "request_id": "REQUEST_ID",\
                "profile_picture": {\
                  "mime_type": "image/jpeg",\
                  "update_successful": true,\
                  "sha256": "PHOTO_HASH",\
                },\
                "group_subject": {\
                  "text": "Test Subject",\
                  "update_successful": true,\
                },\
                "group_description": {\
                  "text": "Test Description",\
                  "update_successful": true,\
                }\
              }\
            ]\
          },\
          "field": "group_settings_update"\
        }\
      ]\
    }\
  ]
}
```

### Group settings update partial fail

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "group_id": "GROUP_ID",\
                "type": "group_settings_update",\
                "request_id": "REQUEST_ID",\
                "profile_picture": {\
                  "mime_type": "image/jpeg",\
                  "update_successful": true,\
                  "sha256": "PHOTO_HASH",\
                },\
                "group_subject": {\
                  "text": "Test Subject",\
                  "update_successful": false,\
                  "errors": [\
                    {\
                      "code": "ERROR_CODE",\
                      "message": "ERROR_MESSAGE",\
                      "title": "ERROR_TITLE",\
                      "error_data": {\
                        "details": "ERROR_DETAILS"\
                      }\
                    }\
                  ]\
                },\
                "group_description": {\
                  "text": "Test Description",\
                  "update_successful": false,\
                  "errors": [\
                    {\
                      "code": "ERROR_CODE",\
                      "message": "ERROR_MESSAGE",\
                      "title": "ERROR_TITLE",\
                      "error_data": {\
                        "details": "ERROR_DETAILS"\
                      }\
                    }\
                  ]\
                },\
                "errors": [\
                  {\
                    "code": "ERROR_CODE",\
                    "message": "ERROR_MESSAGE",\
                    "title": "ERROR_TITLE",\
                    "error_data": {\
                      "details": "ERROR_DETAILS"\
                    }\
                  }\
                ]\
              }\
            ]\
          },\
          "field": "group_settings_update"\
        }\
      ]\
    }\
  ]
}
```

### Group settings update total fail

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "<ID>",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "PHONE_NUMBER"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "group_id": "GROUP_ID",\
                "request_id": "REQUEST_ID",\
                "type": "group_settings_update",\
                "profile_picture": {\
                  "mime_type": "image/jpeg",\
                    "sha256": "PHOTO_HASH",\
                  "update_successful": false,\
                  "errors": [\
                    {\
                      "code": "ERROR_CODE",\
                      "message": "ERROR_MESSAGE",\
                      "title": "ERROR_TITLE",\
                      "error_data": {\
                        "details": "ERROR_DETAILS"\
                      }\
                    }\
                  ]\
                },\
                "group_subject": {\
                  "text": "Test Subject",\
                  "update_successful": false,\
                  "errors": [\
                    {\
                      "code": "ERROR_CODE",\
                      "message": "ERROR_MESSAGE",\
                      "title": "ERROR_TITLE",\
                      "error_data": {\
                        "details": "ERROR_DETAILS"\
                      }\
                    }\
                  ]\
                },\
                "group_description": {\
                  "text": "Test Description",\
                  "update_successful": false,\
                  "errors": [\
                    {\
                      "code": "ERROR_CODE",\
                      "message": "ERROR_MESSAGE",\
                      "title": "ERROR_TITLE",\
                      "error_data": {\
                        "details": "ERROR_DETAILS"\
                      }\
                    }\
                  ]\
                },\
                "errors": [\
                  {\
                    "code": "ERROR_CODE",\
                    "message": "ERROR_MESSAGE",\
                    "title": "ERROR_TITLE",\
                    "error_data": {\
                      "details": "ERROR_DETAILS"\
                    }\
                  }\
                ]\
              }\
            ]\
          },\
          "field": "group_settings_update"\
        }\
      ]\
    }\
  ]
}
```

## `group_status_update` webhooks

WhatsApp uses advanced machine learning technology to evaluate group information including group subjects, profile photos, and group descriptions. We also provide simple options for users to make reports to us from any chat.

We may prevent further activity in chat groups to comply with our legal obligations. We may also prevent further chat activity when a group admin is in violation of our [Terms of Service⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.whatsapp.com%2Flegal%2Fterms-of-service&h=AUDA7QzVgqPeffKstJHqkD48D5iMfn5bRk0ECWVVs-oa0NHSeJrWfbMgZXpan31xBf9rczXldP0juV8liMhNiag9U35vRb5rGyL01qw1nUiRPrs7rBXVdoMsvpG8-Ivb4COcIlzD42Bo-w).

You may receive a webhook if a group you manage is suspended. You may also receive a webhook if a suspended group you manage becomes clear of suspensions.

### Group suspended

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "type": "group_suspend",\
                "group_id": "GROUP_ID"\
              }\
            ]\
          },\
          "field": "group_status_update"\
        }\
      ]\
    }\
  ]
}
```

### Group suspension cleared

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "PHONE_NUMBER_ID"\
            },\
            "groups": [\
              {\
                "timestamp": "TIMESTAMP",\
                "type": "group_suspend_cleared",\
                "group_id": "GROUP_ID"\
              }\
            ]\
          },\
          "field": "group_status_update"\
        }\
      ]\
    }\
  ]
}
```

## Group message status webhooks

When you send messages to a group, you will receive a status webhook when the message is sent, delivered, and read. Instead of sending multiple webhooks for each status update, WhatsApp may send an aggregated webhook.

There are two types of aggregated message status webhooks you can receive.

Use `recipient_participant_user_id` to identify the group participant. `recipient_participant_id` is omitted when the user has adopted a username and their phone number is unavailable. See [Business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids).

### Multiple participants, single message

If you send a message and are set to receive several `read` or `delivered` statuses from participants, you receive a single, aggregated webhook that contains multiple `status` objects.

Each webhook you receive will be in reference to a single message sent to a single group and a single status type, that is, single group, single status by multiple participants for a single message.

**Aggregated group message status**

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "statuses": [\
              {\
                "id": "WHATSAPP_MESSAGE_ID",\
                "status": "read",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER_1", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                  "id": "CONVERSATION_ID",\
                  "origin": {\
                    "type": "CONVERSATION_CATEGORY"\
                  },\
                  "pricing": {\
                    "billable": IS_BILLABLE,\
                    "pricing_model": "PRICING_MODEL",\
                    "category": "CONVERSATION_CATEGORY"\
                  }\
                }\
              },\
              {\
                "id": "WHATSAPP_MESSAGE_ID",\
                "status": "read",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER_2", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                  "id": "CONVERSATION_ID",\
                  "origin": {\
                    "type": "CONVERSATION_CATEGORY"\
                  },\
                  "pricing": {\
                    "billable": IS_BILLABLE,\
                    "pricing_model": "PRICING_MODEL",\
                    "category": "CONVERSATION_CATEGORY"\
                  }\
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

### Multiple messages, single participant

If you send multiple messages to a group and are set to receive several `read` or `delivered` statuses from a single
participant, WhatsApp may send you a single, aggregated webhook that contains multiple `status` objects.

Each webhook you receive will be in reference to multiple messages sent to a single group and a single status type, that is, single group, single status by single participant for multiple messages.

**Aggregated group message status**

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "statuses": [\
              {\
                "id": "WHATSAPP_MESSAGE_ID_1",\
                "status": "delivered",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                  "id": "CONVERSATION_ID",\
                  "origin": {\
                    "type": "CONVERSATION_CATEGORY"\
                  },\
                  "pricing": {\
                    "billable": IS_BILLABLE,\
                    "pricing_model": "PRICING_MODEL",\
                    "category": "CONVERSATION_CATEGORY"\
                  }\
                }\
              },\
              {\
                "id": "WHATSAPP_MESSAGE_ID_2",\
                "status": "delivered",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                  "id": "CONVERSATION_ID",\
                  "origin": {\
                    "type": "CONVERSATION_CATEGORY"\
                  },\
                  "pricing": {\
                    "billable": IS_BILLABLE,\
                    "pricing_model": "PRICING_MODEL",\
                    "category": "CONVERSATION_CATEGORY"\
                  }\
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

### Group message delivered

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "statuses": [\
              {\
                "id": "WHATSAPP_MESSAGE_ID",\
                "status": "delivered",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                "id": "CONVERSATION_ID",\
                "origin": {\
                  "type": "CONVERSATION_CATEGORY"\
                }\
              },\
                "pricing": {\
                  "billable": IS_BILLABLE,\
                  "pricing_model": "PRICING_MODEL",\
                  "category": "CONVERSATION_CATEGORY"\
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

### Pricing information

Status messages webhooks that contain pricing information will have:

- `CONVERSATION_CATEGORY`set to one of:

  - `group_marketing` — Indicates a marketing conversation.
  - `group_utility` — Indicates a utility conversation.
  - `group_service` — Indicates a service conversation.
- `IS_BILLABLE`set to one of:

  - `true` — Indicates a billable conversation.
  - `false` — Indicates a non-billable conversation.
- `PRICING_MODEL` set to `PMP`.

[Learn more about Groups API pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/pricing)

#### Group message read ( _With pricing_)

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "statuses": [\
              {\
                "id": "WHATSAPP_MESSAGE_ID",\
                "status": "read",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID", // only included if parent BSUIDs enabled\
                "conversation": {\
                "id": "CONVERSATION_ID",\
                "origin": {\
                  "type": "CONVERSATION_CATEGORY"\
                }\
              },\
                "pricing": {\
                  "billable": IS_BILLABLE,\
                  "pricing_model": "PRICING_MODEL",\
                  "category": "CONVERSATION_CATEGORY"\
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

#### Group message read ( _Without pricing_)

```
{
  "object": "whatsapp_business_account",
  "entry": [\
    {\
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",\
      "changes": [\
        {\
          "value": {\
            "messaging_product": "whatsapp",\
            "metadata": {\
              "display_phone_number": "BUSINESS_DISPLAY_PHONE_NUMBER",\
              "phone_number_id": "BUSINESS_PHONE_NUMBER_ID"\
            },\
            "statuses": [\
              {\
                "id": "WHATSAPP_MESSAGE_ID",\
                "status": "read",\
                "timestamp": "WEBHOOK_TRIGGER_TIMESTAMP",\
                "recipient_id": "GROUP_ID",\
                "recipient_type": "group",\
                "recipient_participant_id": "GROUP_PARTICIPANT_PHONE_NUMBER", // omitted if user's phone number is unavailable\
                "recipient_participant_user_id": "GROUP_PARTICIPANT_BSUID",\
                "recipient_participant_parent_user_id": "GROUP_PARTICIPANT_PARENT_BSUID" // only included if parent BSUIDs enabled\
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

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *