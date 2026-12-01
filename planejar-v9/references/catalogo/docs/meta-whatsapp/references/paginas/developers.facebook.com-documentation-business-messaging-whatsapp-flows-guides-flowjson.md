<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson -->
WhatsApp Flows

Was this helpful?

# Flow JSON

Updated: Mar 24, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson.md)

Use Flow JSON to define your Flow’s user experience.

To visualize the complete user experience, use the Builder. The Builder emulates the entire Flow experience and can be updated on the fly. To navigate to the Builder:

1. [Choose your business⁠](https://business.facebook.com/)
2. Click on **All tools** in the left side navigation
3. Open [WhatsApp Manager⁠](https://business.facebook.com/wa/manage/) and select your Messaging account
4. On the left side navigation, go to **Account tools** \> **Flows**

See this [list of templates](https://developers.facebook.com/docs/whatsapp/extensions/reference/templates) you can build with Flow JSON.

## Introduction

Flow JSON enables businesses to create workflows in WhatsApp by accessing the features of WhatsApp Flows using a custom JSON object developed by Meta.

These workflows are initiated, run, and managed entirely inside WhatsApp. They can include multiple screens, data flows, and response messages.

Flow JSON consists of the following sections:

| Flow JSON Section | Description |
| --- | --- |
| Screen Data Model | Commands to define static types that power the screen. |
| Screens | Used to compose layouts using standard UI library components. |
| Components | Individual building blocks that make up a screen (text fields, buttons, and so on). |
| Routing Model | Defines the rules for the screen by limiting the possible state transition. For example, developers can define that from Screen 1 you can only transition to Screen 2 and 3, but not Screens 4 and 5. These rules are used during server / client side payload validations. |
| Actions | Special type of syntax to invoke pre-defined logic on the client. Allowed actions are: `navigate`, `data_exchange`, or `complete`. From Flow JSON version 6.0 and later, `open_url`, and `update_data`, is also allowed. |

### Top-level Flow JSON properties

Flow JSON has several required and optional properties that are used in the process of compilation and validation of the Flow.

#### Required properties

- `version` \- represents the version of Flow JSON to use during the compilation. For supported versions, see the [list of versions](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/changelogs#currently-supported-versions).

- `screens` \- represents an array or screen as part of the user experience. This is like a set of different pages on your website.


#### Optional properties

- `routing_model` \- represents a routing ruling system. The routing model is generated automatically if your Flow doesn’t use a Data Endpoint. If it does, the validation system will ask you to provide a routing model.

- `data_api_version` \- represents the version to use during communication with the WhatsApp Flows Data Endpoint. The current value is `3.0`. If flow uses the data-channel capability, the validation system will ask to provide this property.


- `data_channel_uri` \- represents the URL of the WhatsApp Flows Data Endpoint. If a Flow uses the data-channel capability, the validation system will ask to provide this property.

`data_channel_uri` is not supported by Flow JSON as of version `3.0`. For Flow JSON `3.0`, configure the URL of your Flow Data Endpoint using the `endpoint_uri` field provided by the [Flows API](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowsapi).

```
{
 "version": "2.1",
 "data_api_version": "3.0",
 "routing_model": {"MY_FIRST_SCREEN": ["MY_SECOND_SCREEN"] },
 "screens": [...],
 "data_channel_uri": "https://example.com"
}
```

```
{
 "version": "3.1",
 "data_api_version": "3.0",
 "routing_model": {"MY_FIRST_SCREEN": ["MY_SECOND_SCREEN"] },
 "screens": [...]
}
```

## Screens

Screens are the main unit of a Flow. Each screen represents a single node in the state machine you define. These properties then make up the Flows screen property model:

```
"screen" : {
  "id": string,
  "terminal": ?boolean,
  "success": ?boolean,
  "title": ?string,
  "refresh_on_back": ?boolean,
  "data": ?object,
  "layout": object
}
```

### Required properties

- `id` \- unique identifier of the screen which works as a page url. SUCCESS is a reserved keyword and should not be used as a screen id.

- `layout` \- associated screen UI Layout that is shown to the user. Layout can be predefined or it can represent a container with fully customizable content built using WhatsApp Flows Library.


### Optional properties

- `terminal` (optional) - the business flow is the end state machine. It means that each Flow should have a terminal state where the experience is terminated and the Flow is completed. Multiple screens can be marked as terminal. It’s mandatory to have a Footer component on the terminal screen.

- `data` (optional) - declaration of dynamic data that fills the components field in the Flow JSON. It uses JSON Schema to define the structure and type of the properties. Below you can find the simple example.


```
{
  "data": {
    "first_name": {
      "type": "string",
      "__example__": "John"
    }
  }
}
```

- `title` (optional) - screen level attribute that is rendered in the top navigation bar.

- `success` \- (optional, only applicable on terminal screens) - Defaults to `true`. A Flow can have multiple terminal screens with different business outcomes. This property marks whether terminating on a terminal screen should be considered a successful business outcome.

- `refresh_on_back` (optional, and only applicable for Flows with a Data Endpoint) - Defaults to `false`. This property defines whether to trigger a data exchange request with the WhatsApp Flows Data Endpoint when using the back button while on this screen. The property is useful when you need to reevaluate the screen data when returning to the previous screen (example below).

- `sensitive` \- (optional, only applicable for Flows version 5.1 and above) - Defaults to an empty array. When a Flow is completed, users will see a new message UI, which can be clicked and users will be able to view the responses submitted by them. This array contains the names of the fields in the screen that contain sensitive data, and should be hidden in the response summary for the consumers.


### Additional information on `refresh_on_back`

Given a simple Flow example with the following screens:

1. User chooses an `Appointment Type`.
2. User selects `Appointment Time`.
3. User `Confirms` an appointment.

The user may navigate back from the confirmation page to re-select an appointment time. By using the `refresh_on_back` property in the `Confirmation` screen’s definition, you can control whether to refresh the list of available times, or to reload the previously shown list.

#### refresh\_on\_back=false (default)

If `refresh_on_back=false`, when the user goes back to the `Appointment Time` screen, the Flow does not request the Flow Data Endpoint. The screen loads with the previously provided data and the user’s prior input. This is the preferred behavior in most cases, because it avoids a roundtrip to the Flow Data Endpoint and reduces load time for the user.

![Flow diagram for refresh_on_back=false: navigating back loads the Appointment Time screen with prior data](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/651784578_1459945582530758_2544451265645226695_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=KxHU2MDk2HIQ7kNvwGNVe_-&_nc_oc=AdqJTbxg2VR6WzeErmr_ZzdbqKjRaYKBBQdvwGjFIXERaksTX1BVRBvI0m5qo2quwBU&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=iR3YKk2PlkaFry2AZDvZTA&_nc_ss=7b289&oh=00_AQTZCe341aycFxFyxjgi6yGeGmNOI-2JE1NXIgMBeIUQOA&oe=6B197C58)

#### refresh\_on\_back=true

If, however, you need to revalidate or update the data for the screen, set `refresh_on_back=true` on the screen from which the back action is triggered (the `Confirmation` screen in this example). Once the user navigates back to the `Appointment Time` screen, the Flow sends a request to the Flow Data Endpoint and displays the screen with the data from the response.
![Flow diagram for refresh_on_back=true: navigating back calls the Flow Data Endpoint to re-render the Appointment Time screen](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/653707212_1459945505864099_712685222023683778_n.png?_nc_cat=106&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=blDOTMrHGDYQ7kNvwEzFAHE&_nc_oc=AdoKeRvX2SRN2x7LUkAzyfO69R4wLJ7F46JMixN3hWy0Ye0KAvNCq6UXuad2z09xdj0&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=iR3YKk2PlkaFry2AZDvZTA&_nc_ss=7b289&oh=00_AQSr9rBgX0GU9-LHmUoUkaXOB-B-Nm_dTK7ujeMSDduGFA&oe=6B197521)

#### Flow Data Endpoint request payload in case of `refresh_on_back=true`

The complete payload structure is [defined here](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/implementingyourflowendpoint#data_exchange_request) \- in this case the `action` field will be `BACK`, and the `screen` will be set to the name of the `Confirmation` screen.

### Additional information on `sensitive` fields

Given a Flow in which certain fields are marked as `sensitive`, the following masking configuration is used to display the summary upon the Flow’s completion:

| Component | Masking | Consumer experience |
| --- | --- | --- |
| Text Input | ✅ | Masked input value (`••••••••••••`) |
| Password / OTP | ❌ | Hidden completely |
| Text Area | ✅ | Masked input value (`••••••••••••`) |
| Date Picker | ✅ | Masked input value (`••••••••••••`) |
| Dropdown | ✅ | Masked input value (`••••••••••••`) |
| Checkbox Group | ✅ | Masked input value (`••••••••••••`) |
| Radio Buttons Group | ✅ | Masked input value (`••••••••••••`) |
| Opt In | ❌ | Display as-is (no masking needed) |
| Document Picker | ✅ | Hidden uploaded documents completely |
| Photo Picker | ✅ | Hidden uploaded media completely |

## Layout

Layout represents screen UI Content. It can be predefined by the WhatsApp Flows team, or the business can use empty containers and build custom experience using the WhatsApp Flows Library.

Layout has the following properties:

1. `type` \- the layout identifier that’s used in the template. In the current version of Flow JSON, there is only one layout available - `"SingleColumnLayout"` which represents a vertical flexbox container.

2. `children` \- represents an array of components from the WhatsApp Flows Library.


## Routing model

Routing model configuration is needed only when you use an Endpoint to power your flow.

You can define the routing model, which is a directed graph, as each screen can go to multiple other screens. There can be up to a maximum of 10 branches within the routing model.

Consider the following flow:

![Routing model graph: Open Shop entry point flows to Item Catalog, Item Details Page, then Checkout terminal state](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/653711293_1459945665864083_3570652854025520557_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=svQmqAld8C0Q7kNvwGH7EuM&_nc_oc=AdrwYO5E4TisaY2YCvE6ZG164ywrOHGRKJl5QNRg0rrDzGyganLh1OMJTkPTbWLbmJc&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iR3YKk2PlkaFry2AZDvZTA&_nc_ss=7b289&oh=00_AQQb-CzqvzRStWmZJzZMkcBEUcvSbJA8dM3AC19SCjj3_g&oe=6B196F39)

The following routing model can be built:

1. Item Catalog => \[Item Details Page\]

2. Item Details Page => \[Item Catalog, Checkout\]

3. Checkout => \[\]


### When to define routes

If you don’t use an Endpoint, you don’t need to define a routing model. The routing model is generated automatically.
However, if you want to use a server to power your Flow, you’ll have to provide a `routing_model` in your Flow JSON.

### How to define routes

Routes are defined per screen via the `routing_model` property. It is a map of screen ids to an array of other screen ids it can transition to. The terminal screen is defined with `terminal=true`.

### Routing rules

1. Route cannot be the current screen, but the route can be “refreshed” for validation purposes.

2. If there is an edge between two screens, then the user can go back and forth between them using the BACK button.

3. Only forward routes should be specified in the routing model. For example, if you have specified an edge from Screen\_A to Screen\_B then you shouldn’t specify another edge from Screen\_B to Screen\_A.

4. Routes can be empty for a screen if there is no forward route from it.

5. There should be an **entry** screen in the routing model. A screen is eligible to be an entry screen if has no inbound edge.


For example, Item Catalog is the entry screen in the following routing model : Item Catalog => \[Checkout\]
.


If your Flow is not using a Data Endpoint then an entry screen will be the one which is not set as the “next” screen in any of the “navigate” actions defined in the Flow.

6. All routes must end at the terminal screen.


#### Routing model Flow JSON example (Endpoint)

In the example below, there is a simple 3-screen Flow that uses an Endpoint. It is expected that the server will return the next screen with a response to `data_exchange` action. The server has to comply with defined `routing_model` in the Flow JSON:

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

MY\_FIRST\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Properties

Properties can be `static` or `dynamic`. In Flow JSON the property is static if it is not a type bound to a `data` or `form` object.

### Static properties

Static properties are simple. You set static properties once and they never change.
Here is an example (see `text` and `label` properties of `TextHeading` and `Footer` components). Static properties are the simplest way to start building your Flow. You can always replace them later with dynamic content.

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

# This is a static heading

Static footer label

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

### Dynamic properties

Dynamic properties enable you to set the content dynamically based on the server / screen data via the dynamic data reference mechanism, like so: `"${data.username}"`. If you attempt to use the dynamic and static variant of the property together, you will get a compilation error. The dynamic data reference mechanism works with the following data types:

- `string`
- `number`
- `boolean`
- `object`
- `array`

Flows rely on [RFC 8927⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.rfc-editor.org%2Frfc%2Frfc8927&h=AUDBgQc0PIojjz0W_3jUmmYNBPflL4l3ZQZrx_Xzfudgxzj5C_ZJjNCcn-BPlbYtfIKXsVpkIbPq-84kQsFbizijO03h0zdhSfSB0UrjE5BawKWP5C-udibnnAQMJWP_pSVVw9_Mncj3og) (JSON Type Definition) for type checking. Because the `null` type is not supported by Flows, providing a `null` value will cause validation to fail. To represent the absence of a value, you can:

- Omit the property entirely.
- Send the property with an `undefined` value.
- Send the property with a primitive-specific empty value (for example, `''` for `string`).

You can dynamically reference these data types in all the components of Flow JSON. There are two types of dynamic properties:

- **Form properties** \- `"${form.field_name}"` (data entered by the user in input fields). This is used to provide access to information that the user entered on the screen.
- **Screen properties** \- `"${data.field_name}"` (data provided for the screen). This is used to provide access to information that is passed down by the server or the `navigate` action from the previous screen.

### Nested Expressions

Supported starting with Flow JSON version 6.0

Nested expressions allow conditionals and string concatenation to be created and used in components’ properties (except `name` and `type` properties). Dynamic and static properties work as stated in this document in the previous sections, to enable nested expressions you need to wrap the property with backticks (\`\`). Check below how to use it with all the available operations (code snippets provided). The available operations are:

- Equality comparisons (`==`, `!=`)
- Math comparisons (`<`, `<=`, `>`, `>=`)
- Logical comparisons (`&&`, `\|\|`)
- String concatenation
- Math operations (`+`, `-`, `/`, `%`)

Note that in order to be able to use backticks as part of a string, you should add two back slashes (\\\) before if.

```
{
  "type": "TextBody",
  "text": "`'This is an example for Ana\\`s house.'`"
}
```

#### Equality comparisons

| Operators | Types allowed | Return type |
| --- | --- | --- |
| `==`, `!=` | strings, numbers, and booleans<br>both sides should have the same type (validated during Flow JSON creation time) | `boolean` |

Code snippet with strings:

```
{
  "type": "TextBody",
  "text": "Your first name should be different from your last name.",
  "visible": "`${form.first_name} == ${form.last_name}`"
}
```

Code snippet with booleans:

```
{
  "type": "TextBody",
  "text": "You have not accepted the T&C!",
  "visible": "`${form.accept} != true`"
}
```

Code snippet with numbers:

```
{
  "type": "TextBody",
  "text": "You are 18!",
  "visible": "`${form.age} == 18`"
}
```

#### Math comparisons

| Operators | Types allowed | Return type |
| --- | --- | --- |
| `<`, `<=`, `>`, `>=` | numbers | `boolean` |

Code snippets:

```
{
  "type": "TextBody",
  "text": "You are above 18!",
  "visible": "`${form.age} > 18`"
}
```

```
  {
  "type": "TextBody",
  "text": "You are above or at 18!",
  "visible": "`${form.age} >= 18`"
}
```

#### Logical comparisons

| Operators | Types allowed | Return type |
| --- | --- | --- |
| `&&`, `||` | booleans | `boolean` |

Code snippets:

```
{
  "type": "TextBody",
  "text": "You have accepted the T&C and subscribed for our newsletter!",
  "visible": "`${form.accept} && ${form.subscribe}`"
}
```

Code snippet combined with other expressions:

```
{
  "type": "TextBody",
  "text": "You are above 18 and have accepted our T&C!",
  "visible": "`(${form.age} > 18) && ${form.accept}`"
}
```

```
{
  "type": "TextBody",
  "text": "You provided at least your first or last name.",
  "visible": "`(${form.first_name} != '') || (${form.last_name} != '')`"
}
```

#### String concatenation

| Operators | Types allowed | Return type |
| --- | --- | --- |
| No special sign is required, just add space between the expression members | strings, numbers, and booleans | `string` |

Code snippets:

```
{
  "type": "TextBody",
  "text": "`'Hello ' ${form.first_name}`"
}
```

```
{
  "type": "TextBody",
  "text": "`${form.first_name} ' you are ' ${form.age} ' years old.'`"
}
```

#### Math operations

| Operators | Types allowed | Return type |
| --- | --- | --- |
| `+`, `-`, `/`, `%` | numbers | `number` |

Note that in case of division or modulo for `zero` or `null` value, the result will be `zero` to avoid `not a number` issue.
Code snippets:

```
{
  "type": "TextBody",
  "text": "`'You were born on either ' (2024 - ${form.age}) ' or ' (2023 - ${form.age})`"
}
```

```
{
  "type": "TextBody",
  "text": "`'The amount per person is: ' ${data.total} / ${form.group_size}`"
}
```

### Declaring screen properties (No endpoint example)

If a screen expects dynamic data, declare it inside the `data` property. Data declaration uses the standard JSON Schema. A simple Flow example would replace `text` with dynamic data coming from the message payload:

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

# Hello World

Static footer label

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

A few things have been added:

1. Inside `MY_FIRST_SCREEN` a data field is declared

2. Inside the data field, `hello_world_text` is declared. This is the data that the screen expects to receive.

   - `hello_world_text` follows the JSON Schema specification to declare the expected type, in this example it is a string.
   - `__example__` field serves as mock data for the template, which is useful while you’re developing your template without WhatsApp Flows Data Endpoint integration. **This field is mandatory.**
3. In `TextHeading` the data is referenced via dynamic data reference syntax. ${data} represents an object that came from the WhatsApp Flows Data Endpoint or `navigate` actions in case of Flow without endpoint. You can treat it as a screen state that was set after the response is received.

4. Property of the state can be accessed using the following pattern - `"${data.property_name}"`

### Declaring screen properties (Endpoint powered example)

If you want to power the screen by endpoint data, the example above will slightly change.

1. Add `data_api_version`, `routing_model`, and `data_channel_uri` to indicate that the flow is connected to server.

2. Add `data_api_version` and `routing_model` to indicate that the flow is connected to server. `data_channel_uri` should also be added if the Flow JSON version is less than `3.0`.

3. Flow expects to receive a payload from flow data server containing `hello_world_text` field.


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

# Hello World

Static footer label

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Forms and Form properties

The use of the Form component is optional starting from `Flow JSON versions 4.0`. This means that you can submit user-entered data without the need to wrap your components inside a Form component any more.

To get and submit the data entered from users, Flow JSON uses a straightforward concept from HTML - Forms.

HTML Form example:

```
<form>
  <label for="first_name">First name</label><br>
  <input type="text" id="first_name" name="first_name"><br>
  <label for="last_name">Last name</label><br>
  <input type="text" id="last_name" name="last_name">

  <input type="radio" id="html" name="fav_language" value="HTML">
  <label for="html">HTML</label><br>

  <input type="radio" id="css" name="fav_language" value="CSS">
  <label for="css">CSS</label><br>

  <input type="radio" id="javascript" name="fav_language" value="JavaScript">
  <label for="javascript">JavaScript</label>
</form>
```

This form can also be implemented in Flow JSON as follows:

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

# First name

First name

# Second name

Second name

Favourite Languages(optional)

- Javascript

- CSS

- HTML


Submit data

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

Alternative way to implement form starting from `Flow JSON versions 4.0` is as follows:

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

# First name

First name

# Second name

Second name

Favourite Languages(optional)

- Javascript

- CSS

- HTML


Submit data

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

### Using Form properties

Using the example above, you can reference form properties using a `"${form.field_name}"` binding. This type of binding uses `name` property of the interactive inputs to reference its value. You can use form values to submit the data to a flow data server or pass it another screen.

#### Passing data to the next screen:

```
{
  "type": "Footer",
  "label": "Submit data",
  "on-click-action": {
    "name": "navigate",
    "next": { "type": "screen", "name": "NEXT_SCREEN" },
    "payload": {
      "name": "${form.first_name}",
      "lang": "${form.favourite_language}"
    }
  }
}
```

#### Submitting data to the server:

```
{
  "type": "Footer",
  "label": "Submit data",
  "on-click-action": {
    "name": "data_exchange",
    "payload": {
      "name": "${form.first_name}",
      "lang": "${form.favourite_language}"
    }
  }
}
```

### Building forms guidelines

- In order to build Forms in Flow JSON you need to use Form components then provide the `name` and `children` properties

- Children properties must be an array of Form components

- Each Form component has its own property model, however the `name` property is required in all of them


Interactive components can not be used outside forms.

| Component | Can Be Used Outside Forms? (Before Flow JSON 4.0) | Can Be Used Outside Forms? (Flow JSON 4.0+) |
| --- | --- | --- |
| Text (TextHeading, TextSubheading, TextCaption, TextBody) | ✅ | ✅ |
| TextInput | ❌ | ✅ |
| TextArea | ❌ | ✅ |
| CheckboxGroup | ❌ | ✅ |
| RadioButtonsGroup | ❌ | ✅ |
| Footer | ✅ | ✅ |
| OptIn | ❌ | ✅ |
| Dropdown | ❌ | ✅ |
| EmbeddedLink | ✅ | ✅ |
| DatePicker | ❌ | ✅ |

### Form configuration

Initial values of inputs can be initialized using `init-values` property. `error-messages` property allows you to set custom error for input. This is useful when you use Flow Data Endpoint to receive user data and you want to indicate that certain fields are incorrect.

| Attribute | Description |
| --- | --- |
| `init-values` | <key, value> object where<br>key - Field Name in Component<br>value - Field Initial Value<br>type - String, Array<String> or Dynamic `init-values`=”${data.init\_values}” |
| `error-messages` | <key, value> object where<br>key - Field Name in Component<br>value - Error Message<br>type - String or Dynamic `error-messages`= “${data.error\_messages}” |

You set `init-values` by specifying the field name in the respective component, then mapping it to your desired value.

The data type for `init-values` must match that of the component as outlined below.

| Component | `init-values` data type |
| --- | --- |
| CheckboxGroup | Array of Strings |
| RadioButtonsGroup | String |
| Text Entry | String |
| Dropdown | String |

For example, if you have the field `first_name` in one `TextInput` component, the field `second_name` in another `TextInput` component you would set the `init-values` like so:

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

# First name

First name

# Second name

Second name

Submit data

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

Starting from `Flow JSON versions 4.0`, the Form component is optional. If you don’t use the Form component, you can still set the initial values of inputs with the `init-value` property, and set custom errors for each input with the `error-message` property. Here is an example showing how to initialize values without the Form component:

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

# First name

First name

# Second name

Second name

Submit data

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Global dynamic and form properties

Supported starting with Flow JSON version 4.0

Starting from `Flow JSON Version 4.0`, you can use `Global Dynamic Referencing` feature. It has the following syntax:

```
${screen.<screen_name>.(form | data).<field-name>}
```

1. `screen` \- global variable that gives access to screen storage
2. `screen_name` \- name of the screen to refer
3. `(form \| data)` \- type of storage you want to reference - Form / Dynamic data
4. `field-name` \- name of the field you want to reference

### Where it can be used

1. Component properties that support `dynamic` data
2. Action payloads
3. Screen titles
4. Conditional components

### Example 1 - Carrying data forward

![Before and after comparison of carrying data across three screens using navigate payloads versus global references](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/653705861_1459945629197420_3809001552619563104_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=L7lUFW-DKCQQ7kNvwFupUXH&_nc_oc=AdrdP1qifg84rOW4RKHVAm0c94cY365_ZsxPZV2JYM5_XZ9lpiS7ppL5Ig_1WU-DzKQ&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=iR3YKk2PlkaFry2AZDvZTA&_nc_ss=7b289&oh=00_AQRhF9ldePHyszm5dd7wWNhkTMBsYru7FIpUqMdU9jq4mw&oe=6B19826E)

Before `Flow JSON Version 4.0`, to transfer data from one screen to another you would need to use `navigate` action. For instance to transfer the data from `SCREEN_ONE` to `SCREEN_TWO`, you would write the
following:

```
"on-click-action": {
  "name": "navigate",
  "next": {
           "type": "screen",
           "name": "SCREEN_TWO"
          },
   "payload": {
      "field1": "${data.field_one}",
      "field2": "${form.field_two}"
    }
}
```

In Flow JSON V4.0 you don’t need to transfer the data via `navigate` since all data now is globally accessible, so instead you can keep `payload` as empty `{}`

```
"on-click-action": {
  "name": "navigate",
  "next": {
           "type": "screen",
           "name": "SCREEN_TWO"
          },
   "payload": {}
}
```

And on `SCREEN_TWO` you can reference it as:

```
{
  "type": "TextBody",
  "text": "${screen.SCREEN_ONE.data.field1}"
}
```

### Example 2 - No screen `data` declaration for global fields

When you use global fields on the screen, you don’t need to specify them in the `data` model. Global fields utilise data-model of the parent screens.
See the example below, which uses `${screen.SCREEN_ONE.form.field1}` and `${screen.SCREEN_ONE.data.field2}` on `SCREEN_TWO`. Since the data comes from `SCREEN_ONE`, you keep
the `data` model empty on `SCREEN_TWO`

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

SCREEN\_ONE

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

# Enter your name

Enter your name

# (optional)

(optional)

CTA

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

### Example 3 - Forward references

When you use global fields on the screen, you can also reference “future” screens. The only caveat is that you need to handle empty values. This can be done with `Conditional Rendering` components.
See example below:

1. `SELECT_SERVICES` screen references the data from `SELECT_INSURANCE`
2. When value from `SELECT_INSURANCE` screen is empty - the Flow displays `You haven't selected any insurance type`
3. When value is not empty, based on selected value - the Flow displays different text via `Switch` statement

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

SELECT\_SERVICES

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

## Select insurance type

You haven't selected any insurance type

[Choose insurance type](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

Complete

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

## Actions

Flow JSON provides a generic way to trigger asynchronous actions handled by a client through interactive UI elements. The following actions are supported:

| Flow JSON Reference | Description | Payload Type |
| --- | --- | --- |
| `data_exchange` | Sending Data to WhatsApp Flows Data Endpoint | Customizable JSON payload on data exchanges<br>{ \[key:string\]: any } |
| `navigate` | Triggers the next screen with the payload as its input. The CTA button will be disabled until the payload with data required for the next screen is supplied. | Static JSON payload |
| `complete` | Triggers the termination of the Flow with the provided payload. | Static JSON payload |
| `update_data` | Triggers an immediate update to the screen’s state, reflecting user input changes. | Static JSON payload |
| `open_url` | Triggers a link to open in the device’s default web browser. | No payload is accepted by the `open_url` action.<br>It only accepts a `url` property (i.e. the URL of the link to open). |

### `navigate` action

This action is a primary way to navigate between the screens of the flow. The data that’s passed as `payload` of this action will be available on the next screen through dynamic data referencing - `${data.field_name}`. You shouldn’t use it on the Footer of a terminal screen because that will prevent the flow from terminating.

#### When to use

Use this action when you need to transition to another screen.

#### Example

```
{
  "type": "Footer",
  "label": "Continue",
  "on-click-action": {
    "name": "navigate",
    "next": { "type": "screen", "name": "NEXT_SCREEN" },
    "payload": {
      "name": "${form.first_name}",
      "lang": "${form.favourite_language}"
    }
  }
}
```

### `complete` action

Terminates the flow and sends the response message to the chat thread. The business will receive the termination message bubble on the webhook, together with the flow\_token and all of the other parameters from the payload. More information can be found [here](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/receiveflowresponse).

#### When to use

Use this action on `terminal` screen as a last interaction of the user. Once triggered, the flow will be terminated and entered data will be submitted via webhook.

Include only data inputted by the user in the Flow’s completion payload, and keep the payload size to a minimum. Avoid using the completion payload to send base64 images.

#### Example

```
{
  "type": "Footer",
  "label": "Submit data",
  "on-click-action": {
    "name": "complete",
    "payload": {
      "discount_code": "${data.discount_code}",
      "items": "${form.selected_items}"
    }
  }
}
```

### Example of flow using `navigate` and `complete` actions

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

LOGIN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

# Name

Name

# Second name

Second name

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

### `data_exchange` action

Sends data to WhatsApp Flows Data Endpoint.

#### When to use

You can only use this action if your Flow is powered by a Data Endpoint. Use this action when you need to submit data to your server before transitioning to the next screen or terminating the flow. Your server could then decide on the next step and provide the input for it.

#### Example

```
{
  "type": "Footer",
  "label": "Submit data",
  "on-click-action": {
    "name": "data_exchange",
    "payload": {
      "discount_code": "${data.discount_code}",
      "items": "${form.selected_items}"
    }
  }
}
```

### `update_data` action

This action is supported from Flow JSON version 6.0 onwards.

This updates the state of the current screen based on user interactions. For example, when a user selects a value from a dropdown, another dropdown on the screen can be updated immediately. The data that’s passed as payload of this action can have multiple key-value pairs, where the key references the dynamic data of the screen where you are using this action. The value of the payload can be form/data, and can be referenced using the global dynamic referencing syntax.

#### When to use

Use the update\_data action to dynamically update the content displayed on a screen based on user interactions, without the need to navigate away or refresh the screen. This action is particularly beneficial in scenarios where:

1. **Immediate response required:** You need to update elements on the same screen in response to user inputs. In the provided example, selecting a country from the dropdown triggers an immediate update to the state dropdown. This shows relevant options without navigating to another screen.

2. **Dynamic data handling:** This action works well in scenarios where data relationships are dynamic yet predefined within the components data-source. In the example, each country object includes its related states, allowing the state dropdown to update seamlessly based on the country selected without additional data requests. This efficient handling of data reduces load times and server dependency.

3. **Reusable templates:** Using update\_data promotes the reuse of flow components across different data contexts. The state dropdown in the example is a single component that is repopulated with different data depending on the country selected. This approach minimizes the need for multiple distinct templates, simplifying the application structure and reducing development effort.


### Examples

#### RadioButtonsGroup example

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

Select country:(optional)

- USA

- Canada


Complete

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/flowjson)

### `open_url` action

This action is supported from Flow JSON version 6.0 onwards.

This action opens the URL of a website that loads in the device’s default mobile web browser when the URL text in the Flow is tapped by the user. It can be used only with the `EmbeddedLink` and `OptIn` components.

#### When to use

Use this when you want to redirect the user to an external link outside WhatsApp. For example, to open the “Terms and Conditions” link.

#### EmbeddedLink example

```
{
   "type": "EmbeddedLink",
   "text": "This is an external link.",
   "on-click-action": {
   "name": "open_url",
   "url": "https://www.whatsapp.com/"
   }
}
```

#### OptIn example

```
{
   "type": "OptIn",
   "label": "I agree to the terms.",
   "name": "T&Cs",
   "on-click-action": {
   "name": "open_url",
   "url": "https://www.whatsapp.com/"
   }
}
```

## Components

A comprehensive list of components with code examples is available [here](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components).

## Static Validation Errors

A comprehensive list of validation errors is available [here](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/reference/error-codes#static-validation-errors).

## Limitations

Flow JSON content string is limited and cannot exceed 10 MB.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *