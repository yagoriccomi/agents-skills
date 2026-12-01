<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/integration-patterns -->
WhatsApp Business Platform

Was this helpful?

# Integration Patterns

Updated: Nov 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/integration-patterns.md)

## Possible high-level approaches

| Approach | Number setup | Messaging partner responsibilities | Calling partner responsibilities | End business responsibilities |
| --- | --- | --- | --- | --- |
| **Messaging partner capable of calling** | Extend an existing messaging number for calling, or use a new number. | - Messaging partner reuses their app and subscribes it to calls webhooks. You can also create a new calling-specific app, but this is [not recommended](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/integration-patterns#single-app-vs-multiple-apps)<br>- Process calls webhooks and coordinate with real-time media infra<br>- Make calling-related Graph API calls similar to messaging Graph API calls | Not applicable because there is only a single partner involved. | - Enable and use calling<br>- Continue paying the partner, who now bills for calling usage |
| [**WhatsApp account model evolution (recommended)**](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution) | A single number independently operated by a messaging partner and a calling partner, each with their own lines of credit. | - Continue using the existing app and integration for messaging | - Subscribe your app to calls webhooks<br>- Host Embedded Signup on your website so clients can share their existing WhatsApp account and phone number with you<br>- Process calls webhooks and coordinate with your real-time media infrastructure<br>- Make calling-related Graph API calls | - Complete the calling partner’s Embedded Signup flow<br>- Share the existing WhatsApp account and phone number with the calling partner<br>- Keep the same phone number for messaging and calling |
| Exclusive calling partner | New number for calling | Not applicable because there is no messaging partner | - Calling partner hosts Embedded Signup (ES) on their website pointing to their own app<br>- Onboard the business through their ES flow<br>- Meta bills the business directly unless the calling partner extends their credit line to the business<br>- The calling partner and business determine their own billing arrangement | - Onboard using the calling partner’s ES flow<br>- Pay Meta directly unless the calling partner extends their credit line to you<br>  - This requires a direct payment relationship with Meta. Setting up this relationship may take several weeks<br>- If the calling partner extends their credit line to you, pay the calling partner |

## Integrating using a third party calling provider detailed design

The following logical architecture illustrates how to integrate WhatsApp Business Calling using a third party (3p) calling provider.

In this scenario, you would use the 3p vendor internally, and that 3p vendor would not be visible to Meta. This pattern is similar to any other SaaS service you may be using.

The diagram also illustrates how this architecture can be optionally extended to integrate with the SIP infrastructure on your side.

**Our terms disallow use of PSTN on _any_ leg of the WhatsApp call in the overall call flow.**

Even if you bridge WA call into the SIP world, you must ensure it still stays exclusively on VoIP and never touches the PSTN. SIP trunk by itself is not disallowed because technically a SIP trunk can be used without any PSTN at all.

![Architecture diagram showing WhatsApp Business Calling integration with third-party provider](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/565132736_1339318364593481_1182320683426712488_n.jpg?_nc_cat=110&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=-M6HsvhuJeoQ7kNvwEWKuNQ&_nc_oc=Adrf-Yd2qpp7-hnX4hWuiFf9na45xu9nwNzC0cRbt_Zeg5oKyxa7MtLbYQUvuytO36A&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=Hm31vhLh0v5YU8RniYa_Tg&_nc_ss=7b289&oh=00_AQRum5KiMV7dLPwUL64T9XJFNl38DLZ01utExwsdoaJQvQ&oe=6B18C318)

## Single app vs. multiple apps

This section covers guidelines and considerations for reusing your existing messaging app for calling vs. creating a new app specifically for Calling API features.

To integrate with the WhatsApp Calling API, you need to call [Graph API endpoints](https://developers.facebook.com/documentation/business-messaging/whatsapp/about-the-platform#whatsapp-cloud-api) and process Webhooks from Meta. This [requires you to have an app](https://developers.facebook.com/docs/development/create-an-app), and almost always, you should already have an app that is used for messaging.

You can reuse an existing app which is used for [Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/overview) and for a messaging use case.

In this setup, the Webhook Callback URI is the same for both message and call related webhooks, but the webhook payload can be used to distinguish between the two categories of functions (messaging and calling). Hence you can still forward Calling API specific webhooks to a calls related component from your main webhook business logic.

Reusing the same app offers the following benefits:

- Reduced operational overhead (for example, app review, ongoing maintenance)
- Simplified footprint on Meta
- Equality between the app used for Embedded Signup and the one used for invoking Graph APIs and receiving webhooks
- There would be no impact to existing functionality by reusing that app for calling. You need to ensure the webhook server gracefully handles calls-related webhooks.

Having separate apps is still supported, see the [Get Started FAQ](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/faq#getting-started-faq) for details.

## Multiple Messaging accounts on one phone number

A business phone number can have more than one Messaging account. When the access token you use for the Calling API has messaging access to more than one of them, include `messaging_account_id` so Meta knows which Messaging account a call belongs to:

- **Graph API:** Include `messaging_account_id` in the body of every [Calls API](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/reference) request for the call, such as `connect`, `pre_accept`, `accept`, `reject`, and `terminate`.
- **SIP:** Set the `x-wa-meta-messaging-account-id` header on the INVITE requests you send for business-initiated calls, on the `200 OK` you send for user-initiated calls, and on any BYE you send. See [Custom SIP headers](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/sip#custom-sip-headers).

[Learn more about Messaging accounts and calling](https://developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution/messaging#calling-api)

## Guidelines for media path integration

The WhatsApp Business Calling VoIP stack is designed to be compatible with WebRTC. However, to ensure smooth integration with the WhatsApp protocol, Meta restricts the supported functionalities. As a result, the following requirements and recommendations apply.

### Mandatory requirements

If any mandatory requirement is unmet, the call will fail. This failure can occur either during the call signaling phase, leading to a rejected call, or during the media packet decoding phase.

- Use only the supported codecs.
- For Opus, set the media clock rate to 48 kHz.
- For Opus, use a `ptime` of 20 ms.
- Audio must use a single SSRC. The Meta relay server overwrites the SSRC of all business audio packets to a fixed SSRC before these packets reach the WA client. WA clients handle only one audio source from their peers. Using multiple SSRCs causes undefined behavior. This undefined behavior includes severe media corruption, audio glitches, and likely total media failure.
- Set the DTMF clock rate to 8 kHz.

### Recommendations

While the following aspects are not mandatory, they are recommended to achieve high call quality and reliability.

- **ICE Process**
  - Our VoIP stack is ICE-LITE, so it is recommended that partners’ VoIP stack is ICE-FULL. ( [RFC 5245 Section 2.7⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdatatracker.ietf.org%2Fdoc%2Fhtml%2Frfc5245%23section-2.7&h=AUCBXDvTNI0_-ZbWvqmZvXH68QJ4Yb93EkMqJ67QAeK-tWM_JZIXsXUnmF-Sl-t3r0Xkca3bXF-1eEVMua-3QBSVc54HR5GEUglL0-i6-SHJgRgGk9rSjfrXe6fdzhRYd16Wd294FpyPuQ))
  - Partners’ VoIP stack should initiate the ICE process by sending STUN connectivity checks.
  - Partners’ VoIP stack should assume the ICE CONTROLLING role, as Meta will only assume the CONTROLLED role.
  - Use regular nomination instead of aggressive nomination. ( [RFC 5245 Section 8.1.1.2⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdatatracker.ietf.org%2Fdoc%2Fhtml%2Frfc5245%23section-8.1.1.2&h=AUCBXDvTNI0_-ZbWvqmZvXH68QJ4Yb93EkMqJ67QAeK-tWM_JZIXsXUnmF-Sl-t3r0Xkca3bXF-1eEVMua-3QBSVc54HR5GEUglL0-i6-SHJgRgGk9rSjfrXe6fdzhRYd16Wd294FpyPuQ))
  - Wait for the ICE process to complete before nominating the candidate and starting DTLS.
  - Do not switch the candidate in the middle of the call.
- **DTLS**
  - Use ECDH keys for the DTLS certificates to prevent packet fragmentation during transmission.
  - A partner should act as a DTLS client. ( [RFC 6347 Section 4.2⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fdatatracker.ietf.org%2Fdoc%2Fhtml%2Frfc6347%23section-4.2&h=AUCBXDvTNI0_-ZbWvqmZvXH68QJ4Yb93EkMqJ67QAeK-tWM_JZIXsXUnmF-Sl-t3r0Xkca3bXF-1eEVMua-3QBSVc54HR5GEUglL0-i6-SHJgRgGk9rSjfrXe6fdzhRYd16Wd294FpyPuQ))
- **Media**
  - WhatsApp might not always send the first RTP media packet. Your media server’s media egress should not wait for WhatsApp media ingress. If it does, there is a chance of deadlock where each side is waiting for the other to start media transmission.
- **Addressing Audio Clipping**
  - See [Audio clipping](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/troubleshooting#audio-clipping-issue-and-solution) for details.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *