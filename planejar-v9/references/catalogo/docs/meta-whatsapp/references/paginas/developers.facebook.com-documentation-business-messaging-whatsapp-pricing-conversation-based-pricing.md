<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing -->
WhatsApp Business Platform

Was this helpful?

# Conversation-based pricing (Deprecated)

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing.md)

**Deprecated** — This document describes conversation-based pricing, which was replaced by per-message pricing on July 1, 2025. It remains available for developers who have historical billing data from the conversation-based pricing period. For current pricing, see [Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing).

This document explains how conversation-based pricing works on the WhatsApp Business Platform.

Charges are applied per conversation, not per individual message sent or received.

Conversations are 24-hour message threads between you and your customers. They are opened and charged when messages you send to customers are delivered. The criteria that determines when a conversation is opened and how it is categorized is explained below.

Businesses are responsible for reviewing the category assigned to their approved templates. Whenever a template is used, a business accepts the charges associated with the category applied to the template at time of use.

## Conversation categories

Conversations are categorized with one of the following categories:

- **Marketing** — Enables you to achieve a wide range of goals, from generating awareness to driving sales and retargeting customers. Examples include new product, service, or feature announcements, targeted promotions/offers, and cart abandonment reminders.
- **Utility** — Enables you to follow-up on user actions or requests. Examples include opt-in confirmation, order/delivery management (for example, delivery update); account updates or alerts (for example., payment reminder); or feedback surveys.
- **Authentication** — Enables you authenticate users with one-time pass codes, potentially at multiple steps in the login process (for example, account verification, account recovery, integrity challenges).
- **Service** — Enables you to resolve customer inquiries.

Marketing, utility, and authentication conversations can only be opened with template messages. Service conversations can be opened with any type of message other than a template message.

See [Message Types](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#message-types) to learn more about the various types of messages you can send to customers.

## Opening conversations

Conversations are opened when you send a message to a customer under the following conditions.

### Marketing, Utility, and Authentication Conversations

When you send an approved marketing, utility, or authentication template to a customer, we check if an open conversation matching the template’s **category** already exists between you and the customer. If one exists, no new conversation is opened. If one does not exist, a new **conversation of that category** is opened, lasting 24 hours.

For example:

- **Hour 0:** You send a targeted promotion (marketing [template message](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview)) to a customer. No open marketing conversation exists between you and the customer, so a marketing conversation lasting 24 hours is opened.
- **Hour 4:** The customer completes an order on your site, so you send them an order confirmation (utility template message). No open utility conversation exists between you and the customer, so a utility conversation lasting 24 hours is opened.
- **Hour 10:** You send a shipment confirmation (utility template message) to the customer. An open utility conversation already exists between you and the customer, so a new utility conversation is not opened.

To learn more about template categories and how to choose an appropriate category when creating templates, see [Template Categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization).

For additional examples, see our [pricing explainer PDF](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F350685135_631521772182777_716278591301876804_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DbMsy_TUCcC8Q7kNvwFyo2u4%26_nc_oc%3DAdra4dL7k9VyrW-BOgkmJemM0cBwhj74TRU_usV_m3fqfID3DlSpMdEsTUSKeUd6S2w%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQQII2WZpVBpTFKVpQODd6C81Ogc57a8vUoD0WnxOQ7-CQ%26oe%3D6B045C90&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw).

### Service conversations

Service conversations are now free. This change does not affect how service conversations are opened.

A service conversation is opened when any message other than a template message is delivered to your customer and no open conversation of **any category** exists between you and the customer.

Note that a [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) must exist between you and the customer before you can send them a non-template message.

For example:

- **Hour 0:** You send a targeted promotion (marketing template) to a customer. No open marketing conversation exists between you and the customer, so a marketing conversation lasting 24 hours is opened.
- **Hour 4:** The customer messages you. This opens a customer service window between you and the customer, allowing you to send them any type of message for the next 24 hours.
- **Hour 5:** You send an interactive list message to the customer. An open conversation already exists between you and the customer (a marketing conversation in this case), so a service conversation is not opened.
- **Hour 24:** The marketing conversation expires.
- **Hour 25:** The 24-hour customer service window is still open, so you send a second text message to the customer. No open conversation exists between you and the customer anymore, so a service conversation is opened, lasting 24 hours.
- **Hour 26:** The 24-hour customer service window is still open, so you send a third text message to the customer. An open service conversation already exists between you and the customer, so a new service conversation is not opened.

For additional examples, see our [pricing explainer PDF](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F350685135_631521772182777_716278591301876804_n.pdf%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DbMsy_TUCcC8Q7kNvwFyo2u4%26_nc_oc%3DAdra4dL7k9VyrW-BOgkmJemM0cBwhj74TRU_usV_m3fqfID3DlSpMdEsTUSKeUd6S2w%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQQII2WZpVBpTFKVpQODd6C81Ogc57a8vUoD0WnxOQ7-CQ%26oe%3D6B045C90&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw).

## Customer Service Windows

See [Customer Service Windows](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).

## Conversation duration

Marketing, utility, authentication, and service conversations last 24 hours unless closed by a newly opened [free-entry point conversation](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing/#free-entry-point-conversations).

Free-entry point conversations last 72 hours.

## Multiple conversations

It is possible to have multiple open conversations between you and a customer. This can happen in the following situations:

- An open marketing, utility, or authentication conversation exists between you and a customer and you send them a template message of a different category within 24 hours.
- An open service conversation exists between you and a customer and you send them a template message within 24 hours.

## Free Tier conversations

As of November 1, 2024, you can open an unlimited number of service conversations at no charge. See [Free Service Conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/conversation-based-pricing) to learn more.

## Free Entry Point conversations

A free entry point conversation is opened if (1) a customer using a device running Android or iOS (the desktop and web clients are not supported) messages you via a [Click to WhatsApp Ad⁠](https://www.facebook.com/business/help/447934475640650/) or [Facebook Page Call-to-Action⁠](https://www.facebook.com/help/977869848936797) button and (2) you respond within 24 hours. If you do not respond within 24 hours, a free entry point conversation is not opened and you must use a template to message the customer, which opens a marketing, utility, or authentication conversation, per the category of the template.

The free entry point conversation is opened as soon as your message is delivered and lasts 72 hours. When a free entry point conversation is opened, it automatically closes all other open conversations between you and the customer, and no new conversations will be opened until the free entry point conversation expires.

Once the free entry point conversation is opened, you can send any type of message to the customer without incurring additional charges. However, you can only send non-templates messages if there is an open customer service window between you and the customer.

For example, if the customer messages you via a Click to WhatsApp Ad at 10am and you respond via a template message at 10pm the same day:

- The free entry point conversation starts at 10pm and lasts 72 hours.
- You can send template messages at no charge in those 72 hours.
- You can send non-template messages until 10am the next day, at which point the [customer service window](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows) closes, as it is independent of the free entry point conversation (if the customer messages you again, however, it opens another 24-hour customer service window in which you can send any type of message).

## Rates

Rates vary based on conversation category and country/region rate. You can download the rate card below that corresponds to your Messaging account’s currency to see our rates by country/region for each conversation category.

These rates apply for any conversation opened on or after June 1, 2023 at 12:00 AM, based on Messaging account time zone.

### Rate Cards

These rate cards represent the current rates on our platform.

- [Rates in USD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F488548499_1171612161004324_55612467351100312_n.csv%3F_nc_cat%3D111%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DbsDA8hqjqCcQ7kNvwE64BpK%26_nc_oc%3DAdonneSBjDg2i6kvFPWwYM5wzK_JWlFGBd6ZLs4p5EeK5igGkS_Jh_sN0v2yIlHHKbE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQR6B60T4ZRniYHy8mKsAHlQ1SgMC5f-ov8iOYqJTnFRNQ%26oe%3D6B04398F&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)
- [Rates in INR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F487824680_1091145839722631_1669566641969332666_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DpPWAdwfmVggQ7kNvwHp5N54%26_nc_oc%3DAdrLeeXdld4yfiA7rV81NMDeYpcTBEidbkE0sBifWiL-P7iWbTPj8YtYe4Qp7-GWZEs%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQTYBp98wUijbwG3Fyy5Yrnxfpj4XDhFHJMcKlrXQcXukA%26oe%3D6B044FF4&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)
- [Rates in IDR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F487922265_2064407927393143_2707471833597803937_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DOeYEbpq290EQ7kNvwHNwHG8%26_nc_oc%3DAdosq5PyD2ZBKS6NVZK2wIjuzaXFg8XY4v56l82olmDOP6lMDhNvVmoFK7X-z1KyONU%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQRdM8of-pCFMvT4Lr045ZD6f0JKu4LTzMu0qzMrsPxLsA%26oe%3D6B043AAA&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)
- [Rates in EUR](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax7-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F487823906_2411534455881440_2846910812011875203_n.csv%3F_nc_cat%3D110%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dd8DoukNFkFAQ7kNvwE8ijGQ%26_nc_oc%3DAdpXeaTGT5sSgHBgERXIdacdhYJlnpzHS-74_h8KoK4CFoEP8zKYV6T6whV3TsqaJ_4%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax7-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQSuPRukVyBuAaTjYckU7-sphRG77TQIOl-SUuMxwVJWIA%26oe%3D6B043C52&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)
- [Rates in GBP](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F487967306_962284482744376_932505914283994051_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3DTpgmiayJpfMQ7kNvwHvbHAJ%26_nc_oc%3DAdpai8VSmF9WseGR1C-ipk2_sD8AcYhr0LHMO_lTVV1PNFWIm5hNQ9kxuACE-Pp_urE%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQTp31Ql80fpXEB_xXs1B28SXHUMXxWM5VNafEX-GRDNFQ%26oe%3D6B0440AB&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)
- [Rates in AUD](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-1.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F487931440_1489088359143806_5504887697981709499_n.csv%3F_nc_cat%3D106%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3D6aaYlgSLNowQ7kNvwHBHJTg%26_nc_oc%3DAdrqegvvGBgJW84VVxyRzJWG1CcHkbhbqqovmGaGQ8COkIjhMEak3QtxsgxUZslAxkw%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-1.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQTEiZJYHuj-Bh2l-0tneOX5WBZnnhka2lvPOTQoeucItw%26oe%3D6B04510D&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)

### Authentication-International rates

Starting June 1, 2024, we are introducing authentication-international rates. See [Authentication-International Rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) to learn about these rates and if they apply to you.

Effective April 1, 2025, we are lowering our authentication-international rates in Egypt, Nigeria, Pakistan and South Africa, as part of continued efforts to ensure our prices are on-par with alternate channels.

### Marketing Messages API for WhatsApp pricing

Per-message pricing is coming to Marketing Messages API for WhatsApp. Starting July 1, 2025, Cloud API marketing rates will apply to messages sent via Marketing Messages API for WhatsApp.

Marketing Messages API for WhatsApp has different pricing. View the [Marketing Messages API for WhatsApp pricing document](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) for details.

### WhatsApp Business Calling API pricing

The WhatsApp Business Calling API has different pricing. View the [Calling API pricing document](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/pricing) for details.

### Updates to rate cards

As announced in June 2024, we may update rates up-to-quarterly. For marketing, updates are to reflect demand and the value these messages deliver. For utility and authentication, our objective is to price on-par with alternate channels.

To support these efforts, we have made the following updates:

- **Effective April 1, 2025**

  - Lowered [authentication-international pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Nigeria, Pakistan, and South Africa.
- **Effective February 1, 2025**

  - Lowered [authentication pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.

  - Added [authentication-international pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/authentication-international-rates) for Egypt, Malaysia, Nigeria, Pakistan, Saudi Arabia, South Africa, and the United Arab Emirates.
- **Effective November 1, 2024**

  - [Service conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#service-conversations) are now free for all businesses, including via AI-enabled conversational experiences.
- **Effective October 1, 2024**

  - Updated [pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates) in India, Saudi Arabia, the United Arab Emirates, and the United Kingdom.
- **Effective August 1, 2024**

  - Lowered utility conversation [pricing rates](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing#rates).

### Country calling codes

Charges for conversations are based on the country of the user’s phone number. We rely on your customer’s country calling code and network prefix (area code) to determine their country. The table below shows how we map country codes to countries or regions. If a country is not listed below, it maps to Other.

| Markets | Calling Code<br>(and network prefix if applicable) |
| --- | --- |
| Countries<br>Argentina<br>Brazil<br>Chile<br>Colombia<br>Egypt<br>France<br>Germany<br>India<br>Indonesia<br>Israel<br>Italy<br>Malaysia<br>Mexico<br>Netherlands<br>Nigeria<br>Pakistan<br>Peru<br>Russia<br>Saudi Arabia<br>South Africa<br>Spain<br>Turkey<br>United Arab Emirates<br>United Kingdom | 54<br>55<br>56<br>57<br>20<br>33<br>49<br>91<br>62<br>972<br>39<br>60<br>52<br>31<br>234<br>92<br>51<br>7<br>966<br>27<br>34<br>90<br>971<br>44 |
| North America<br>Canada<br>United States | 1<br>1 |
| Rest of Africa<br>Algeria<br>Angola<br>Benin<br>Botswana<br>Burkina Faso<br>Burundi<br>Cameroon<br>Chad<br>Republic of the Congo (Brazzaville)<br>Eritrea<br>Ethiopia<br>Gabon<br>Gambia<br>Ghana<br>Guinea-Bissau<br>Ivory Coast<br>Kenya<br>Lesotho<br>Liberia<br>Libya<br>Madagascar<br>Malawi<br>Mali<br>Mauritania<br>Morocco<br>Mozambique<br>Namibia<br>Niger<br>Rwanda<br>Senegal<br>Sierra Leone<br>Somalia<br>South Sudan<br>Sudan<br>Swaziland<br>Tanzania<br>Togo<br>Tunisia<br>Uganda<br>Zambia | 213<br>244<br>229<br>267<br>226<br>257<br>237<br>235<br>242<br>291<br>251<br>241<br>220<br>233<br>245<br>225<br>254<br>266<br>231<br>218<br>261<br>265<br>223<br>222<br>212<br>258<br>264<br>227<br>250<br>221<br>232<br>252<br>211<br>249<br>268<br>255<br>228<br>216<br>256<br>260 |
| Rest of Asia Pacific<br>Afghanistan<br>Australia<br>Bangladesh<br>Cambodia<br>China<br>Hong Kong<br>Japan<br>Laos<br>Mongolia<br>Nepal<br>New Zealand<br>Papua New Guinea<br>Philippines<br>Singapore<br>Sri Lanka<br>Taiwan<br>Tajikistan<br>Thailand<br>Turkmenistan<br>Uzbekistan<br>Vietnam | 93<br>61<br>880<br>855<br>86<br>852<br>81<br>856<br>976<br>977<br>64<br>675<br>63<br>65<br>94<br>886<br>992<br>66<br>993<br>998<br>84 |
| Rest of Central & Eastern Europe<br>Albania<br>Armenia<br>Azerbaijan<br>Belarus<br>Bulgaria<br>Croatia<br>Czech Republic<br>Georgia<br>Greece<br>Hungary<br>Latvia<br>Lithuania<br>Moldova<br>North Macedonia<br>Poland<br>Romania<br>Serbia<br>Slovakia<br>Slovenia<br>Ukraine | 355<br>374<br>994<br>375<br>359<br>385<br>420<br>995<br>30<br>36<br>371<br>370<br>373<br>389<br>48<br>40<br>381<br>421<br>386<br>380 |
| Rest of Western Europe<br>Austria<br>Belgium<br>Denmark<br>Finland<br>Ireland<br>Norway<br>Portugal<br>Sweden<br>Switzerland | 43<br>32<br>45<br>358<br>353<br>47<br>351<br>46<br>41 |
| Rest of Latin America<br>Bolivia<br>Costa Rica<br>Dominican Republic<br>Ecuador<br>El Salvador<br>Guatemala<br>Haiti<br>Honduras<br>Jamaica<br>Nicaragua<br>Panama<br>Paraguay<br>Puerto Rico<br>Uruguay<br>Venezuela | 591<br>506<br>1 (809, 829, 849)<br>593<br>503<br>502<br>509<br>504<br>1 (658, 876)<br>505<br>507<br>595<br>1 (787, 939)<br>598<br>58 |
| Rest of Middle East<br>Bahrain<br>Iraq<br>Jordan<br>Kuwait<br>Lebanon<br>Oman<br>Qatar<br>Yemen | 973<br>964<br>962<br>965<br>961<br>968<br>974<br>967 |
| Other<br>All other countries | Varies by country |

The information in the table above is also available in a CSV file:

- [Country Calling Codes and Regional Rate Mapping CSV](https://l.facebook.com/l.php?u=https%3A%2F%2Fscontent-lax3-2.xx.fbcdn.net%2Fv%2Ft39.8562-6%2F707377568_2441499556255499_4243576156394679530_n.csv%3F_nc_cat%3D102%26_nc_map%3Durlgen_bucketless%26ccb%3D1-7%26_nc_sid%3Db8d81d%26_nc_ohc%3Dcy9aCoJzl3sQ7kNvwF_5oUt%26_nc_oc%3DAdrdH_iIuQmH5P376Mu4Fl4J_to40ioJxpfv_KrKHw8Aotpn2A0zC0jV2XGiyffI4w0%26_nc_zt%3D14%26_nc_ht%3Dscontent-lax3-2.xx%26_nc_gid%3DIs-ZEgngZfd6oE52A8UvHA%26_nc_ss%3D7b289%26oh%3D00_AQR33sfiKJCBsQAFRRo1Fd12T5RS68XQOO2sjkad6tb-ug%26oe%3D6B043F17&h=AUAb4wGsfLY_mUdbq3-GURKrBQgpZMoTcP5u1fAbuajveu8w3YRGYXPharKVlUCXcMFU7ckIARmL-2RmLN-CoukO5JL_v0lGiitgN351NStyCQsmzS5dYQBgwnnCDPA4zMRXFx_RML20Qw)

## Webhooks

Pricing information is included in all message webhooks. See:

- Cloud API: [Message Status Updates](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status)
- On-Premises API (deprecated): Message Status Updates

## Billing

Billing and billing-related actions are handled through the Meta Business Suite. See [About Billing For Your WhatsApp Business Account⁠](https://www.facebook.com/business/help/2225184664363779) for more information.

## Marketing Messages API for WhatsApp

If you are using the Marketing Messages API for WhatsApp, such usage is subject to Marketing Messages API for WhatsApp pricing. See the [Marketing Messages API for WhatsApp pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing) document for pricing information and rate cards.

## See also

- [Conversations](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages)
- [About Billing For Your WhatsApp Business Account⁠](https://www.facebook.com/business/help/2225184664363779)
- [Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)
- [Template Categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization)
- [Sending messages with Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *