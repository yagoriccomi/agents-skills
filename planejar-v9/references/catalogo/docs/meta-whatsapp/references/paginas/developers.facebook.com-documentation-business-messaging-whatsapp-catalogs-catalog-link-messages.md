<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-link-messages -->
WhatsApp Business Platform

Was this helpful?

# Catalog link messages

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/catalog-link-messages.md)

You can send a link to your entire product catalog by assembling a wa.me link and including it in a standard [text message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#text-messages). When sending a text message, you can use the optional `preview_url` set to `true` to have the message render a set of product catalog thumbnails of any URL in the message `body` string.

Note that if you [disable the catalog](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/set-commerce-settings#enable-disable-catalog), wa.me links and the **View Catalog** button in catalog link messages display an **Invalid catalog link** message when tapped.

To assemble a wa.me link, append your business phone number, including country code, to the end of the following string:

```
https://wa.me/c/
```

For example:

```
https://wa.me/c/15555455657
```

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *