<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/max-price-billing-sku -->
WhatsApp Business Platform

Was this helpful?

# Max price billing SKU: Invoice and analytics API updates

Updated: Oct 22, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/max-price-billing-sku.md)

Starting **November 1, 2026**, messages sent using [max price](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing) are identified separately from messages charged at the published rate. The max price SKU appears as a separate line item on invoices and has dedicated identifiers in the Pricing Analytics API, Template Analytics API, and pricing webhook.

## What is changing

Max price and published-rate traffic continue to use the Marketing Messages API for WhatsApp. Message sending, template configuration, analytics requests, and webhook subscriptions do not change. Only billing and reporting identifiers change.

| Surface | Published-rate traffic | Max price traffic starting November 1 |
| --- | --- | --- |
| Invoice | `Price type: List` | `Price type: Max Price` |
| Pricing Analytics API | `pricing_category: MARKETING_LITE` | `pricing_category: MARKETING_LITE_DYNAMIC` |
| Template Analytics API | `amount_spent_publish_rate` | `amount_spent_max_price` |
| Pricing webhook | `pricing.category: marketing_lite` | `pricing.category: marketing_lite_dynamic` |

You will see three SKUs for marketing messages on WhatsApp:

- Marketing messages sent using Cloud API
- Marketing messages sent using the Marketing Messages API for WhatsApp at the published rate
- Marketing messages sent using the Marketing Messages API for WhatsApp with max price

Cloud API will stop supporting marketing messages on **October 13, 2027**. From that date, all WhatsApp marketing message API delivery consolidates on the Marketing Messages API for WhatsApp. See [Sunsetting support for marketing messages on Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/overview#sunsetting-support-for-marketing-messages-on-cloud-api-on-october-13-2027).

## Before you begin

Review integrations that ingest invoices, pricing analytics, template analytics, or pricing webhooks. Update enum allowlists and reconciliation logic so they recognize the max price values described on this page.

- Treat the new analytics and webhook enum values as additive. Existing values remain valid.
- Continue using the existing API requests and webhook subscriptions. No request parameters or subscription settings change.
- Keep using the invoice as the source of truth for final charges.

## Invoice

Before November 1, published-rate and max price traffic are combined into one `List` line item. Starting November 1, the invoice separates them into `List` and `Max Price` line items so you can reconcile the quantity and charge for each pricing model.

### Before

![Invoice account summary showing published-rate and max price traffic combined in one List line item](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/854992873_1640178131174168_4534105236699031305_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=LQqpBqPmAowQ7kNvwHI-utu&_nc_oc=Adr7BJBZAB_XI6DFIFc4qKlWzTsZzw8iQmBNb5msGAh3NzBVk1_v4lkN0erBdzIC7kE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=uh0Cz66PkHEslm0EGyWN5Q&_nc_ss=7b289&oh=00_AQQ5dsL2mCb5Sx7utOsisz-iNf8e7O_hOOVYMARvbGwGRA&oe=6B18C0FF)

### Starting November 1

![Invoice account summary showing separate List and Max Price line items, highlighted](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/854286018_1640178111174170_375778147741643048_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=yUySe7Cfua0Q7kNvwG3a9le&_nc_oc=AdonOKd6aBN17fzrPK-AQxZUI5F_tHOeblo4qRHcVkxeyg33q0i0f1hU5JA2fVHuRd8&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=uh0Cz66PkHEslm0EGyWN5Q&_nc_ss=7b289&oh=00_AQRMCMlFF6OWNpHAqdlYt4xV0s1y0VD6KjxzYUlJRgRRnw&oe=6B18CE8C)

_Example invoice preview. The highlighted area shows the separate published-rate and max price line items._

The invoice issued in December 2026 for November usage reflects the separate line items. During the November 1 cutover, a small amount of max price traffic may appear under the `List` line item on this first invoice.

## Pricing Analytics API

The request and response schema do not change. The `pricing_category` field has a new allowed value, `MARKETING_LITE_DYNAMIC`, for max price traffic. Published-rate traffic continues to use `MARKETING_LITE`.

| Before | Starting November 1 |
| --- | --- |
| ```<br>{<br>  "data_points": [<br>    {<br>      "country": "US",<br>      "pricing_type": "REGULAR",<br>      "pricing_category": "MARKETING_LITE",<br>      "volume": 4,<br>      "cost": 25<br>    }<br>  ]<br>}<br>``` | ```<br>{<br>  "data_points": [<br>    {<br>      "country": "US",<br>      "pricing_type": "REGULAR",<br>      "pricing_category": "MARKETING_LITE",<br>      "volume": 1,<br>      "cost": 10<br>    },<br>    {<br>      "country": "US",<br>      "pricing_type": "REGULAR",<br>      "pricing_category": "MARKETING_LITE_DYNAMIC",<br>      "volume": 3,<br>      "cost": 15<br>    }<br>  ]<br>}<br>``` |

### Response field

| Field | Type | Value | Description |
| --- | --- | --- | --- |
| `pricing_category` | String enum | `MARKETING_LITE_DYNAMIC` | Identifies Pricing Analytics data for Marketing Messages API max price traffic. |

## Template Analytics API

The request and response schema do not change. The `cost[].type` field has additive values that split spend between published-rate and max price traffic. Existing `amount_spent` and `cost_per_delivered` values continue to report totals across both pricing models.

| Before | Starting November 1 |
| --- | --- |
| ```<br>"cost": [<br>  {<br>    "type": "amount_spent",<br>    "value": 0.05<br>  },<br>  {<br>    "type": "cost_per_delivered",<br>    "value": 0.03<br>  }<br>]<br>``` | ```<br>"cost": [<br>  {<br>    "type": "amount_spent",<br>    "value": 0.05<br>  },<br>  { "type": "amount_spent_publish_rate", "value": 0.03 },<br>  { "type": "amount_spent_max_price", "value": 0.02 },<br>  {<br>    "type": "cost_per_delivered",<br>    "value": 0.03<br>  }<br>]<br>``` |

### New `cost[].type` values

| Value | Description |
| --- | --- |
| `amount_spent_publish_rate` | Amount spent on published-rate traffic. |
| `amount_spent_max_price` | Amount spent on max price traffic. |

## Pricing webhook

The webhook subscription and payload schema do not change. For max price messages, the existing `pricing.category` field returns the new value `marketing_lite_dynamic`. Published-rate traffic continues to return `marketing_lite`.

| Before | Starting November 1 |
| --- | --- |
| ```<br>"pricing": {<br>  "billable": true,<br>  "pricing_model": "PMP",<br>  "category": "marketing_lite",<br>  "type": "regular",<br>  "cost": {<br>    "amount": 0.0234,<br>    "currency": "USD"<br>  }<br>}<br>``` | ```<br>"pricing": {<br>  "billable": true,<br>  "pricing_model": "PMP",<br>  "category": "marketing_lite_dynamic",<br>  "type": "regular",<br>  "cost": {<br>    "amount": 0.0234,<br>    "currency": "USD"<br>  }<br>}<br>``` |

### Response field

| Field | Type | Value | Description |
| --- | --- | --- | --- |
| `pricing.category` | String enum | `marketing_lite_dynamic` | Identifies a Marketing Messages API message charged using max price. |

## Integration checklist

- Update invoice ingestion to recognize the `Max Price` price type and reconcile it separately from `List`.
- Update Pricing Analytics parsers to accept `MARKETING_LITE_DYNAMIC`.
- Update Template Analytics parsers and dashboards to use the split-cost values when a published-rate versus max price breakdown is required.
- Update webhook parsers to accept `marketing_lite_dynamic`.
- Preserve handling for existing values and total metrics.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *