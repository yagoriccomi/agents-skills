<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages -->
WhatsApp Business Platform

Was this helpful?

# Audio messages

Updated: Nov 4, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages.md)

On March 17th, 2026, voice messages will start receiving a [“played” status webhook](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/status) the first time a WhatsApp user plays a voice message shared by the business.

You can use Cloud API to send voice messages and basic audio messages.

## Voice messages

A voice message (sometimes referred to as a voice note, voice memo, or audio) is a recording of one or more persons speaking, and can include background sounds like music. Voice messages include features like automatic download, profile picture, and voice icon. These features are not available with basic audio messages. If the user sets voice message transcripts to **Automatic**, the message includes a text transcription.

![WhatsApp voice message with play icon, waveform graphic, profile image with voice icon, and transcribed text](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/562379210_2249057198900177_5743647093897895635_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=TAlLxP5IE08Q7kNvwGf6U0b&_nc_oc=Adp4AIw8vn4f_iaryxRjNt_VkYy_dM8PytqXSpW240gEZpGcgfQnqwB6lYhoBCOH04M&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=qwSEXQ6kRj31chsCGulhDg&_nc_ss=7b289&oh=00_AQTzKfHhz0DzJUbXl0xXvob20YAWe4lClILvW1GfScICpg&oe=6B18274C)

- Voice messages require .ogg files encoded with the **OPUS** codec. If you send a different file type or a file encoded with a different codec, voice message transcription will fail.
- The play icon will only appear if the file is 512KB or smaller, otherwise the WhatsApp client replaces it with a download icon (a downward facing arrow).
- The message displays your business’s profile image with a microphone icon.
- The text transcription appears if the user has enabled **Automatic** [voice message transcripts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F241617298315321%2F&h=AUDhSyxr5a6ii7Ehm4Cpm_6WvIFn9BLv5LTBXflpi5HYFVtG7vuBaRHekXUj79s46gEDMxXN6xVPsI1IVJN0CaqkxiL4mMuN-pjzId0bHwxATjhR7riZU0OwjHU-p8m3wb8jzH0oS3sg_w). If the user has set voice message transcripts to **Manual**, the text “Transcribe” will appear instead, which will display the transcribed text once tapped. If the user has set voice message transcripts to **Never**, no text will appear.

## Basic audio messages

Basic audio messages display a download icon and a music icon. When the WhatsApp user taps the play icon, the user manually downloads the audio message for the WhatsApp client to load and then play the audio file.

![WhatsApp basic audio message showing a download icon, playback bar, and music icon](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/561815849_2827972817396551_127160148973074084_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=alXoalm8NZwQ7kNvwE-SMpD&_nc_oc=Ado-rJrLGftUf7QG8a1m3lfp5Qg1-BtSOiWlsyjvixv2b0VS7Lu0InOf7vsY5EK3EPQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=qwSEXQ6kRj31chsCGulhDg&_nc_ss=7b289&oh=00_AQRAE4VZeqQCE0kRi_ruKEZw_GtX4TCAaOc-cNrLqSH-nA&oe=6B182CA0)

- The WhatsApp client replaces the download icon with a play icon if the WhatsApp user has enabled [auto-download⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F366146522333492%2F&h=AUDhSyxr5a6ii7Ehm4Cpm_6WvIFn9BLv5LTBXflpi5HYFVtG7vuBaRHekXUj79s46gEDMxXN6xVPsI1IVJN0CaqkxiL4mMuN-pjzId0bHwxATjhR7riZU0OwjHU-p8m3wb8jzH0oS3sg_w) for audio media and conditions for auto-download are met (for example, connected to wi-fi).
- If you send a .ogg file encoded with the OPUS codec as a basic audio message, the WhatsApp client replaces the music icon with a microphone icon. In addition, if the user has enabled **Automatic** or **Manual** [voice message transcripts⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Ffaq.whatsapp.com%2F241617298315321%2F&h=AUDhSyxr5a6ii7Ehm4Cpm_6WvIFn9BLv5LTBXflpi5HYFVtG7vuBaRHekXUj79s46gEDMxXN6xVPsI1IVJN0CaqkxiL4mMuN-pjzId0bHwxATjhR7riZU0OwjHU-p8m3wb8jzH0oS3sg_w), a text transcription or the text “Transcribe” will accompany the message.

## Request syntax

Use the [Messages API](https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api#post-version-phone-number-id-messages) to send an audio message to a WhatsApp user.

```
curl 'https://graph.facebook.com/<API_VERSION>/<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer <ACCESS_TOKEN>' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "<WHATSAPP_USER_PHONE_NUMBER>",
  "type": "audio",
  "audio": {
    "id": "<MEDIA_ID>", <!-- Only if using uploaded media -->
    "link": "<MEDIA_URL>", <!-- Only if using hosted media (not recommended) -->
    "voice": <IS_VOICE?> <!-- Only include if sending voice message -->
  }
}'
```

## Request parameters

| Placeholder | Description | Example Value |
| --- | --- | --- |
| `<ACCESS_TOKEN>`<br>_String_ | **Required.**<br>[System token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#system-user-access-tokens) or [business token](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens#business-integration-system-user-access-tokens). | `EAAA...` |
| `<API_VERSION>`<br>_String_ | **Optional.**<br>Graph API version. | v27.0 |
| `<IS_VOICE?>`<br>_Boolean_ | **Optional.**<br>Set to `true` if sending a [voice message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages#voice-messages). Voice messages must be Ogg files encoded with the **OPUS** codec.<br>To send a [basic audio message](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/audio-messages#basic-audio-messages), set to `false` or omit entirely. | `true` |
| `<MEDIA_ID>`<br>_String_ | **Required if using uploaded media, otherwise omit.**<br>ID of the [uploaded media asset](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media). | `1013859600285441` |
| `<MEDIA_URL>`<br>_String_ | **Required if using hosted media, otherwise omit.**<br>URL of the media asset hosted on your public server. For better performance, we recommend using `id` and an [uploaded media asset ID](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/media#upload-media) instead. | `https://www.luckyshrub.com/media/ringtones/wind-chime.mp3` |
| `<WHATSAPP_BUSINESS_PHONE_NUMBER_ID>`<br>_String_ | **Required.**<br>WhatsApp business phone number ID. | `106540352242922` |
| `<WHATSAPP_USER_PHONE_NUMBER>`<br>_String_ | **Required unless you use `recipient`.**<br>WhatsApp user phone number. | `+16505551234` |
| `<BSUID>`<br>_String_ | **Optional.**<br>WhatsApp user’s [business-scoped user ID (BSUID)](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids) or parent BSUID. To send to a BSUID instead of a phone number, replace the `to` property with `recipient` and set it to this value. If you include both `to` and `recipient`, `to` is used. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid). | `US.13491208655302741918` |

## Supported audio formats

| Audio Type | Extension | MIME Type | Max Size |
| --- | --- | --- | --- |
| AAC | .aac | audio/aac | 16 MB |
| AMR | .amr | audio/amr | 16 MB |
| MP3 | .mp3 | audio/mpeg | 16 MB |
| MP4 Audio | .m4a | audio/mp4 | 16 MB |
| OGG Audio | .ogg | audio/ogg (OPUS codecs only; base audio/ogg not supported; mono input only) | 16 MB |

The most common errors associated with audio files are mismatched MIME types (MIME type doesn’t match the file type indicated by the file name) and invalid encoding for Ogg files (OPUS codec only). If you encounter an error when sending a media file, verify that your audio file’s MIME type matches its extension and is a supported type. For Ogg files, use the OPUS codec for encoding.

## Example request

Example request to send an audio message using an uploaded media ID.

```
curl 'https://graph.facebook.com/v27.0/106540352242922/messages' \
-H 'Content-Type: application/json' \
-H 'Authorization: Bearer EAAJB...' \
-d '
{
  "messaging_product": "whatsapp",
  "recipient_type": "individual",
  "to": "+16505551234",
  "type": "audio",
  "audio": {
    "id" : "1013859600285441",
    "voice": true
  }
}'
```

## Example response

A successful request to send an audio message returns the following response.

```
{
  "messaging_product": "whatsapp",
  "contacts": [\
    {\
      "input": "+16505551234",\
      "wa_id": "16505551234"\
    }\
  ],
  "messages": [\
    {\
      "id": "wamid.HBgLMTY0NjcwNDM1OTUVAgARGBI1RjQyNUE3NEYxMzAzMzQ5MkEA"\
    }\
  ]
}
```

If you send the message using `recipient`, the `contacts` object returns the BSUID in `input` and `user_id`, and omits `wa_id`. If `recipient` is a parent BSUID, `contacts` contains only `input`. See [Send to a BSUID](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#send-to-a-bsuid).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *