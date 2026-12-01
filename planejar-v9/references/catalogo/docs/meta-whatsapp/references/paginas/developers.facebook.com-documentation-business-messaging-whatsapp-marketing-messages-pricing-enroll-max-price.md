<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price -->
WhatsApp Business Platform

Was this helpful?

# Enroll in the max price feature

Updated: Oct 1, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price.md)

To use the max price feature, sign the beta agreement for your Meta Business Suite.

- **Direct integrators:** Sign the agreement for your business.
- **Solution Partners:** Sign one agreement for your business. Eligible clients whose accounts are shared with or managed by your business do not need a separate agreement or explicit allowlist enrollment.

## Before you begin

- An active Meta Business Suite with WhatsApp Business API access.
- Your app must have an access token with the `business_management` permission.
- **Solution Partners:** Beginning with the open beta on October 1, 2026, your clients no longer need allowlist enrollment. Max price access applies only to Messaging accounts that your clients own and that are shared with or managed by your business. Client Messaging accounts that are neither shared with nor managed by your business do not have access.

## Sign the beta agreement

Sign the max price beta agreement once per Meta Business Suite. The caller must be an admin user of the Meta Business Suite. The signer receives an email with an acceptance link.

### Request syntax

```
POST /<BUSINESS_ID>/max_price_agreements
```

### Example request

```
curl -X POST 'https://graph.facebook.com/<API_VERSION>/<BUSINESS_ID>/max_price_agreements' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -H 'Content-Type: application/json' \
  -d '{
  "signer_name": "<SIGNER_NAME>",
  "signer_email": "<SIGNER_EMAIL>"
}'
```

### Request parameters

| Placeholder | Description | Example value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<BUSINESS_ID>`<br>_String_ | **Required.**<br>ID of your Meta Business Suite. | `529216684107530` |
| `<SIGNER_NAME>`<br>_String_ | **Required.**<br>Name of the person signing the agreement. | `Jane Doe` |
| `<SIGNER_EMAIL>`<br>_String_ | **Required.**<br>Email address where Meta sends the agreement link. | `jane.doe@example.com` |

### Example response

```
{
  "status": "pending",
  "signer_name": "Jane Doe",
  "signer_email": "jane.doe@bsp.example",
  "message": "Agreement email sent to jane.doe@bsp.example"
}
```

Re-posting while the agreement is pending resends the email (5-minute cooldown). You can pass an updated `signer_email` to redirect the link.

When the owner of the Meta Business Suite ID formally accepts the agreement, Meta automatically allowlists all self-owned and internally owned Messaging account IDs of the Meta Business Suite.

Meta collects the `signer_name` and `signer_email` you provide solely to execute the Max Price Beta Agreement. `signer_name` appears on the agreement as the designated signer, and Meta uses `signer_email` only to deliver the acceptance link. Meta does not retain either field for marketing, associate it with the signer’s other Meta identities, or share it with third parties. Once you accept the agreement, Meta makes no further use of this information.

## Check agreement status

### Request syntax

```
curl -X GET 'https://graph.facebook.com/<API_VERSION>/<BUSINESS_ID>/max_price_agreements' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>'
```

### Example responses

Agreement accepted:

```
{"status": "accepted", "signer_name": "Jane Doe", "signer_email": "jane.doe@bsp.example"}
```

Agreement pending:

```
{"status": "pending", "signer_name": "Jane Doe", "signer_email": "jane.doe@bsp.example"}
```

No agreement:

```
{"status": "none"}
```

Possible `status` values: `none`, `pending`, `accepted`.

## Error handling

| Condition | Behavior |
| --- | --- |
| Missing or invalid parameters | HTTP 400 with parameter validation error |
| `POST` agreement called within 5 minutes of last email send | HTTP 429 with `retry_after` |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *