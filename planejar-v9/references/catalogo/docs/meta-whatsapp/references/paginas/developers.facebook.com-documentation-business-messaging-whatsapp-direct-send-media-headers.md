<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers -->
WhatsApp Business Platform

Was this helpful?

# Media message headers

Updated: Jul 31, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/media-headers.md)

Interactive Direct Send messages can include a media header in addition to a text header. Supported header types are `text`, `image`, `video`, and `document`.

The header `type` field determines which media object is required:

| Header type | Required object | Object fields |
| --- | --- | --- |
| `text` | `text` | `text` (header string) |
| `image` | `image` | At least one of `link` or `id` |
| `video` | `video` | At least one of `link` or `id` |
| `document` | `document` | At least one of `link` or `id`; optional `filename` |

For each media header, you must provide at least one of:

- `link` — a public URL to the media file.
- `id` — a media handle (`<MEDIA_ID>`) for media already uploaded to WhatsApp.

## Image header

```
"header": {
  "type": "image",
  "image": {
    "link": "<IMAGE_LINK>",
    "id": "<MEDIA_ID>"
  }
}
```

## Video header

```
"header": {
  "type": "video",
  "video": {
    "link": "<VIDEO_LINK>",
    "id": "<MEDIA_ID>"
  }
}
```

## Document header

Document headers additionally accept a `filename`:

```
"header": {
  "type": "document",
  "document": {
    "link": "<DOCUMENT_LINK>",
    "id": "<MEDIA_ID>",
    "filename": "<FILENAME>"
  }
}
```

## Related

- [Supported message types](https://developers.facebook.com/documentation/business-messaging/whatsapp/direct-send/supported-message-types)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *