<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices -->
WhatsApp Flows

Was this helpful?

# WhatsApp Flows best practices

Updated: Jun 28, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices.md)

These are guidelines to optimize both the WhatsApp Flows user and developer experience.

## Setup

### Flows shouldn’t be long

Users should enter flows aiming to complete a task as quickly as possible, with tasks taking no longer than 5 minutes to complete.

### Don’t have more than one task per screen

Screens with too many tasks may look messy and overwhelm the user. If the flow needs the user to complete multiple tasks, split them across several screens.

### Don’t use too many components per screen

Too many components will make your screens look messy and may overwhelm users. It will also take longer to load.

### Build for caching

Once a user has completed a screen and moves onto the next, their information will be cached. If there are too many components on a single screen and the user exits the flow, they will lose all of this information, which could be frustrating for users.

![Don't vs do comparison of a long booking form crammed onto one screen versus split across several screens](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/652277310_1459945522530764_4667306230082696048_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Aym1t__lfoAQ7kNvwGzKZzM&_nc_oc=Adq_7TnLFbMFA9WdlwCLlOoe05CYI46u--j9tH_j2kJyKaHexbMLszpArCum5IQUTGk&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQSQehVt-sW9XJUQz5QB5drXB1dJIgHvHYoodFYTFW0ewQ&oe=6B198271)

### Use flows without the endpoint where the data channel is not required

- Endpointless flows often offer better experience for consumers
- Endpointless flows are faster to build and integrate
- Endpointless flows allow for the dynamic data to be injected in them at the time of sending

### Only use endpoint powered flows, when the live data is required while user completes a flow - for example, for ticket booking.

- Prefer to make the first screen a data-channel-less to optimize flow opening
- Use an endpoint only for the specific screens which require it and use a navigate action otherwise

## Technical

### Latency

In order to achieve the best latency:

- Reduce the number of calls to third party platforms
- Use asynchronous calls to slow third party platforms
- Cache data to prevent re-fetching unchanged data

Requests to the WhatsApp Flows data endpoint time out after **10 seconds.**

### `flow_token` expiration management

Set flow token expiration to 2-3 days to give users more time to engage with flow messages after receiving them.

If that is not possible for security reasons, consider embedding a re-authentication mechanism in the flow, or set a user-friendly message for an [invalid flow token error](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/reference/error-codes#endpoint_error_codes) with the recommended action to receive a new flow message.

If you have a business requirement to limit the flow message flow time, the timing should start only once the flow message has been opened, which is when the data channel receives the `INIT` request.

## Design

### Call-to-actions (CTAs)

The CTA should always tell the user what will happen next or what task is being completed on each screen, for example **Confirm booking.**

![Don't vs do comparison of a 'Your details' screen with a vague 'Done' CTA versus a clear 'Confirm booking' CTA](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/651794737_1459945729197410_2240860389340405752_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=youK91uzBrwQ7kNvwHznwVD&_nc_oc=AdpHIBP-1is9WOa9SMUwGh53mLEtRzXOH3Fi71QPZGr0933V-VY8atLiel7KzdUSee4&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQQED-crNv1LtqsNEwDP5j-Mv0x-7t8X0Xsz0sB0dyJ04Q&oe=6B196EE5)

### Capitalization

Use sentence case on screen titles, headings, and CTAs. Use consistent capitalization throughout each flow.

![Don't vs do comparison of a booking details screen with inconsistent title-case labels versus consistent sentence case](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/650683262_1459945695864080_813175482456100048_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=vlJI-XXWRhoQ7kNvwHVii0Q&_nc_oc=AdpVCajsrPpNqAhQIH-1MVDIq2P0kfHtvFroOaRqlf9DeqLNNA3oRpm_5ORkzJT4GYg&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQRxS31CVY25yIDFuIFvrOdRUM3FXgfrB7JMXDr1c0AIJg&oe=6B197BA5)

### Emojis

Always consider the context of the content when using emojis, such as:

- Are they appropriate to use?
- Will they add to the content?
- Do they reflect the business brand?

### Error handling

- Communicate errors clearly to the user, including what has happened and how to resolve it.
- Make sure validation rules are clearly communicated, such as if a user tries to enter a password that is not long enough.
- If the flow is exchanging data with your endpoint and a screen becomes invalid (for example, appointment booking), take the user back to the previous screen rather than ending the flow.

![Don't vs do comparison of vague form error messages versus errors that explain how to fix the input](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/651763608_1459945499197433_5530225472011935941_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=s7HUrxjyfdIQ7kNvwGdUo6q&_nc_oc=AdoCCYkva67Uamy3L9BHPRlVdYCdpnvtdwC1HmxITJwgA0XWWYWta_ovXQxxQ3JQrsI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQTKv_M9H5BzjFUMMdkRzDcAPzKvqYFNlrTlaxEJnPMgEQ&oe=6B1971E4)

### Diverging flows

If you need to create a sub flow for certain use cases (for example, a forgot password flow), limit it to a maximum of 3 screens and always take the user back to the main flow and task at hand.

![Three-screen reset password sub flow from Login to email entry to reset link sent, returning to login](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/653853743_1459945649197418_4892987482333801249_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=zFDBligYIh0Q7kNvwHpeE3M&_nc_oc=Adpt-KP26JWbCGU8p9VD8q0wEpN0S7G1x-GbG9qcBnS7BpaRvlgxk9oKs4lUoppDSOk&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQTEpeWbwzyvz8PFM_RrizRSlYV9KpidTGiVW6kh0Ed_Bw&oe=6B195ED3)

### Form quality

- Always use the right components for specific actions, for example use the date picker to capture DOB.
- If an input requires a lot of text, use the text area component and not the text input.
- Questions and form labels must provide full clarity on what it is asking the user.
- Forms or questions should be logically ordered, for example, first name, last name, and so on.
- Make non-critical fields optional.

![Sign up form annotated with the component used for each field: text, password, date picker, email, and text area](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/650262846_1459945529197430_4164859470529278961_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=baY3TzeOqDMQ7kNvwFpaiHA&_nc_oc=AdquIrjWO7MoAygny4DxVn4rrXqzWhDjZL23KFuhvw_z6dkC8Rr9YaAKHBI0NB3ONBA&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQR8rpCVhaAbDSJfDKyNXFAWMArkZLSrW7T6LcQzZhthvw&oe=6B1982A3)

### Formatting

Ensure that any information is correctly formatted for context, for example currency symbols, phone numbers, and dates.

### Grammar and spelling

- Always check the content in your flows before publishing.
- Ensure you use consistent spelling and capitalization for certain terms.
- Check your grammar such as ensuring sentences use full-stops.

### Helper text

Helper text should provide clarity for users, for example, the correct format for a phone number, date input, or email address.

![Create account screen with helper text under the ID, password, and date of birth fields explaining each input](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/653708488_1459945645864085_8384520835334405020_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ByZDw7bM7u4Q7kNvwFpsgr-&_nc_oc=Adq87aox4LXj1DDqAFtLlMo1UXWiXwBgjO_Rx2kZLvo_JVmIaSadDTIQFEOr9Sc0bXQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQTuEtQ8uYHiD176lRIQ6Vc6QvjD0EqJJICnOuWWu-xEiQ&oe=6B196A0D)

### Initiation flow

#### The chat should provide clarity

Users will choose to open a flow based on the clarity of the initiation messages. The exchange should feel conversational, providing context and clear task-focused actions for the user.

#### Users want to complete a task

The CTA must match the message content. It should be short and concise, telling the user what task they can expect to complete by opening the flow.

#### There should be no surprises

The first screen of the flow should mirror the action of the CTA. Any deviations from the task at hand will result in a bad experience for the user, resulting in them closing the flow.

![WhatsApp chats with clear task-focused CTAs that open flows matching the initiation message, such as 'Book a table'](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/653700264_1459945642530752_4315354198930332437_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7J3TDE4QvaoQ7kNvwHSK16V&_nc_oc=AdoJpNnM4RGC5aimLroLGvXgFA5hZDsljLVyDb67aB8YWnoi0XU-sMU3B25pCifhF14&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQT8gCeebh_eNVyPuYqm4GkIZ5rL6iUCQ4KMvxwvPJU6JA&oe=6B196B55)

### Login screens

Some flows may need login screens to complete tasks. However, there are factors to consider when including them in your flows.

#### Use only when necessary

Including a login screen may discourage some users, so try to only use them when absolutely necessary. If you do need one, set the expectations for users so it doesn’t come as a surprise.

#### Orientation within flow

Research has shown that login screens may confuse users within flows. Some people thought screens would take them to an external page, outside of WhatsApp. This may result in users losing track of where they are within the flow.

#### Users need to see the benefit of logging in

The placement of login screens is key. If they are too early in the flow, users will not be motivated to continue. Showing the benefits upfront will make users want to complete the flow. Aim to make the login screen one of the last steps before completion.

### Navigation

- Always set expectations for how long it will take to complete a task, for example, “It should only take a few minutes to complete.”
- Help the user know where they are in the flow by using short, concise action-oriented screen titles, such as “Book appointment.”
- Use screen titles to show progress where possible, for example, “Question 1 of 3.”
- End the flow with a summary screen, especially if there have been multiple steps, so users can review and complete the task with clarity.

### Opt-in

- It should be clear what the user is consenting to.
- You should try to include a “Read more” CTA which links to the relevant information, for example, Terms and Conditions.

![Sign up screen with a Terms and Conditions opt-in checkbox and 'Read more' link opening the full terms screen](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/651719810_1459945465864103_6134028857871079489_n.png?_nc_cat=109&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=zIfjSKcK2TsQ7kNvwEtlv1H&_nc_oc=Adry-T-mokfj1Wm4BnXJNk0y8iaUSruqDdsENk_wBZtfF7rkIsYO_do43tyEdZSfsiI&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQQ2DO_KEftF1hPpIV7T-J6-XqVj82mKXA_0Jx7jGT3Urg&oe=6B195791)

### Options and lists

- Keep it simple; use no more than 10 options per screen.
- Only use dropdown options when there are 8 or more options.
- Use a radio button if there is only one selection to make.
- Use checkboxes if the user can select multiple options.
- Always make the option at the top of the list the default selection.

### Termination flow

#### Set expectations

The last screen should clearly tell the user what will happen when they end the flow. They will also want confirmation of their actions. Sending a summary message should make the user feel reassured.

#### Keep the size of the completion payload minimal

Include only user-input data in the Flow’s completion payload, and keep the payload size to a minimum. Avoid leveraging the completion payload to send base64 images.

#### Confirm flow completion

Respond to the user with a message when they submit a Flow. These messages should provide the user with information about next steps, and who they can get in touch with if they have any questions or if they want to edit or cancel a task.

As of Flows version 5.1, upon submitting a Flow, a user will be able to access a summary of their submitted data via the Flow response message UI. By default, all user-input data is included in the response message, with the exception of [text entry fields of type password and passcode](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#textinput). Businesses have the option to specify which data fields contain sensitive information by leveraging the `sensitive` property. These fields will not appear in the response message. For more details on how to configure sensitive fields, please refer to our [documentation](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson#additional-information-on-sensitive-fields).

### Trust and support

- The business logo (profile photo) should be simple and identifiable in the footer so the user knows and trusts the flow.
- Add a CTA within your flow that enables your users to get in touch when needed. This can also be done in follow-up messages once the user has completed the flow.

![Don't vs do comparison of a login footer with an unclear business name versus a recognizable verified business logo](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/652218479_1459945489197434_2048823773378475966_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=08n7Dq9szJoQ7kNvwHpfc2M&_nc_oc=AdpCit8ymMlNGXIWAekDINX8xpLMNpXTEjhurHaeutiyqfhjL-zoYRYMLUiycH2K-2I&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=BsA-aCtV51nLVgLfP1LfmQ&_nc_ss=7b289&oh=00_AQSE6-QuSpjgRJCiQB2XI5S5rraSUo-g3JiBXReP2LFrew&oe=6B194F44)

### Writing content

- Make sure your content follows a simple, clear hierarchy using a heading, body, and captions

- Do not repeat content unnecessarily, for example:

  - “Complete registration”
  - “Complete registration below”

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *