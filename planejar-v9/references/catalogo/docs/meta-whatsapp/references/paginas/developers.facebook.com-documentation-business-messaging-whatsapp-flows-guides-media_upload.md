<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload -->
WhatsApp Flows

Was this helpful?

# Media upload components

Updated: Apr 15, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload.md)

WhatsApp does not guarantee that data (such as images, videos, or documents) shared with you by your customers is non-malicious. Make sure to implement appropriate risk mitigations when processing such data (for example, using well-tested and up-to-date media and document processing libraries).

## Flow JSON components

Two components can be used to ask users to upload media:

- PhotoPicker: allows uploading media from camera or gallery
- DocumentPicker: allows uploading media from files or gallery

## PhotoPicker

Supported starting with Flow JSON version 4.0.

| Parameter | Description |
| --- | --- |
| `type`<br>**(required)** _string_ | PhotoPicker |
| `name`<br>**(required)** _string_ | Component’s name. Must be distinct among all components on a screen. |
| `label`<br>**(required)** _string_ | Header text for the component.<br>Dynamic "${data.label}" OR "${screen.<screen\_id>.data.label}"<br>Max length: 80 characters |
| `description`<br>_string_ | Body text for the component.<br>Dynamic "${data.description}" OR "${screen.<screen\_id>.data.description}"<br>Max length: 300 characters |
| `photo-source`<br>_enum_ | Specifies the source where the image can be selected from.<br>Values: {'camera\_gallery', 'camera', 'gallery'}<br>Default: 'camera\_gallery'<br>- camera\_gallery: user can select from gallery or take a photo<br>  <br>- gallery: user can select only from gallery<br>  <br>- camera: user can only take a photo |
| `max-file-size-kb`<br>_Integer_ | Specifies the maximum file size (in kibibytes) that can be uploaded.<br>Default value: 25600 (25 MiB) <br>Allowed range: \[1, 25600\] |
| `min-uploaded-photos`<br>_Integer_ | Specifies the minimum number of photos that are required.<br>This property determines whether the component is optional (set to 0) or required (set above 0).<br>Default value: 0 <br>Allowed range: \[0, 30\] <br>Note: Above limits apply if media files are sent to the endpoint via "data\_exchange" action. For images or documents sent as part of the response message, no more than 10 files can be attached. Additionally, the aggregated size of them cannot exceed 100 MiB. |
| `max-uploaded-photos`<br>_Integer_ | Specifies the maximum number of photos that can be uploaded.<br>Default value: 30 <br>Allowed range: \[1, 30\] <br>Note: Above limits apply if media files are sent to the endpoint via "data\_exchange" action. For images or documents sent as part of the response message, no more than 10 files can be attached. Additionally, the aggregated size of them cannot exceed 100 MiB. |
| `enabled`<br>_Boolean \| String_ | Specifies if user interaction is enabled on the component (true = enabled, false = disabled).<br>Dynamic "${data.is\_enabled}" OR "${screen.<screen\_id>.data.is\_enabled}"<br>Default: true |
| `visible`<br>_Boolean \| String_ | Specifies if the component is visible on the screen (true = visible, false = hidden).<br>Dynamic "${data.is\_visible}" OR ${screen.<screen\_id>.data.visible}"<br>Default: true |
| `error-message`<br>_String \| Object_ | Specifies errors when processing the images.<br>Dynamic “${data.error\_message}”<br>- String: specifies a generic error for the whole component.<br>  <br>- Object: specifies image specific errors. Only use with dynamic data as media id must be supplied.<br>  <br>The format for Object is the following:<br>{"media\_id\_1" : "error\_message 1", "media\_id\_2" : "error\_message 2"}<br>Check the \[endpoint handling\](#endpoint-media-handling) section below to find out more about the media ids. |

### Example

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

Upload photos

Please attach images about the received itemsAdd 1 to 10 photos. Max file size 10 MB.

Take photo

Submit

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload)

Note that the image selection behavior is mocked in this preview. The actual behavior on device will be similar to the image selection in WhatsApp chats.

### Limitations and restrictions

The table below outlines the constraints associated with the PhotoPicker component.

| Constraint | Validation error |
| --- | --- |
| `min-uploaded-photos` should not exceed `max-uploaded-photos` | “min-uploaded-photos” cannot be greater than “max-uploaded-photos” for PhotoPicker component ${component\_name}. |
| PhotoPicker cannot be initialized using Form `init-values` | Invalid value found for property at ${path}. “init-values” property should not contain a value for PhotoPicker component. |
| Only 1 PhotoPicker is allowed per screen | You can only have a maximum of 1 component of type PhotoPicker per screen. |
| Using both PhotoPicker and DocumentPicker components on a single screen is not allowed. | You can only have a maximum of 1 component of type PhotoPicker or DocumentPicker per screen. |
| The PhotoPicker is not allowed in the `navigate` action payload.<br>To access the component’s value from a different screen, you can use<br>[Global Dynamic Referencing](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#global-data). | The PhotoPicker component’s value is not allowed in the payload of the navigate action. |
| The PhotoPicker component is restricted to top-level usage within the payloads of the `data_exchange` or `complete` action.<br>Valid:<br>```<br>"on-click-action":<br>{<br>   "name": "data_exchange",<br>   "payload":<br>    {<br>      "media": "${form.photo_picker}"<br>    }<br>}<br>```<br>Invalid:<br>```<br>"on-click-action":<br>{<br>  "name": "data_exchange",<br>  "payload":<br>   {<br>    "media": {"photo": "${form.photo_picker}"}<br>   }<br>}<br>``` | The PhotoPicker can only be used as the value of a top-level string property in the action payload. |
| No more than 10 images or documents can be sent as part of the response message. | Additionally, the maximum aggregated size of attached images or documents cannot exceed 100 MiB. |

## DocumentPicker

Supported starting with Flow JSON version 4.0.

| Parameter | Description |
| --- | --- |
| `type`<br>**(required)** _string_ | DocumentPicker |
| `name`<br>**(required)** _string_ | Component’s name. Must be distinct among all components on a screen. |
| `label`<br>**(required)** _string_ | Header text for the component.<br>Dynamic "${data.label}" OR "${screen.<screen\_id>.data.label}"<br>Max length: 80 characters |
| `description`<br>_string_ | Body text for the component.<br>Dynamic "${data.description}" OR "${screen.<screen\_id>.data.description}"<br>Max length: 300 characters |
| `max-file-size-kb`<br>_Integer_ | Specifies the maximum file size (in kibibytes) that can be uploaded.<br>Default value: 25600 (25 MiB) <br>Allowed range: \[1, 25600\] |
| `min-uploaded-documents`<br>_Integer_ | Specifies the minimum number of documents that are required.<br>This property determines whether the component is optional (set to 0) or required (set above 0).<br>Default value: 0 <br>Allowed range: \[0, 30\] <br>Note: Above limits apply if media files are sent to the endpoint via "data\_exchange" action. For images or documents sent as part of the response message, no more than 10 files can be attached. Additionally, the aggregated size of them cannot exceed 100 MiB. |
| `max-uploaded-documents`<br>_Integer_ | Specifies the maximum number of documents that can be uploaded.<br>Default value: 30 <br>Allowed range: \[1, 30\] <br>Note: Above limits apply if media files are sent to the endpoint via "data\_exchange" action. For images or documents sent as part of the response message, no more than 10 files can be attached. Additionally, the aggregated size of them cannot exceed 100 MiB. |
| `allowed-mime-types`<br>_Array <string>_ | Specifies which document mime types can be selected. If it contains "image/jpeg", picking photos from the gallery will be available as well.<br>Default: Any document from the supported mime types can be selected<br>Supported values: <br>01. application/gzip<br>    <br>02. application/msword<br>    <br>03. application/pdf<br>    <br>04. application/vnd.ms-excel <br>    <br>05. application/vnd.ms-powerpoint <br>    <br>06. application/vnd.oasis.opendocument.presentation <br>    <br>07. application/vnd.oasis.opendocument.spreadsheet <br>    <br>08. application/vnd.oasis.opendocument.text <br>    <br>09. application/vnd.openxmlformats-officedocument.presentationml.presentation <br>    <br>10. application/vnd.openxmlformats-officedocument.spreadsheetml.sheet <br>    <br>11. application/vnd.openxmlformats-officedocument.wordprocessingml.document <br>    <br>12. application/x-7z-compressed <br>    <br>13. application/zip <br>    <br>14. image/avif <br>    <br>15. image/gif <br>    <br>16. image/heic <br>    <br>17. image/heif <br>    <br>18. image/jpeg <br>    <br>19. image/png <br>    <br>20. image/tiff<br>    <br>21. image/webp <br>    <br>22. text/plain <br>    <br>23. video/mp4 <br>    <br>24. video/mpeg<br>    <br>Note: some old Android and iOS OS versions don't understand all mime types above. As a result, a user might be able to select a file with a different mime type to the ones specified. |
| `enabled`<br>_Boolean \| String_ | Specifies if user interaction is enabled on the component (true = enabled, false = disabled).<br>Dynamic "${data.is\_enabled}" OR "${screen.<screen\_id>.data.is\_enabled}"<br>Default: true |
| `visible`<br>_Boolean \| String_ | Specifies if the component is visible on the screen (true = visible, false = hidden).<br>Dynamic "${data.is\_visible}" OR ${screen.<screen\_id>.data.visible}"<br>Default: true |
| `error-message`<br>_String \| Object_ | Specifies errors when processing the documents.<br>Dynamic “${data.error\_message}”<br>- String: specifies a generic error for the whole component.<br>  <br>- Object: specifies document specific errors. Only use with dynamic data as media id must be supplied<br>  <br>The format for Object is the following:<br>{"media\_id\_1" : "error\_message 1", "media\_id\_2" : "error\_message 2"}<br>Check the \[endpoint handling\](#endpoint-media-handling) section below to find out more about the media ids. |

### Example

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

Contract

Attach the signed copy of the contractMax file size 1 MB.

Upload document

Submit

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload)

Note that the document selection behavior is mocked in this preview. The actual behavior on device will be similar to the document selection in WhatsApp chats.

### Limitations and restrictions

The table below outlines the constraints associated with the DocumentPicker component.

| Constraint | Validation error |
| --- | --- |
| `min-uploaded-documents` should not exceed `max-uploaded-documents` | “min-uploaded-documents” cannot be greater than “max-uploaded-documents” for DocumentPicker component ${component\_name}. |
| DocumentPicker cannot be initialized using Form `init-values` | Invalid value found for property at ${path}. “init-values” property should not contain a value for DocumentPicker component. |
| Only 1 DocumentPicker is allowed per screen | You can only have a maximum of 1 component of type DocumentPicker per screen. |
| Using both PhotoPicker and DocumentPicker components on a single screen is not allowed. | You can only have a maximum of 1 component of type PhotoPicker or DocumentPicker per screen. |
| The DocumentPicker is not allowed in the `navigate` action payload.<br>To access the component’s value from a different screen, you can use [Global Dynamic Referencing](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#global-data). | The DocumentPicker component’s value is not allowed in the payload of the navigate action. |
| The DocumentPicker component is restricted to top-level usage within the payloads of the `data_exchange` or `complete` action.<br>Valid:<br>```<br>"on-click-action":<br>{<br>   "name": "data_exchange",<br>   "payload":<br>    {<br>      "media": "${form.document_picker}"<br>    }<br>}<br>```<br>Invalid:<br>```<br>"on-click-action":<br>{<br>  "name": "data_exchange",<br>  "payload":<br>   {<br>    "media": {"document": "${form.document_picker}"}<br>   }<br>}<br>``` | The DocumentPicker can only be used as the value of a top-level string property in the action payload. |
| No more than 10 images or documents can be sent as part of the response message. | Additionally, the maximum aggregated size of attached images or documents cannot exceed 100 MiB. |

## Handling media

### Endpoint

Media uploaded by the users is temporarily (up to 20 days) stored in WhatsApp CDN. Files are encrypted using AES256-CBC+HMAC-SHA256+pkcs7 cryptographic algorithms.

In your endpoint implementation, you must download, decrypt, and validate each media file.

Here’s a payload example for a photo or document.

```
"photo_picker":[{\
     "media_id": "790aba14-5f4a-4dbd-aa9e-0d75401da14b",\
     "cdn_url": "https://mmg.whatsapp.net/v/redacted",\
     "file_name": "IMG_5237.jpg"\
     "encryption_metadata": {\
       "encrypted_hash": "/QvkBvpBED2q2AHPIFuhXfLpkn22zj2kO6ggzjvhHv0=",\
       "iv": "5SHjLrrsfPXTSJTcbrVSkg==",\
       "encryption_key": "lPa4SXcWbk3sy2so3OxjyXmpV4aE6CcIKd+4byr5hBw=",\
       "hmac_key": "15l+E9Z5gcL15WH9OQ8GgK7VVCKkfbVigoSiM9djvGU=",\
       "plaintext_hash": "AOF2dHXVEpm9efk9udNy3R1cUJWnpjFwQKGBEdALqXI="\
     }]
```

#### Decrypting and validating media

The files stored in WhatsApp CDN contain the encrypted media and the first 10 bytes of the HMAC-SHA256 (concatenated at the end). For reference, `cdn_file = ciphertext & hmac10`.

Perform the following steps to decrypt the media:

1. Download `cdn_file` file from `cdn_url`
2. Make sure SHA256(`cdn_file`) == `enc_hash`
3. Validate HMAC-SHA256
   - Calculate HMAC with `hmac_key`, initialization vector (`encryption_metadata.iv`) and ciphertext
   - Make sure first 10 bytes == `hmac10`
4. Decrypt media content
   - Run AES with CBC mode and initialization vector (`encryption_metadata.iv`) on ciphertext
   - Remove padding (AES256 uses blocks of 16 bytes, padding algorithm is pkcs7). Call this `decrypted_media`
5. Validate the decrypted media
   - Make sure SHA256(`decrypted_media`) = `plaintext_hash`

## Response message (Cloud API)

Media can be received in the [response message webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/receiveflowresponse).

Here’s a truncated example using PhotoPicker (same structure for DocumentPicker)

```
{
    "nfm_reply": {
        // [... redacted ... ]
        "response_json": {
            "photo_picker": [\
                {\
                    "file_name": "IMG_5237.jpg",\
                    "mime_type": "image/jpeg",\
                    "sha256": "PqHgadp8cJ/N6mvAYGNMxhs9Ra5hbZFcctCtCClXsMU=",\
                    "id": "3631120727156756"\
                }\
            ],
            "flow_token": "xyz",
            "name": "John"
        }
    }
}
```

The media can be downloaded following the same [steps as for regular image and document messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#download-media).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *