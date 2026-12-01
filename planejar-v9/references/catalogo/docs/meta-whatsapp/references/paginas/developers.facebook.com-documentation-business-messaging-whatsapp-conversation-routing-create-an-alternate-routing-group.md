<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group -->
WhatsApp Business Platform

Was this helpful?

# Create an alternate routing group

Updated: Nov 3, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group.md)

Use an alternate routing group to apply different responders, escalation, and conversation visibility to selected phone numbers. Numbers outside the group continue to use your account-default routing. You can use a group to try a new routing configuration with an existing integration or with Meta Business Agent.

## Before you begin

You need:

- Access to manage the WhatsApp account in [Meta Business Suite⁠](https://business.facebook.com/settings/).
- An existing [Conversation Routing configuration](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/).
- At least two phone numbers on the account. The **Alternate Routing group** section does not appear for a single-number account.
- Integrations that are [ready for routed message delivery](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-for-conversation-routing/).

If you plan to assign Meta Business Agent, also follow [Prepare before enabling Meta Business Agent](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/prepare-before-enabling-meta-business-agent/). Creating an alternate routing group does not require choosing Meta Business Agent as a responder.

## Understand the group scope

An alternate routing group shares one configuration across its selected phone numbers. It overrides the account default for those numbers, including their primary responders, escalation partner, and standby visibility. Manage the existing group to change its membership or settings.

For example, select one of two phone numbers to try a different responder for **Customer sends a message**. The other number keeps the account default. Selecting both numbers instead replaces the account routing and removes the alternate group; see [Apply the settings to all numbers](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/#apply-to-all).

Saving a group changes routing for the selected numbers. The word “test” in the UI does not limit the configuration to test messages. For messaging entry points, the new primary receives messages when the thread is idle; an existing owner continues to handle an owned thread according to the [thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/). Call routing is separate from messaging ownership.

## Create or edit the group

The screenshots show an example account with two phone numbers. Use your own integrations and phone numbers.

1. Open [Meta Business Suite settings⁠](https://business.facebook.com/settings/) and select the business portfolio that owns the WhatsApp account.
2. Under **Accounts**, select **WhatsApp accounts**, then select the account whose routing you want to change.
3. In the account details, open **Conversation routing**. Review the current routing before you create or edit the group.

![Open the Conversation routing tab; choose Create in Alternate Routing group.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/888179850_1657834302741884_2724869844473909390_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=hP7fzYOpSrAQ7kNvwFkuQIi&_nc_oc=AdoRLOT4FCZaTfjUibc6SZPM7RboT7L0r8TWAkdP1WIKA22CXrfVP1V4cM-4j5YebMo&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQQzQO8NklBxTDjGBDC0HUSbG5dKEODsI9Vv2zgGo1wpVQ&oe=6B18BF5C)

4. In the **Alternate Routing group** section, click **Create** if a routing group has not been set up yet, otherwise click **Manage** to edit an existing group. The **Alternate Routing group** dialog opens.

![Create an Alternate Routing group; review the phone-number and routing controls.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/886726448_1657834329408548_8662656445517855240_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=l5GWgHRgt0oQ7kNvwEpsMZd&_nc_oc=AdqGWcbt2my34r3je8NXjNIresHGV66FpcoZXxqwVTsuUlPFn3v1on7x7HjQWFRpooc&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQSt993XZqSQA9l4ASsihRJA5kwXpRxZBPc38oCE3Z_fhg&oe=6B18ACF2)

5. In the dialog’s **Phone numbers** section, open the phone-number selector, use **Search** to find a number, and select the numbers that should use the alternate settings. Leave at least one number unselected to retain a separate group.

![Open Phone numbers and choose a subset of the account numbers.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/886726256_1657834339408547_5279812283389203329_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=PZEo4CanKpQQ7kNvwFWfun9&_nc_oc=AdqZuisKqy54NJPBaNYxjB-Z9FcWel2-C8FJmYv0xtO0lerFxJTwbHcThUSQ8jgN8SI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQQ2BNq0MefHTwvVw8fMUaUia9TKUGQSYPnn9HLfiYllKw&oe=6B18B073)

![One test phone number selected for the alternate routing group.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/888345521_1657834346075213_609400094946406720_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=DyBr-7iINWIQ7kNvwGadKSc&_nc_oc=AdrpDXyRBUTZV5SKsWkNnEcnit6EcX6_0HiMriaVzhCwItOdj0q0prtqHicV3kj_GyY&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQTUlqzpEafywaReRn2S5JoXHrRXd-9YNA0QhOeJUpMn_Q&oe=6B18BACE)

6. For each message-routing entry point, open its responder selector and choose who should respond. Review **Calls with customers** separately; changing a messaging responder does not require changing the call responder. For the settings and their meanings, see [Understand the routing settings](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#understand-the-routing-settings).

![Choose the assigned responder for a conversation type from the available partners.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/885667187_1657834349408546_6218715344980460966_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=j1XgS9mZQUAQ7kNvwH2Z7qc&_nc_oc=AdqR14vxghtAm9E1z_hlACY536T3gZGNGxKgFAnZ_ieN5XHbxjLe6LHhZX6Kh4rQWcE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQQIpG4ghJzV2fsNRFu8WFJdGjz7cShSHkI83hhgfjRE-Q&oe=6B189A31)

7. In **Thread control**, select the escalation partner that should receive handoffs. In **Conversation visibility**, select the integrations that should receive standby copies. These roles are separate from primary responder assignments; see [Thread control](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-control/) and [Standby partners](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/standby-partners/).

![Choose the partner allowed to take thread control for all conversations.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/884885162_1657834352741879_3344601006687899436_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=M1JQuuu5pEcQ7kNvwEXrty2&_nc_oc=AdoioZzhIvFa39eSDOjVTQr-q4PcxFIoqjh4A4Z5AON47y46vTr5mRtEEcrojufvm1c&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQTSeCM1_bsY0TfX0tYkRjJ3tSNzCLXRJfXS6ckm4PfKgA&oe=6B18AADE)

![Choose the partners allowed to view full conversations.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/875507376_1657834356075212_2802723311500870032_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=NNdZ8TtDGLgQ7kNvwHzpitT&_nc_oc=AdpnNiHbJJXicCUoV7hovCcOXcGJMrgEnajR3ps_nI6Opr9CpduPl_qMEVyLqmi1os4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQTClHP3vzVYJ3C_UD2zw4yyTVjR9YcozKz63BlM7Y1s9A&oe=6B1898E0)

8. Review the selected numbers and all routing assignments, then select **Save for 1 phone number** if you selected one number. The button label reflects the selected count. If a routing-change warning appears, review the affected integrations, then select **Update** to confirm.

![Review selected phone, message routing, thread control, and visibility; Save for 1 phone number.](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/888260074_1657834359408545_4760821993514524340_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ItA7fhV5cVYQ7kNvwE0fqMX&_nc_oc=Adr8JtACek-pHD4Ca-vqfaf2QqB1FjJFjovWaWNL3o26yudJ3Vl-j3-eN2wgBnKgkVQ&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQR3RG6jqtRTlm-NTjyooEi4l0wAy2nJkTgGcCPehm_W7g&oe=6B18B666)

9. Back in **Conversation routing**, the group shows **Active for 1 phone number** if you selected one number. Select **Manage** to reopen it and review the saved membership and settings.

![The saved Alternate Routing group is Active for 1 phone number; Manage reopens it.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/888505766_1657834362741878_4350706818053116445_n.png?_nc_cat=107&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ceKQPIyRAFAQ7kNvwGwnb_A&_nc_oc=AdoBPVBH98ghOYW6nfHa02QDhg1hq_Uhy6o0rubwZEQHrKTjDfN6_dUQlv2QPoV3FII&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQTNTHFFPnQVApqS0xcDeE-O4cQhzbPFXeMP5JSZKdwH3Q&oe=6B18B3E1)


If the save fails, read the error shown in Meta Business Suite. If a group exists, select **Manage** and check the saved settings before trying again. If no group was saved, select **Create** to retry setup.

## Verify message delivery

After saving:

1. Start a new conversation on a selected number through an entry point you changed. Confirm that the assigned responder receives the message and can respond.
2. Test a handoff to the escalation partner and standby delivery for each integration you selected. An integration needs the webhook subscriptions required for its role; assigning it in the UI does not subscribe its app.
3. Check a number outside the group to confirm that it still uses the account default.

Use an idle or new thread for the routing check. Sending a message in a thread already owned by another responder does not by itself test the new primary assignment. See [Thread lifecycle](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/thread-lifecycle/).

## Manage the group

In **Conversation routing**, select **Manage** in the **Alternate Routing group** section. Change the selected phone numbers or routing settings, then save for the selected count. All selected numbers use the group’s saved configuration; numbers you remove from the group return to the account default.

![Reopen the saved group to verify persisted phone selection and routing settings.](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/886609264_1657834369408544_6226629326778793678_n.png?_nc_cat=108&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=qc1hxFEvDm0Q7kNvwFi7vH3&_nc_oc=AdrP7HB_-nozKcsnFA_GfRH9FDVNtvSxF56prFmsn2k1FSTpT40HzkubTfFsPeOhCpA&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQQP90sfECshyaCXt7l5NbltIEYen0Z0jWYKJLkz1rndhA&oe=6B18B384)

Review a number’s effective routing again when you change group membership or the account default.

## Apply the settings to all numbers

Use this action when you want the alternate settings to become the account routing for every number.

1. Open the group’s **Manage** dialog.
2. In **Phone numbers**, select every number on the account.
3. Review the confirmation **Apply these settings to all N phone numbers**. Selecting every number replaces the current account routing and deletes the alternate routing group.

![Selecting every number requires confirmation and changes the action to Update routing for all numbers.](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/886937220_1657834366075211_900738112928468262_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=XP2b-thBFMsQ7kNvwF0jQ1N&_nc_oc=Adp_te9HDgs2zpzwJQrBplg2pajot8bXFPDZcawc3PqO9cSyHKDIXwhE3JB6s8is3-c&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=74dlzTSg8cUbVDpcbPlx-g&_nc_ss=7b289&oh=00_AQRJV0-FwFC7kg8jAr3egOcnNERXMMvhIldXIvTZBJA1Lg&oe=6B18BEBF)

4. Select the confirmation checkbox, then select **Update routing for all numbers**. Confirm any routing-change warning after reviewing the affected integrations.
5. Back in **Conversation routing**, review the updated account routing. The separate alternate group is no longer active. Repeat the [message-delivery checks](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/create-an-alternate-routing-group/#verify-message-delivery) for the affected numbers.

## Troubleshoot group setup

| Symptom | What to check |
| --- | --- |
| **Alternate Routing group** is missing. | A single-number account does not show the section. Review the existing routing configuration and your account access. For a single number, edit the account routing directly in [Get started](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/get-started/#path-e-review-or-edit-in-conversation-routing). |
| The save button is disabled. | Select at least one phone number and complete the required responder assignments. If every number is selected, also select the all-number confirmation checkbox. |
| Standby or escalation selections are missing. | Scroll within the **Alternate Routing group** dialog to **Thread control** and **Conversation visibility**. Check that the integrations you want to select are assigned to your account. |
| The expected responder does not receive a message. | Review the number’s group membership, the entry-point assignment, app subscriptions, and the current thread owner. See [Troubleshooting](https://developers.facebook.com/documentation/business-messaging/whatsapp/conversation-routing/troubleshooting/). |

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *