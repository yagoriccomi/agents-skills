<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging -->
WhatsApp Flows

Was this helpful?

# Testing and Debugging Flows

Updated: Jul 2, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging.md)

WhatsApp Flows provides multiple options for developers to test and debug their flows before publishing.

To test and verify that a flow works as expected, you can use:

- [Interactive preview](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging#test-flow-using-the-interactive-preview)
- [Draft flow message](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging/#send-draft-flow-to-your-device)

To debug any issues with the flow, developers can use:

- [Action tab in the Flow Builder](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging/#debug-flow-actions-using-the-actions-section-of-the-builder)
- [Endpoint health check](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/testingdebugging/#debug-endpoint-configuration-and-encryption-setup-using-health-check)

## Test flow using the interactive preview

![Interactive preview of a WhatsApp Flow in the Flow Builder Preview section](https://scontent-atl3-1.xx.fbcdn.net/v/t39.2365-6/641418964_1445181697340480_7309697148052643154_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=0NXahz2_nc4Q7kNvwE6Yshu&_nc_oc=Adr28tlTgop7Huuu2wHnZDdbcf40kMpJTapLBnxN72kpbdCW1QfC_86E86dvywZvI_8&_nc_zt=14&_nc_ht=scontent-atl3-1.xx&_nc_gid=j-1gyKzEXZXGgLzo7_socw&_nc_ss=7b289&oh=00_AQS982LEPBShxWIjJLEObQgLIk6bx7vx6Mj9mS4slDeY8Q&oe=6B18BC40)

Interactive preview lets you test the flow throughout the development process. Interactive preview triggers the same actions as the real device would, and if the flow has an endpoint configured, the flow sends encrypted requests to the endpoint. To start interactive preview:

1. Navigate to the [Flows page in WA Account Manager⁠](https://business.facebook.com/wa/manage/flows/) and click on any Flow.

2. Trigger the interactive preview by clicking on the settings menu in the **Preview** section of the Flow Builder and enabling the **Interactive mode** toggle.

3. In the modal that appears, select the phone number, enter any string as **Flow token** and choose how to **Request data on first screen**.


You can now interact and complete the flow in the preview. The Flow Builder logs each action in the **Actions** tab at the bottom of the editor where you can see more details. If the Flow is using an endpoint, each `data_exchange` action will trigger the request to the endpoint. The **Actions** tab also shows the full request and response.

## Send draft flow to your device

![Draft Flow message on a device showing the draft-mode warning banner](https://scontent-atl3-1.xx.fbcdn.net/v/t39.2365-6/644354673_1445181780673805_7011494971436207321_n.jpg?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=wfFykFlT4ssQ7kNvwE27mr0&_nc_oc=Adrg01np3uahAJ0g7kfy6b6QBSyLq5WgsV7lVcg1zcEq7TMxxN_Q3Nz9eG_9aFF_2PE&_nc_zt=14&_nc_ht=scontent-atl3-1.xx&_nc_gid=j-1gyKzEXZXGgLzo7_socw&_nc_ss=7b289&oh=00_AQTqsFvsoZmjVeAGJFpSjOmvgOck7iswK_07gOX2yd5Tnw&oe=6B18BAD6)

Before you publish your flow you can also send it and test it on a real device. Flow messages sent in draft mode show a warning banner on the device. Once a Flow is published, the device no longer shows this warning.

Ensure you first send a message from your test device to the sender number. This is to make sure that you are within the 24-hour customer service window to receive the message. Learn more about [customer service windows](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages#customer-service-windows).

1. Navigate to the [Flows page in WA Account Manager⁠](https://business.facebook.com/wa/manage/flows/) and click on any Flow in _Draft_ state.

2. In the Flow Builder select **three dot** menu in the top right corner of the screen and select **Send** option.

3. In the modal select **Sender number** from the list. As the **Recipient phone number**, enter the phone number of your test device.

4. Enter any string as a **Flow token** (learn more about the [`flow_token` parameter](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#interactive-parameters)), select the **Request Data option** (learn more about [providing data for the first screen](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#interactive-parameters)) and click on **Send**.


You should receive a message with a Flow attached to your device and be able to test the Flow.

Draft messages can also be [sent via API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow#interactive-parameters) by setting `mode` parameter to `draft`.

## Debug flow actions using the Actions section of the Builder

![Actions tab at the bottom of the Flow Builder code editor listing logged Flow actions](https://scontent-atl3-2.xx.fbcdn.net/v/t39.2365-6/641500520_1445181784007138_6514310903295791856_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=WJ8Ys3XraicQ7kNvwGTZWhz&_nc_oc=AdrgKI20B5MVKsTQd8v95yy0VUcAQSCjHpZP4LxO96Rd-G8ynrfG69PEHaejzMlRYgg&_nc_zt=14&_nc_ht=scontent-atl3-2.xx&_nc_gid=j-1gyKzEXZXGgLzo7_socw&_nc_ss=7b289&oh=00_AQR2uyV_rewFfpMPXbDPVti2YqpZTFasswh-VdbdngXKxg&oe=6B18C306)

When you enable the Interactive preview, the Flow Builder logs each Flow action in the Actions tab at the bottom of the code editor.

**Flows without endpoint**

For Flows without an endpoint the Actions tab shows:

- `navigate` actions including any data passed between the screens
- `back` action when the user clicks the back button
- `complete` action with the full payload submitted at the Flow completion

**Flows with endpoint**

For Flows with an endpoint the Actions tab shows all the actions:

- `init` action with initial data returned by the endpoint
- `navigate` actions including any data passed between the screens
- `data_exchange` actions with HTTP status code, the unencrypted request sent to the endpoint, and the unencrypted response received from it.
- `back` action when the user clicks the back button
- `complete` action with the full payload submitted at the Flow completion

## Debug endpoint configuration and encryption setup using health check

![Endpoint health check results in the Flow Builder showing configuration, reachability, encryption, and payload checks](https://scontent-atl3-2.xx.fbcdn.net/v/t39.2365-6/641631141_1445181750673808_1340548174965317536_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=RDELjWc-Cw0Q7kNvwHH2eII&_nc_oc=AdrqG8xmbVTw4y3YEoDsw_xsoAg-LhopvdPQfAQm4rwRIRMREgAiKGae0Ekja9tNt4M&_nc_zt=14&_nc_ht=scontent-atl3-2.xx&_nc_gid=j-1gyKzEXZXGgLzo7_socw&_nc_ss=7b289&oh=00_AQQ3hGzWG6J0tOwuvh3CTnmPZd9oL1aNBg-MDLSz45pikg&oe=6B18C51C)

The health check allows users to verify that the endpoint health check ping request and encryption are working correctly.

Endpoint health check is accessible from the Flow Builder, from the three dot menu in the top right corner of the screen. Select **Setup** under the **Endpoint** section. In the modal select **Health check** step and click the **Run Check** button to trigger the check.

Health check triggers a ping against the provided endpoint URI and if there’s an error, the health check returns detailed error and resolution information.

It detects various issues such as:

- _Missing/incorrect configuration_: It checks whether all the pre-requisites are set up correctly. For example, it checks whether the public key is uploaded, or whether the endpoint URI is set.
- _Endpoint not being reachable or responding correctly_: It checks whether the provided endpoint URI is reachable from the internet, whether it is responsive, and whether it returns the expected status code.
- _Encryption_: It checks whether the response is encrypted, whether it is encrypted with the correct key, and whether it is base64 encoded.
- _Payload_: It checks whether the response payload is as expected.

## See also

See following reference guides for additional information:

- [List of all Flow error codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/reference/error-codes)
- [Endpoint Error notification request](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#error_notification_request)

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *