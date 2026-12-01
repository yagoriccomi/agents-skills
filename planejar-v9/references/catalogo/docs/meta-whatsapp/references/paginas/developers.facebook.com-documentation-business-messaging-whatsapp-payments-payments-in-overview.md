<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/overview -->
WhatsApp Business Platform

Was this helpful?

# Payments API — India

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/overview.md)

The Payments API enables you to accept payments from your customers through all UPI apps installed on their devices and other payment methods such as cards, NetBanking, and wallets via WhatsApp.

Depending on the integration mode you choose, you either:

- Send invoice (`order_details`) messages to your customers, then get notified about payment status updates through webhook notifications, or
- Send a message template containing a payment link from your payment gateway, which WhatsApp renders as a native payment card with in-app checkout.

## Compare the integration models

The integration model you use depends on your payment gateway and how much integration work you want to take on. The three models differ in the following ways:

1. **UPI Intent and Payment Links Mode**: Bring your own payment gateway. You can use this mode with any payment gateway that supports [UPI Intent generation](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/upi-intent/dynamic-vpa) or [payment links](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/payment-links). Payment links are currently available on a limited-access basis.
2. **[Payment Gateway Deep Integration Mode](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg)**: Currently supported for Razorpay, PayU, Billdesk, and Zaakpay only.
3. **[Enhanced Payment Links (EPL) Mode](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/enhanced-payment-links)**: Send payment links from Razorpay, PayU, or Cashfree in a message template, and WhatsApp renders them as a native payment card with in-app checkout. No backend, reconciliation, or callback changes are required. Available for Razorpay; PayU and Cashfree require allowlisting.

| User experience | UPI Intent and Payment Links Mode | Payment Gateway Deep Integration Mode | Enhanced Payment Links (EPL) Mode |
| --- | --- | --- | --- |
| **Native support for “Other payment methods”**<br>For example: NetBanking, cards, wallets | ❌<br>Alternative: Send payment links | ✅ | ✅<br>Through the payment gateway’s hosted checkout page in an in-app browser |
| **Native support for UPI Intent** | ✅ | ✅ | ✅ |
| **Payment status shown in chat** | ❌<br>You must send an `order_status` message | ✅ | ✅<br>The payment card updates automatically on payment completion or expiry |

| Integration features | UPI Intent and Payment Links Mode | Payment Gateway Deep Integration Mode | Enhanced Payment Links (EPL) Mode |
| --- | --- | --- | --- |
| **Refunds from WhatsApp APIs** | ❌ | ✅ | ❌<br>Issue refunds through your payment gateway |
| **Payment Status from WhatsApp webhooks** | ❌ | ✅ | ❌<br>Payment status comes from your payment gateway’s existing callbacks |
| **Supported payment gateways** | Any payment gateway that supports UPI Intent generation or payment links | Razorpay, PayU, Billdesk, and Zaakpay | Razorpay, PayU, and Cashfree |
| **Message type** | `order_details` interactive message or order details template | `order_details` interactive message or order details template | Message template with one dynamic URL button |

## Prerequisites for integration

1. **Essential Payments APIs are available at SP/TP** (UPI Intent and Payment Links Mode and Payment Gateway Deep Integration Mode only)
2. **Access to merchant order trigger APIs / CSVs** needed to trigger an order. (for example, amount, goods, or service details)
3. **Access to payment posting APIs** needed to close an order (for example, ticket generation APIs to create tickets once payment is received)

### Payment Gateway Deep Integration mode

1. **Find out payment gateway account owner**: This authorizes linking the account to Meta Business Suite.

### UPI Intent and Payment Links mode

1. **Find out VPA IDs, MCC, and PC** for your business from the merchant’s payment gateway (UPI Intent only).
2. **Access to payment gateway API docs**:

   - UPI Intent S2S calls
   - Payment link creation API
   - Webhook configuration for payment status

### Enhanced Payment Links mode

1. **Supported payment gateway account**: An active production account with Razorpay, PayU, or Cashfree.
2. **Allowlisting (PayU and Cashfree only)**: Share your Messaging account ID, a sample payment link, and your preferred payment gateway with your Solution Partner or Meta representative. Razorpay doesn’t require allowlisting.
3. **Compliant message template**: Exactly one dynamic URL button whose prefix matches your payment gateway’s link format. See [template requirements](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/enhanced-payment-links#template-requirements).
4. **Direct payment gateway links**: Links must be active, from the production environment, and not wrapped under your own domain or redirected.

## Example use cases and features needed

| Use case | Essential feature set | Recommended mode |
| --- | --- | --- |
| **Buying Tickets**<br>For example: Metro, bus, event tickets | - [Order Details Message](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg#step-1)<br>- [Payment Status Webhook/API](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg#step-2--receive-webhook-about-transaction-status)<br>- Order Status Message<br>- [Refund](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg#step-6) | Payment Gateway Deep Integration Mode, or UPI Intent and Payment Links Mode if your payment gateway isn’t supported |
| **Payment Reminders**<br>For example: Bill payments, subscription renewals, insurance renewals | - [Order Details Template](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/orderdetailstemplate)<br>- [Payment Status Webhook/API](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg#step-2--receive-webhook-about-transaction-status)<br>- Order Status Message<br>- [Refund](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/pg#step-6) | Enhanced Payment Links Mode for the fastest launch, or Payment Gateway Deep Integration Mode if you need refunds and payment status from WhatsApp |
| **Upgrading existing payment links**<br>For example: Invoices, loan EMIs, or cash-on-delivery to prepaid conversion links that you already send over SMS, email, or WhatsApp | - [Message template with a dynamic URL button](https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/enhanced-payment-links#template-requirements)<br>- Payment gateway webhooks (unchanged) | Enhanced Payment Links Mode |

## Support

- In case you run into an issue, reach out to [direct support⁠](https://business.facebook.com/direct-support/). Make sure to choose the correct case type: **“WaBiz: Business Payments API”** so you get a faster resolution.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *