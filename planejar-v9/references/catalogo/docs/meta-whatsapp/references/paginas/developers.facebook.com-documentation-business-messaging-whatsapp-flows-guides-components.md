<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components -->
WhatsApp Flows

Was this helpful?

# Components

Updated: Jun 28, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components.md)

Components are the reusable UI elements that you combine to build a screen. They allow you to build complex UIs and display business data using attribute models. **The maximum number of components per screen is 50.** Please refer to [best practices for components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/bestpractices#number-of-components).

The following components are supported:

- [Basic Text (Heading, Subheading, Caption, Body)](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#text)

- [RichText](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#richtext)

- [TextEntry](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#textentry)

- [CheckboxGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#checkbox)

- [RadioButtonsGroup](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#radio)

- [Footer](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#foot)

- [OptIn](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#opt)

- [Dropdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#drop)

- [EmbeddedLink](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#embed)

- [DatePicker](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#dp)


- [CalendarPicker](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#calendarpicker)

- [Image](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#img)

- [If](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#if)

- [Switch](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#switch)

- [Media upload](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#media_upload)


- [NavigationList](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#navlist)

- [Chips Selector](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#chips_selector)

- [Image Carousel](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#image_carousel)

## Text Components

### Heading

This is the top level title of a page.

| Parameter | Description |
| --- | --- |
| `type` _string_ | **Required.** “TextHeading” |
| `text` _string_ | **Required.** Dynamic “${data.text}” |
| `visible` _boolean_ | Dynamic “${data.is\_visible}”<br>Default: True |

### Subheading

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “TextSubheading” |
| `text _string_`<br>**(required)** | Dynamic “${data.text}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |

### Body

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | TextBody |
| `text _string_`<br>**(required)** | Dynamic “${data.text}” |
| `font-weight _enum_` | {‘bold’,’italic’,’bold\_italic’,’normal’} <br>Dynamic “${data.font\_weight}” |
| `strikethrough _boolean_` | Dynamic “${data.strikethrough}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `markdown _boolean_` | Default: False<br>Requires Flow JSON V5.1+ |

### Caption

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “TextCaption” |
| `text _string_`<br>**(required)** | Dynamic “${data.text}” |
| `font-weight _enum_` | {‘bold’,’italic’,’bold\_italic’,’normal’} <br>Dynamic “${data.font\_weight}” |
| `strikethrough _boolean_` | Dynamic “${data.strikethrough}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `markdown _boolean_` | Default: False<br>Requires Flow JSON V5.1+ |

### Limits and restrictions

| Component | Type | Limit / Restriction |
| --- | --- | --- |
| Heading<br>Subheading<br>Body<br>Caption | Character Limit | 80<br>80<br>4096<br>409 |
| Heading<br>Subheading<br>Body<br>Caption | Text | Empty or Blank value is not accepted |

### Additional capabilities for Text components

Supported starting with Flow JSON version 5.1

In Flow JSON V5.1 `TextBody` and `TextCaption` also support a limited markdown syntax. To enable this capability, set the property `markdown=true`. The `markdown=true` property instructs WhatsApp Flows to enable markdown syntax within these components.

```
{
   "type": "TextBody",
   "markdown": true,
   "text": [\
     "This text is ~~***really important***~~"\
   ]
}
```

```
{
   "type": "TextCaption",
   "markdown": true,
   "text": [\
     "This text is ~~***really important***~~"\
   ]
}
```

For comparison purposes, the following preview shows how the text components look next to one another:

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

# This is a heading

## This is a subheading

This is body text

This is a text caption

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Rich Text

Supported starting with Flow JSON version 5.1

Flow JSON 5.1 introduces a new component - `RichText`. The goal of the component is to provide rich formatting capabilities and introduce the way to render large texts (such as **Terms of Condition**, **Policy Documents**, and **User Agreement**) without facing limitations of basic text components (such as **TextHeading**, **TextSubheading**, and **TextBody**)

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “RichText” |
| ` _string | string array_`<br>**(required)** _string \| string array_ | Dynamic “${data.text}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |

`RichText` component utilizes a select subset of the `Markdown` specification. It adheres strictly to standard `Markdown` syntax without introducing any custom modifications. Content created for the `RichText` component is fully compatible with standard `Markdown` documents.

**Note:**

Until V6.2, the RichText component can only be used as a standalone component on the screen and cannot be combined with other components on the same screen.

Starting with V6.3, the RichText component can be used in conjunction with the Footer component on same screen, allowing the Flow to navigate from or end at the screen with RichText.

If your use case requires text alongside other components, use the basic Text component, which supports markdown features such as bold, italic, strikethrough, links, and lists.

### Supported syntax

#### Headings

The current syntax supports only `Heading (h1)` and `Subheading (h2)`. The parser parses other heading levels but renders them as normal text - `TextBody`.

| Flow JSON | Flow Component |
| --- | --- |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "# Heading level 1"<br>   ]<br>}<br>``` | `TextHeading` |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "## Heading level 2"<br>   ]<br>}<br>``` | `TextSubheading` |
| ```<br>{<br>       "type": "RichText",<br>       "text": [<br>         "### Heading level 3",<br>        "#### Heading level 4",<br>         "##### Heading level 5",<br>        "###### Heading level 6"<br>       ]<br>    }<br>``` | `TextBody` |

#### Paragraphs

To create paragraphs, split your text into different array items:

```
{
       "type": "RichText",
       "text": [\
         "Paragraph 1",\
        "Paragraph 2"\
       ]
    }
```

or add a blank line in your markdown document that you bind using dynamic binding syntax `${data.your_dynamic_field}`

```
# Heading 1
Paragraph 1

Paragraph 2
```

```
{
       "type": "RichText",
       "text": "${data.text}"
    }
```

#### Text formatting

| Flow JSON | Flow Component |
| --- | --- |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "Let's make a **bold** statement"<br>   ]<br>}<br>``` | `TextBody (bold)` |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "Let's make this text *italic*"<br>   ]<br>}<br>``` | `TextBody (italic)` |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "Let's make this text ~~Strikethrough~~"<br>   ]<br>}<br>``` | `TextBody (strikethrough)` |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "This text is ~~***really important***~~"<br>   ]<br>}<br>``` | `TextBody (bold-italic-strikethrough)` |

#### Lists

You can organize items into ordered and unordered lists. At the moment, only single level lists are supported.

| Flow JSON | Flow Component |
| --- | --- |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "1. Item 1",<br>     "2. Item 2",<br>     "3. Item 3"<br>   ]<br>}<br>``` | `OrderedList` (not available as standalone component) |
| ```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "- Item 1",<br>     "- Item 2",<br>     "- Item 3"<br>   ]<br>}<br>```<br>```<br>{<br>   "type": "RichText",<br>   "text": [<br>     "+ Item 1",<br>     "+ Item 2",<br>     "+ Item 3"<br>   ]<br>}<br>``` | `UnorderedList` (not available as standalone component) |

#### Images

You can also include images in the content. Please note, external URIs are not supported and you can only include base64 inline images

```
{
   "type": "RichText",
   "text": ["![Image alt text](<Base64-Image-Removed>)"]
}
```

**Recommended image formats:**

1. png
2. jpg / jpeg
3. WebP (please note, WebP is only supported starting from iOS 14.6+, that corresponds to ~98% of iOS devices)

#### Links

To create a link, enclose the link text in brackets and then follow it immediately with the URL in parentheses

```
{
   "type": "RichText",
   "text": [\
     "[WhatsApp Flows let you build rich, interactive screens](https://business.whatsapp.com/products/whatsapp-flows)"\
   ]
}
```

#### Tables

|     |     |
| --- | --- |
| To add a table, use three or more hyphens (---) to create each column’s header, and use pipes ( | ) to separate each column. For compatibility, you should also add a pipe on either end of the row. |

Cell content can be combined with the following syntax:

1. Italic, bold, strikethrough
2. Images
3. Links

```
{
   "type": "RichText",
   "text": [\
     "\| Column Header 1     \| Column Header 2                                             \|",\
     "\| -------------       \|  -------------                                              \|",\
     "\| **Bold** text 1     \| [Link](<URI>)                                               |",\
     "| **Bold** text 1     | ![Image alt text](<Base64-Image-Removed>)   |"\
   ]
}
```

**Width of the columns:**

Width of the column is based on the Header content size. Markdown specification doesn’t provide a specific syntax for controlling a column width. If you want to make a certain column wider, simply add additional content to the header:

```
{
   "type": "RichText",
   "text": [\
     "| Column Header 1 - Extended width  | Column Header 2       |",\
     "| -------------                     |  -------------        |",\
     "| **Bold** text 1                   | Cell text 2           |"\
   ]
}
```

#### Working with large texts

If your text content for markdown has a limited size, you can incorporate it as a static text as shown in all examples above. However, if your text is large and you expect to update it often on your server, send it as a part of dynamic data. This improves overall readability of the JSON and allows you to always load up-to-date text from your server.

**Please note:** These examples use the array text property for static cases since it’s easier to read. However the components support both types: `Array of strings` and `string`. Your markdown can be sent as a normal string, you don’t need to convert it to an array of strings.

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

TOC

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

Your content

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

#### Syntax cheatsheet

Supported starting with Flow JSON version 5.1

Here is the quick overview of the syntax that’s supported by RichText, TextBody, and TextCaption components

| Syntax | RichText | TextBody | TextCaption |
| --- | --- | --- | --- |
| `# Text Heading` | ✅ | ❌ | ❌ |
| `## Text Subheading` | ✅ | ❌ | ❌ |
| `**bold**` | ✅ | ✅ | ✅ |
| `*italic*` | ✅ | ✅ | ✅ |
| `~~strikethrough~~` | ✅ | ✅ | ✅ |
| `Normal Paragraph` | ✅ | ✅ | ✅ |
| ```<br>+ Item 1<br>+ Item 2<br>``` | ✅ | ✅ | ✅ |
| ```<br>1. Item 1<br>2. Item 2<br>``` | ✅ | ✅ | ✅ |
| `[Link text](https://your-url.here)` | ✅ | ✅ | ✅ |
| `![Image Alt](<Base64-Image-Removed>)` | ✅ | ❌ | ❌ |
| ```<br>| Header 1 | Header 2 | Header 3 |<br>| -------- | -------- | -------- |<br>| Row 1    | Data 1   | More Data |<br>| Row 2    | Data 2   | More Data |<br>| Row 3    | Data 3   | More Data |<br>``` | ✅ | ❌ | ❌ |

#### Usage example

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

FIRST\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

This is a markdown example inside TextCaption. You can combine different_formatting_~~_styles_~~

You can also add [links](https://whatsapp.com/) to external web-sites

This is a markdown example inside TextCaption. You can combine different_formatting_~~_styles_~~.

You can also add [links](https://whatsapp.com/) to external web-sites

And use Ordered and Unordered lists:

List item
List item

RichText can be used to render large static or dynamic texts. Read more [Read more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

Proceed

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Text Entry Components

### TextInput

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “TextInput” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `input-type _enum_` | {‘text’,’number’,’email’, ‘password’, ‘passcode’, ‘phone’} |
| `pattern _string_` | When specified, it is a regular expression which the input’s value must match for the value to pass.<br>Supported starting with Flow JSON version 6.2<br>Supported with input-type= {'text', 'number', 'password', 'passcode'}<br>Expects a raw regex string (e.g., hello, not /hello/).<br>When using the pattern field, helper-text is mandatory.<br>For input-type= {'number', 'passcode' }, a base regular expression is applied before the pattern validator, ensuring both validations are performed. |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `min-chars _string_` | Dynamic “${data.min\_chars}” |
| `max-chars _string_` | Dynamic “${data.max\_chars}”. <br>Default value is 80 characters. |
| `helper-text _string_` | Dynamic “${data.helper\_text}” |
| `name _string_`<br>**(required)** |  |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `init-value _string_` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |

### TextArea

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “TextArea” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `max-length _string_` | Dynamic “${data.max\_length}” <br>Default value is 600 characters. |
| `name _string_`<br>**(required)** |  |
| `helper-text _string_` | Dynamic “${data.helper\_text}” |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `init-value _string_` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |

### Limits and restrictions

| Component | Type | Limit / Restriction |
| --- | --- | --- |
| TextInput | Helper Text<br>Error Text<br>Label | 80 characters<br>30 characters<br>20 characters |
| TextArea | Helper Text<br>Label | 80 characters<br>20 characters |

Together, the text entry components look like as shown:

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

# Text Input

Text Input

# Number Input

Number Input

# Email Input

Email Input

# Password Input

Password Input

# Passcode Input

Passcode Input

# Phone Input

Phone Input

# Regex Input

Regex Input

# E.g. 1993-08-04

E.g. 1993-08-04

# Regex Passcode

Regex Passcode

# Contains: 007

Contains: 007

# Text Area

Text Area

17 / 600

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## CheckboxGroup

CheckboxGroup component allows users to pick multiple selections from a list of options.

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “CheckboxGroup” |
| `data-source _array_`<br>**(required)** | Dynamic “${data.data\_source}”<br>**Flow JSON versions before 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean>_<br>**Flow JSON versions after 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string >_<br>**Flow JSON versions after 6.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string, on-select-action: {name: 'update\_data', payload: {...}}, on-unselect-action: {name: 'update\_data', payload: {...}} >_ |
| `name _string_`<br>**(required)** |  |
| `min-selected-items _int_` | Dynamic “${data.min\_selected\_items}” |
| `max-selected-items _int_` | Dynamic “${data.max\_selected\_items}” |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `label _string_` | Dynamic “${data.label}”<br>Flow JSON versions before 4.0: **optional**<br>Flow JSON versions after 4.0: **required** |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `on-select-action _action_` | `data_exchange` and `update_data` are supported.<br>**update\_data**<br>Supported starting with Flow JSON version 6.0 |
| `description _string_` | Dynamic “${data.description}”<br>Supported starting with Flow JSON version 4.0 |
| `init-value _array<string>` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Supported starting with Flow JSON version 4.0 |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component<br>Supported starting with Flow JSON version 4.0 |
| `media-size _enum_` | {‘regular’, ‘large’}<br>Dynamic “${data.media-size}”<br>Supported starting with Flow JSON version 5.0 |

Images in WebP format are not supported on iOS versions prior to iOS 14.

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

Extras:

Pick something to go with your meal

- Fries

- Coleslaw


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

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

Explore our exciting packages

- ![Image. beach vacation.](<Base64-Image-Removed>)



Tropical Beach VacationEnjoy 7 nights and 8 days at a luxury beach resort in Bali. Including flights and stays

- ![Image. Mountain Adventure.](<Base64-Image-Removed>)



Mountain AdventureEmbark on a 5-day guided trek in the Swiss Alps. Package includes flights and stays

- ![Image. City Break.](<Base64-Image-Removed>)



City BreakExplore the sights and sounds of New York City with our 4 nights and 5 days package

- ![Image. Historical Tour.](<Base64-Image-Removed>)



Historical TourTake a 7-day historical tour of Rome, Italy. Package includes flights and stays


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

For the `data-source` field, you can declare it dynamically or statically.

### Static example

This static example hardcodes the respective `id`’s and `title`’s for the `data-source` field.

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

Checkbox group example(optional)

- Checkbox 1

- Checkbox 2

- Checkbox 3


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Dynamic example

In this dynamic example, you can see that `data-source` references the `days_per_week_options` of type `array` defined before it using `days_per_week_options`. When defining such a structure, you need to specify `items` in the `array`, which will be of type `object`. Then inside the `items` object, you have a `properties` dictionary with `id` and `title` just like in the static declaration. Both `id` and `title` will always be of type `String`. Within the `days_per_week_options` array, you must define concrete examples in the `__example__` field.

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

How often would you like to workout?

- 2 days a week

- 3 days a week

- 4 days a week

- 5 days a week

- 6 days a week


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label Content<br>Title<br>Description<br>Metadata<br>Min # of options<br>Max # of options<br>Image | 30 Characters<br>30 Characters<br>300 Characters<br>20 Characters<br>1<br>20<br>**Flow JSON versions before 6.0:**<br>300KB<br>**Flow JSON versions after 6.0:**<br>100KB |

## RadioButtonsGroup

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “RadioButtonsGroup” |
| `data-source _array_`<br>**(required)** | Dynamic “${data.data\_source}”<br>**Flow JSON versions before 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean>_<br>**Flow JSON versions after 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string >_<br>**Flow JSON versions after 6.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string, on-select-action: {name: 'update\_data', payload: {...}}, on-unselect-action: {name: 'update\_data', payload: {...}} >_ |
| `name _string_`<br>**(required)** |  |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `label _string_` | Dynamic “${data.label}”<br>Flow JSON versions before 4.0: **optional**<br>Flow JSON versions after 4.0: **required** |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `on-select-action _action_` | `data_exchange` and `update_data` are supported.<br>**update\_data**<br>Supported starting with Flow JSON version 6.0 |
| `description _string_` | Dynamic “${data.description}”<br>Supported starting with Flow JSON version 4.0 |
| `init-value _array<string>` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Supported starting with Flow JSON version 4.0 |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component<br>Supported starting with Flow JSON version 4.0 |
| `media-size _enum_` | {‘regular’, ‘large’}<br>Dynamic “${data.media-size}”<br>Supported starting with Flow JSON version 5.0 |

Images in WebP format are not supported on iOS versions prior to iOS 14.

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

Appointment type

Choose your preferred appointment type

- Online

- In Person


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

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

Explore our exciting packages

- ![Image. beach vacation.](<Base64-Image-Removed>)



Tropical Beach VacationEnjoy 7 nights and 8 days at a luxury beach resort in Bali. Including flights and stays

- ![Image. Mountain Adventure.](<Base64-Image-Removed>)



Mountain AdventureEmbark on a 5-day guided trek in the Swiss Alps. Package includes flights and stays

- ![Image. City Break.](<Base64-Image-Removed>)



City BreakExplore the sights and sounds of New York City with our 4 nights and 5 days package

- ![Image. Historical Tour.](<Base64-Image-Removed>)



Historical TourTake a 7-day historical tour of Rome, Italy. Package includes flights and stays


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

For the `data-source` field, you can declare it dynamically or statically.

### Static example

This static example hardcodes the respective `id`’s and `title`’s for the `data-source` field.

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

Radio Buttons Group example

- RadioButton 1

- RadioButton 2

- RadioButton 3


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Dynamic example

In this dynamic example, you can see that `data-source` references the `experience_level_options` of type `array` defined before it using `data.experience_level_options`. When defining such a structure, you need to specify `items` in the `array`, which will be of type `object`. Then inside the `items` object, you have a `properties` dictionary with `id` and `title` just like in the static declaration. Both `id` and `title` will always be of type `String`. Within the `experience_level_options` array you must define concrete examples in the `__example__` field.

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

How experienced are you with weight training?

- Beginner

- Intermediate

- Expert


Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label Content<br>Title<br>Description<br>Metadata<br>Min # of options<br>Max # of options<br>Image | 30 Characters<br>30 Characters<br>300 Characters<br>20 Characters<br>1<br>20<br>**Flow JSON versions before 6.0:**<br>300KB<br>**Flow JSON versions after 6.0:**<br>100KB |

## Footer

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “Footer” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `left-caption _string_` | Dynamic “${data.left\_caption}”<br>Can set left-caption **and** right-caption **or** only center-caption, but not all 3 at once |
| `center-caption _string_` | Dynamic “${data.center\_caption}”<br>Can set center-caption **or** left-caption **and** right-caption, but not all 3 at once |
| `right-caption _string_` | Dynamic “${data.right\_caption}”<br>Can set right-caption **and** left-caption **or** only center-caption, but not all 3 at once |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `on-click-action _action_`<br>**(required)** | Action |

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

DEMO\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

This is a left caption

This is a right caption

This is a footer

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label Max Character Limit<br>Captions Max Character Limit | 35<br>15 |

## OptIn

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “OptIn” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `name _string_`<br>**(required)** |  |
| `on-click-action _action_` | Action that is executed on clicking “Read more”.<br>“Read more” is only visible when an on-click-action is specified.<br>Allowed values are `data_exchange` and `navigate`. From Flow JSON version 6.0 and later, allowed values are `data_exchange`, `navigate` and `open_url`. |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `init-value _boolean_` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |

### Example

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

DEMO\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

This is an OptIn Read more [Read more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Content Max Character Limit<br>Max number of Opt-Ins Per Screen | 120<br>5 |

## Dropdown

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “Dropdown” |
| `label _string_`<br>**(required)** |  |
| `data-source _array_`<br>**(required)** | Dynamic “${data.data\_source}”<br>**Flow JSON versions before 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean>_<br>**Flow JSON versions after 5.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string >_<br>**Flow JSON versions after 6.0:**<br>_Array< id: String, title: String, description: String, metadata: String, enabled: Boolean, image: Base64 of an image, alt-text: string, color: 6-digit hex color string, on-select-action: {name: 'update\_data', payload: {...}}, on-unselect-action: {name: 'update\_data', payload: {...}} >_ |
| `required _boolean_` |  |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `on-select-action _action_` | `data_exchange` and `update_data` are supported.<br>**update\_data**<br>Supported starting with Flow JSON version 6.0 |
| `init-value _string_` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component |

Images in WebP format are not supported on iOS versions prior to iOS 14.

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

# Burgers

Burgers

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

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

# Insurance options

Insurance options

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label<br>Title<br>Min dropdown options<br>Max dropdown options<br>Description<br>Metadata<br>Image | 20 characters<br>30 characters<br>1<br>200 if no images are present in the `data-source`, 100 otherwise<br>300 characters<br>20 characters<br>**Flow JSON versions before 6.0:**<br>300KB<br>**Flow JSON versions after 6.0:**<br>100KB |

For the `data-source` field, you can declare it dynamically or statically.

### Static example

This static example hardcodes the respective `id`’s and `title`’s for the `data-source` field.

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

# Dropdown

Dropdown

# Dropdown

(optional)

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Dynamic example

In this dynamic example, you can see that `data-source` references the `experience_level_options` of type `array` defined before it using `experience_level_options`. When defining such a structure, you need to specify `items` in the `array`, which will be of type `object`. Then inside the `items` object, you have a `properties` dictionary with `id` and `title` just like in the static declaration. Both `id` and `title` will always be of type `String`. Within the `experience_level_options` array you must define concrete examples in the `__example__` field.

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

# How experienced are you with weight training?

# Dropdown label

Dropdown label

# Dropdown label

(optional)

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Embedded Link

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “EmbeddedLink” |
| `text _string_`<br>**(required)** | Dynamic “${data.text}” |
| `on-click-action _action_`<br>**(required)** | Action<br>Allowed values are `data_exchange` and `navigate`. From Flow JSON version 6.0 and later, allowed values are `data_exchange`, `navigate` and `open_url`. |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

DEMO\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

[This is an embedded link](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Character limit | 25 |
| Case | No restriction on formatting |
| Max Number of Embedded Links Per Screen | 2 |
| Text | Empty or Blank value is not accepted |

## DatePicker

The DatePicker component allows users to input dates through an intuitive date selection interface.

Before Flow JSON version 5.0, the DatePicker doesn’t support scenarios where the business and the end user are in different
time zones. Only use the component if you plan to send your Flows to users in a specific
time zone. For details, please refer to section
[Guidelines for Usage](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#datepicker-guidelines)

Starting from Flow JSON version 5.0, the DatePicker has been updated to use a formatted date string in the format “YYYY-MM-DD”, such as “2024-10-21”,
for setting and retrieving date values. This update makes the date values of the date picker unrelated to time zones, allowing businesses to send messages and collect dates from users in any time zone.

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “DatePicker” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `min-date`<br>_String (timestamp in milliseconds)_ | Dynamic “${data.min\_date}”. Please refer to section<br>[Guidelines for Usage](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#datepicker-guidelines) |
| `max-date`<br>_String (timestamp in milliseconds)_ | Dynamic “${data.max\_date}”. Please refer to section<br>[Guidelines for Usage](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#datepicker-guidelines) |
| `name _string_`<br>**(required)** |  |
| `unavailable-dates`<br>_Array < timestamp in milliseconds: String >_ | Dynamic “${data.unavailable\_dates}”. Please refer to section<br>[Guidelines for Usage](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components#datepicker-guidelines) |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `helper-text _string_` | Dynamic “${data.helper\_text}” |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” <br>Default: True |
| `on-select-action _action_` | Only `data_exchange` is supported. |
| `init-value _string_` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component<br>Optional Form<br>Supported starting with Flow JSON version 4.0 |

The payload sent to a data channel business endpoint is a string that shows the timestamp in milliseconds.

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

# Date

Date

# (optional)

(optional)

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Guidelines for Usage

### Before flow JSON version 5.0

Due to current system limitations, the DatePicker functions correctly and as intended(that is, correct selection range is shown to the User, and accurate user-selection value is returned to the Business) as long as

- The guidelines in this section are followed
- Both the business sending the Flow and its end-users are in the same time zone.

Correct behavior is not guaranteed if businesses and end-users are in different time zones. For example, if a business operating in Sao Paulo (UTC-3) sends a Flow to a user in Manaus (UTC-4), the DatePicker does not work as expected. Do not use it if your users are in different time zones than you.

#### Handling of dates for businesses and users in the same time zone

DatePicker allows setting of date range for user selection through `min-dates` and `max-dates` fields, and also prevents selection of specific dates using the `unavailable-dates` field. If you have not supplied the date range, then by default, the component allows the user to select dates from `1 January 1900` to `31 December 2100`.

**Setting Date Parameters in the Component**

When you specify the date range or set unavailable dates, you should convert your local dates with midnight (00:00:00) as a base time to UTC timestamps.

For example, if you are a business based in India who wants to collect a date in the range `21 March 2024` to `25 March 2024`, then you should set `min-dates` and `max-dates` as `1710958020000` and `1711303620000`, respectively.

`21 March 2024, 00:00:00.000 IST` converts to `20 March 2024, 18:30:00.000 UTC` which is represented by timestamp `1710958020000`.

`25 March 2024, 00:00:00.000 IST` converts to `24 March 2024, 18:30:00.000 UTC` which is represented by timestamp `1711303620000`.

**Component Integration**

DatePicker will read the timestamps in `min-dates`, `max-dates` and `unavailable-dates` fields and convert it to the end user’s local date for displaying on the UI. In the previous example, a user in India will see dates from `21 March 2024` to `25 March 2024` in the DatePicker component.

**Processing User Selection**

Businesses will receive a UTC timestamp, which should be converted back to the business’s local time zone. Importantly, businesses should focus solely on the date portion of the resulting timestamp, disregarding the time portion. Focusing on the date portion ensures that the date remains consistent with the user’s selection. Unfortunately, this conversion will only work correctly when the business and user are in the same time zone.

For example, if you receive a timestamp `1711013400000` then convert it to your local timezone and extract the date. If you are in IST, the timestamp will convert to `21 March 2024 15:00 IST`, and you should treat `21st March 2024` as the user selected date.

#### Recommendation for navigating Time Zone differences

If you need to send flow messages to users in time zones different from yours despite reviewing the above guidelines, follow these steps to overcome the limitation:

- If you are a business based in Brazil and want to serve flows to your users across the country, then your time zone range will be `UTC-2 (Fernando de Noronha)` to `UTC-5 (Rio Branco)`.
- Add a `Dropdown` component within your Flow that allows users to select their current time zone.
- Identify the westernmost time zone from your time zone range. In our example, it is `UTC-5`.
- Provide the dates you want to collect in the westernmost time zone, using midnight as the reference time. For example, if you want to collect dates from `March 20th, 2024` to `March 25th, 2024`, then provide the timestamp in milliseconds for `March 20th, 2024 at 5 AM UTC` and `March 25th, 2024 at 5 AM UTC`.
- Convert the timestamps received from the user to their respective time zone and use the corresponding date. For example, if a user is in Sao Paulo(UTC-3) and you receive a timestamp of `1710910800000`, then convert it to `UTC-3` to get `March 20th, 2024`.

### Start from flow JSON version 5.0

DatePicker component has been updated to use a formatted date string in the format “YYYY-MM-DD”, such as “2024-10-21”, for setting and retrieving date values. This update makes the date values of the date picker unrelated to time zones, allowing businesses to send messages and collect dates from users in any time zone in a consistent manner.

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label Max Length | 40 characters |
| Helper Text Max Length | 80 characters |
| Error Message Max Length | 80 characters |

## CalendarPicker

Supported starting with Flow JSON version 6.1

The CalendarPicker component allows users to select a single date or a range of dates from a full calendar interface.

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “CalendarPicker” |
| `name _string_`<br>**(required)** |  |
| `title _string_` | Dynamic “${data.title}” <br>Only available when ‘mode’ is set to ‘range’ |
| `description _string_` | Dynamic “${data.description}” <br>Only available when ‘mode’ is set to ‘range’ |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” <br>When ‘mode’ is set to ‘range’ the value should be in ‘{“start-date”: String, “end-date”: String}’ format |
| `helper-text _string_` | Dynamic “${data.helper\_text}” <br>When ‘mode’ is set to ‘range’ the value should be in ‘{“start-date”: String, “end-date”: String}’ format |
| `required _boolean_` | Dynamic “${data.is\_required}” <br>Default: False <br>When ‘mode’ is set to ‘range’ the value should be in ‘{“start-date”: Boolean, “end-date”: Boolean}’ format |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” <br>Default: True |
| `mode _enum_` | {“single”, “range”} <br>Dynamic “${data.mode}” <br>Default: “single” <br>Allows to select one date in ‘single’ mode or start and end dates in ‘range’ mode |
| `min-date _string_` | Dynamic “${data.min\_date}” <br>Formatted date string in the format “YYYY-MM-DD” <br>Disallows selecting dates before specified min-date |
| `max-date _string_` | Dynamic “${data.max\_date}” <br>Formatted date string in the format “YYYY-MM-DD” <br>Disallows selecting dates after specified max-date |
| `unavailable-dates _array<string>` | Dynamic “${data.unavailable\_dates}” <br>Formatted date strings in the format “YYYY-MM-DD” <br>Disallows selecting specific dates, should be in the range between min-date and max-date if specified |
| `include-days`<br>_Array<enum>_ | {“Mon”, “Tue”, “Wed”, “Thu”, “Fri”, “Sat”, “Sun”} <br>Dynamic “${data.include\_days}” <br>Default: all weekdays - \[“Mon”, “Tue”, “Wed”, “Thu”, “Fri”, “Sat”, “Sun”\] <br>Enables specific weekdays, for example to enable only working days Monday through Friday and disallow selecting Saturdays and Sundays |
| `min-days _int_` | Dynamic “${data.min\_days}” <br>Available only in ‘range’ mode to set the minimum number of days between start and end dates |
| `max-days _int_` | Dynamic “${data.max\_days}” <br>Available only in ‘range’ mode to set the maximum number of days between start and end dates |
| `on-select-action _action_` | Only ‘data\_exchange’ is supported. <br>Payload that is sent to a data channel business endpoint is a string in “YYYY-MM-DD” format for ‘single’ mode or dictionary in {“start-date”:”YYYY-MM-DD”,”end-date”:”YYYY-MM-DD”} format for ‘range’ mode |
| `init-value _string_` | Dynamic “${data.init-value}” <br>When ‘mode’ is set to ‘range’ the value should be in ‘{“start-date”: String, “end-date”: String}’ format <br>Only available when component is outside Form component |
| `error-message _string_` | Dynamic “${data.error-message}” <br>When ‘mode’ is set to ‘range’ the value should be in ‘{“start-date”: String, “end-date”: String}’ format <br>Only available when component is outside Form component |

### Examples

#### CalendarPicker single mode example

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

# Single date

Single date

# Select a date

Select a date

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

#### CalendarPicker range mode example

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

Range calendar

Use this to select a date range

# Start date

Start date

# Select from date

Select from date

# End date

End date

# (optional)

(optional)

# Select to date

Select to date

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Title Max Length | 80 characters |
| Description Max Length | 300 characters |
| Label Max Length | 40 characters |
| Helper Text Max Length | 80 characters |
| Error Message Max Length | 80 characters |

## Image

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “Image” |
| `src _string_`<br>**(required)** | Base64 of an image. <br>Dynamic “${data.src}” |
| `width _int_` | Dynamic “${data.width}” |
| `height _int_` | Dynamic “${data.height}” |
| `scale-type _string_` | `cover` or `contain`<br>Default value: `contain` |
| `aspect-ratio`<br>_Number_ | Default value: 1 <br>Dynamic “${data.aspect\_ratio}” |
| `alt-text _string_` | Alternative Text is for the accessibility feature, for example Talkback and Voice over <br>Dynamic “${data.alt\_text}” |

### Image scale types

| Scale Type | Description |
| --- | --- |
| `cover` | Image is clipped to fit the image container.<br>If there is no height value (which is the default), the image will be displayed to its full width with its original aspect ratio.<br>If the height value is set, the image is cropped within the fixed height. Depending on the image whether it is portrait or landscape, image is clipped vertically or horizontally. |
| `contain` | Image is contained within the image container with the original aspect ratio.<br>If there is no height value (which is the default), the image will be displayed to its full width with its original aspect ratio.<br>If the height value is set, the image is contained in the image container with the fixed height and the original aspect ratio.<br>Developers should consider setting a specific height, width, and aspect ratio for images whenever using `contain`. On Android devices WhatsApp sets a default height value of 400, which may create some unwanted spacing. |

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

![](<Base64-Image-Removed>)

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Max number of images per screen<br>Recommended image size<br>Total data channel payload size<br>Supported images formats | 3<br>Up to 300kb<br>1 Mb<br>JPEG<br>PNG |

## If

Supported starting with Flow JSON version 4.0

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “If” |
| `condition _string_`<br>**(required)** | Boolean expression, it allows both dynamic and static data. Check section below for more info. |
| `then`<br>**(required)** _Array of Components_ | The components that will be rendered when `condition` is `true`. Allowed components: “TextHeading”, “TextSubheading”, “TextBody”, “TextCaption”, “CheckboxGroup”, “DatePicker”, “Dropdown”, “EmbeddedLink”, “Footer”, “Image”, “OptIn”, “RadioButtonsGroup”, “Switch”, “TextArea”, “TextInput” and “If”\*. It is allowed to nest up to 3 “If” components.<br>From V7.1 ChipsSelector is also allowed together with all the previous listed components. |
| `else`<br>_Array of Components_ | The components that will be rendered when `condition` is `false`. Allowed components: “TextHeading”, “TextSubheading”, “TextBody”, “TextCaption”, “CheckboxGroup”, “DatePicker”, “Dropdown”, “EmbeddedLink”, “Footer”, “Image”, “OptIn”, “RadioButtonsGroup”, “Switch”, “TextArea”, “TextInput” and “If”\*. It is allowed to nest up to 3 “If” components.<br>From V7.1 ChipsSelector is also allowed together with all the previous listed components. |

### Supported operators

| Operator | Symbol | Types allowed | Description and examples |
| --- | --- | --- | --- |
| `Parentheses` | `()` | `boolean`<br>`number`<br>`string` | Parentheses define the precedence of operations, or let you perform boolean operations where one of the sides is the result of a number or string comparison. Parentheses always require an operation within them. One expression can contain multiple parentheses. Examples: <br>- `${form.opt_in} \|\| (${data.num_value} > 5)`<br>- `${form.opt_in} && (${form.address} != '')`<br>- `!${form.value1}` |
| `Equal to` | `==` | `boolean`<br>`number`<br>`string` | It is used to compare booleans, numbers, and strings. Both sides should have the same type and at least one of them should contain a dynamic variable. Examples: <br>- `${form.opt_in} == true`<br>- `${data.num_value} == 5`<br>- `${form.city} == 'London'` |
| `Not equal to` | `!=` | `boolean`<br>`number`<br>`string` | It is used to compare booleans, numbers, and strings. Both sides should have the same type and at least one of them should contain a dynamic variable. Examples: <br>- `${form.opt_in} != true`<br>- `${data.num_value} != 5`<br>- `${form.city} != 'London'` |
| `AND` | `&&` | `boolean` | The `AND` operator performs the boolean `AND` operation. The `AND` operator evaluates as true only if both sides are true. This operator has high priority, i.e. it will be evaluated before other operators. The exception is parentheses, if one of the sides contain an opening or closing parenthesis, then the parenthesis is evaluated first. Example: <br>- `${form.opt_in} && ${data.boolean_value}` |
| `OR` | `||` | `boolean` | It performs the boolean `OR` operation. It evaluates as true if at least one side is true. Example: <br>- `${form.opt_in} \|\| ${data.boolean_value}` |
| `NOT` | `!` | `boolean` | It performs the boolean `NOT` operation. It negates the statement after it. It can be used before immediately `boolean` values or parentheses (that will result into boolean values) Examples: <br>- `!(${form.opt_in} \|\| ${data.boolean_value})`<br>- `!(${data.num_value} > 5)`<br>- `!${form.value1}` |
| `Greater than` | `>` | `number` | It is used to compare to numbers. At least one of them should be a dynamic variable. Examples: <br>- `${data.num_value} > 5`<br>- `${data.num_value} > ${data.num_value2}` |
| `Greater than or equal to` | `>=` | `number` | It is used to compare to numbers. At least one of them should be a dynamic variable. Examples: <br>- `${data.num_value} >= 5`<br>- `${data.num_value} >= ${data.num_value}` |
| `Less than` | `<` | `number` | It is used to compare to numbers. At least one of them should be a dynamic variable. Examples: <br>- `${data.num_value} < 5`<br>- `${data.num_value} < ${data.num_value2}` |
| `Less than or equal to` | `<=` | `number` | It is used to compare to numbers. At least one of them should be a dynamic variable. Examples: <br>- `${data.num_value} == 5`<br>- `${data.num_value} <= ${data.num_value}` |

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

# Animal

Animal

# (optional)

(optional)

# Type: cat

Type: cat

# It is not a cat

Complete

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Rules

#### Condition

- Should have at least one dynamic value (e.g. `${data...}` or `${form...}`).
- Should always be resolved into a boolean (i.e. no strings or number values).
- Can be used with literals but should not only contain literals.

- `Footer` can be added within `If` only in the first level, not inside a nested `If`.
- If there is a `Footer` within `If`, it should exist in both branches (i.e. `then` and `else`). This means that `else` becomes mandatory.
- If there is a `Footer` within `If` it cannot exist a footer outside, because the max count of `Footer` is 1 per screen.

### Limitations and restrictions

The table below show examples of limitations and validation errors that will be shown for certain cases.

| Scenario | Validation error shown |
| --- | --- |
| - `Given` there is a footer component inside `then`<br>- `And``else` is not defined<br>- `When` validating the flow<br>- `Then` it should show a validation error | Missing Footer inside one of the if branches. Branch “else” should exist and contain one Footer. |
| - `Given` there is a footer component inside `then`<br>- `And` there is no footer inside `else`<br>- `When` validating the flow<br>- `Then` it should show a validation error | Missing Footer inside one of the if branches. |
| - `Given` there is no footer component inside `then`<br>- `And` there is a footer inside `else`<br>- `When` validating the flow<br>- `Then` it should show a validation error | Missing Footer inside one of the if branches. |
| - `Given` there is a footer component inside `then`<br>- `And` there is a footer component inside `else`<br>- `And` there is a footer component outside the `If`<br>- `When` validating the flow<br>- `Then` it should show a validation error | You can only have 1 Footer component per screen. |
| - `Given` there is an empty array defined for `then`<br>- `When` validating the flow<br>- `Then` it should show a validation error | Invalid value found at: “$root/screens/path\_to\_your\_component/then” due to empty array. It should contain at least one component. |

## Switch

Supported starting with Flow JSON version 4.0

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “Switch” |
| `value _string_`<br>**(required)** | A variable that will have its value evaluated during runtime. Example<br>- `${data.animal}` |
| `cases`<br>**(required)** _Map of Array of Components_ | Each property is a key (string) that maps to an Array of Components. When the `value` matches the key, it renders its array of components. Allowed components: “TextHeading”, “TextSubheading”, “TextBody”, “TextCaption”, “CheckboxGroup”, “DatePicker”, “Dropdown”, “EmbeddedLink”, “Footer”, “Image”, “OptIn”, “RadioButtonsGroup”, “TextArea”, “TextInput”.<br>From V7.1 ChipsSelector is also allowed together with all the previous listed components. |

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

# Animal

Animal

# (optional)

(optional)

# Type: cat, dog or anything else

Type: cat, dog or anything else

# It is neither a cat nor a dog

Complete

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Rules

#### Cases

- Should have at least one value. It cannot be empty (e.g. `"cases": {}`)

### Limitations and restrictions

The table below show examples of limitations and validation errors that will be shown for certain cases.

| Scenario | Validation error shown |
| --- | --- |
| - `Given` there is a `Switch` component<br>- `And` its `cases` property is empty<br>- `When` validating the flow<br>- `Then` it should show a validation error | Invalid empty property found at: “$root/screens/path\_to\_your\_component/cases”. |

## Media upload

Please refer to the specific page for [media upload components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/media_upload).

## Navigation List

Supported from Flows v6.2+.

The NavigationList component allows users to navigate effectively between different screens in a Flow, by exploring and interacting with a list of options. Each list item can display rich content such as text, images, and tags.

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “NavigationList” |
| `name _string_`<br>**(required)** |  |
| `list-items`<br>**(required)** _array_ | Dynamic “${data.list\_items}” |
| `label _string_` | Dynamic “${data.label}” |
| `description _string_` | Dynamic “${data.description}” |
| `media-size _enum_` | {‘regular’,’large’} <br>Default: ‘regular’ <br>Dynamic “${data.media-size}” |
| `on-click-action`<br>_action_ | `data_exchange` and `navigate` are supported. |

Each item in the list of items supports the following properties:

| Parameter | Description |
| --- | --- |
| `main-content`<br>**(required)** _object_ | - **(required)** title <string><br>  <br>- description <string><br>  <br>- metadata <string> |
| `end`<br>_object_ | - title <string><br>  <br>- description <string><br>  <br>- metadata <string> |
| `start`<br>_object_ | - **(required)** image <base64 encoding of an image><br>  <br>- alt-text <string> |
| `badge _string_` |  |
| `tags`<br>_Array<string>_ |  |
| `on-click-action`<br>_action_ | `data_exchange` and `navigate` are supported. |

Images in WebP format are not supported on iOS versions prior to iOS 14.

The `on-click-action` is required for the component, and it can be defined either:

- Once at component-level and it will apply the same action for all items in the list.

- Individually, on each item in the list to allow for different actions to be triggered.


### Example

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

FIRST\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

- Home InsuranceSafeguard your home against natural disasters, theft, and accidents









$100/ month

- Health InsuranceGet essential coverage for doctor visits, prescriptions, and hospital stays









$80/ month

- Intergalactic InsuranceEnjoy coverage for asteroid collisions, alien encounters, and other risks









$1.000/ month

- Time Travel InsuranceReady for paradox-related damages or unforeseen consequences of altering history









$980/ month

- Dream Loss InsuranceProtection from recurring nightmares or lost opportunities due to poor sleep









$540/ month


Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Dynamic example

In this dynamic example, you can see that `list-items` references the `insurances` of type `array` defined before it using `insurances`. When defining such a structure, you need to specify `items` in the `array`, which will be of type `object`. Then inside the `items` object, you have a `properties` dictionary with `id` and `main-content` just like in the static declaration. Both `id` will always be of type `string` and `main-content` will always be of type `object`, and accompanied by a definition of its structure. Within the `insurances` array, you must define concrete examples in the `__example__` field.

Flow JSON

{

Enter to Rename, Shift+Enter to Preview

Preview

Run

Settings

​

Select screen

FIRST\_SCREEN

​

![](https://static.xx.fbcdn.net/rsrc.php/yP/r/Ei8b9RGc2VT.svg)

* * *

Preview Flow

- Home InsuranceSafeguard your home against natural disasters, theft, and accidents.

- Health InsuranceGet essential coverage for doctor visits, prescriptions, and hospital stays.


Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

### Limits and restrictions

- The `Navigation List` component cannot be used on a terminal screen.

- There can be at most 2 `Navigation List` components per screen.

- The `Navigation List` components cannot be used in combination with any other components in the same screen.

- There can be only one item with a `badge` per list.

- The `end` add-on cannot be used in combination with `media-size` set to `large`.

- The `on-click-action` cannot be defined simultaneously on component-level and on item-level.


#### Component restrictions

| Property | Limit / Restriction |
| --- | --- |
| list-items | minimum 1 and maximum 20 items<br>Content will not be rendered if the limit is reached |
| label | 80 characters<br>Content will truncate if the limit is reached |
| description | 300 characters<br>Content will truncate if the limit is reached |

#### List items restrictions

Content over the limit specified will not be rendered.

| Add-on / property | Property | Limit / Restriction |
| --- | --- | --- |
| start | image | 100KB<br>Images over the limit will be replaced by a placeholder |
| main-content | title<br>description<br>metadata | 30 characters<br>20 characters<br>80 characters |
| end | title<br>description<br>metadata | 10 characters<br>10 characters<br>10 characters |
| badge |  | 15 characters |
| tags |  | 15 characters<br>3 items |

## Chips Selector

Chips Selector component allows users to pick multiple selections from a list of options.

Supported starting with Flow JSON version 6.3

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “ChipsSelector” |
| `data-source _array_`<br>**(required)** | Dynamic “${data.data\_source}”<br>_Array< id: String, title: String, enabled: Boolean, on-select-action: {name: 'update\_data', payload: {...}}, on-unselect-action: {name: 'update\_data', payload: {...}} >_ |
| `name _string_`<br>**(required)** |  |
| `min-selected-items _int_` | Dynamic “${data.min\_selected\_items}” |
| `max-selected-items _int_` | Dynamic “${data.max\_selected\_items}” |
| `enabled _boolean_` | Dynamic “${data.is\_enabled}” |
| `label _string_`<br>**(required)** | Dynamic “${data.label}” |
| `required _boolean_` | Dynamic “${data.is\_required}” |
| `visible _boolean_` | Dynamic “${data.is\_visible}” <br>Default: True |
| `description _string_` | Dynamic “${data.description}” |
| `init-value _array<string>` | Dynamic “${data.init-value}” <br>Only available when component is outside Form component |
| `error-message _string_` | Dynamic “${data.error-message}” <br>Only available when component is outside Form component |

If `on-unselect-action` is not added, `on-select-action` will continue to handle both selection and unselection events. However, if `on-unselect-action` is defined, it will exclusively handle unselection, while `on-select-action` will be used solely for selection.

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Label<br>Description<br>Min # of options<br>Max # of options | 80 Characters<br>300 Characters<br>2<br>20 |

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

Personalize your experience(optional)

Choose your interests to get personalized design ideas and solutionChoose up to 2 options.

🏡 Room layouts

💡 Lighting

🛠️ Renovation

📐 Room layouts

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Image Carousel

The Image Carousel component allows users to slide through multiple images.

Supported from Flows v7.1+.

| Parameter | Description |
| --- | --- |
| `type _string_`<br>**(required)** | “ImageCarousel” |
| `images`<br>**(required)** _array_ | Dynamic “${data.images}” |
| `aspect-ratio _string_` | Either “4:3” or “16:9”.<br>Default: “4:3”. |
| `scale-type _string_` | Either “contain” or “cover”.<br>Default: “contain”. |

Each item in the list of images supports the following properties:

| Parameter | Description |
| --- | --- |
| `src _string_`<br>**(required)** | Base64 of an image. |
| `alt-text _string_`<br>**(required)** | Alternative text for accessibility purposes. |

### Limits and restrictions

| Type | Limit / Restriction |
| --- | --- |
| Min # of images<br>Max # of images<br>Max # of ImageCarousel per screen<br>Max # of ImageCarousel per Flow | 1<br>3<br>2<br>3 |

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

![Landscape image. Image 1 of 3. Swipe with three fingers to see more images.](<Base64-Image-Removed>)

![Square image. Image 2 of 3. Swipe with three fingers to see more images.](<Base64-Image-Removed>)

![Portrait image. Image 3 of 3. Swipe with three fingers to see more images.](<Base64-Image-Removed>)

Continue

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Dynamic components

If you check the attribute model of certain components (`Dropdown`, `DatePicker`, `RadioButtonsGroup`, and `CheckboxGroup`), you will find that some of them accept the `on-xxxx-action` attribute. This attribute allows the component to trigger a data-exchange action. It can be used in the following scenarios:

1. When a user selects a date in the DatePicker component.
2. When the business needs to fetch available data (such as table slots or tickets) for this selected date by calling a data\_exchange action.
3. Once the data is received, the user will see an updated screen with new data.

## Prerequisites

The following steps require communication between the client and the business server. Please ensure that you have configured the data channel before attempting to use this feature.

## Step 1 - Defining the layout

Begin with a minimal example, consisting of an empty form and a CTA button, and gradually add more components.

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

Book

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

Suppose you want to build a simple form that takes a date and displays the list of available time slots. First, add a `DatePicker` component:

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

# Select a date

Select a date

# (optional)

(optional)

Book

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

Next step is to add a `Dropdown` to display all available time slots:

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

# Select a date

Select a date

# (optional)

(optional)

# Pick a slot

Pick a slot

# Pick a slot

(optional)

Book

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Step 2 - Defining 3P data

Until now, the examples have used static mock data, but now you can connect a screen with dynamic data. Dynamic data can originate from various sources:

1. Initial message payload
2. `navigate` \- transitioning from the previous screen using a `navigate` action
3. `data_exchange` \- a request to the business server

In this example, assume that the data will come from a `data_exchange` request. So, instruct Flow JSON to use the data channel request by providing the `"data_api_version": "3.0"` property.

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

# Select a date

Select a date

# (optional)

(optional)

# Pick a slot

Pick a slot

# Pick a slot

(optional)

Book

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Step 3 - Allowing DatePicker to make a request to the server

Provide `"on-select-action"` to the `DatePicker` component so you can execute the call to the business server. In the `payload`, you can pass any data you want to the business server to understand the type of request.

```
{
   "on-select-action":{
      "name":"data_exchange",
      "payload":{
         "date":"${form.date}",
         "component_action":"update_date"
      }
   }
}
```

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

# Select a date

Select a date

# (optional)

(optional)

# Pick a slot

Pick a slot

# Pick a slot

(optional)

Book

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

In this example, send the value of the field `date` to the action payload, and also add some static data `"component_action": "update_date"` to help the server recognize the type of request. There is no strict format here; you can choose whatever works for your case.

Now when you try to select a date, a `data_exchange` request will be executed. The server may return the data that can change the UI. For now, your Flow doesn’t expect or use any data from the server. Fix it by first defining the data model that you expect for a screen.

## Step 4 - Define a server data model

Declare a `data` property for the screen outlining the data that you expect to receive from the server. In this case, you want to receive an `available_slots` array with time slot options.

It should have the following model. The `__example__` field is mock data used to display the data within the web preview.

```
{
    "available_slots": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": { "id": {"type": "string"}, "title": {"type": "string"} }
        },
        "__example__": [ {"id": "1", "title": "08:00"}, {"id": "2", "title": "09:00"} ]
    }
}
```

It means that the expected payload to be returned from server can look like the following:

```
{
    "version": "3.0",
    "screen": "BOOKING",
    "data": {
       "available_slots": [ {"id": "1", "title": "08:00"}, {"id": "2", "title": "09:00"} ]
    }
}
```

So your Flow JSON now should look like the following:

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

# Select date

Select date

# Time

Time

# Time

(optional)

Start

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Step 5 - Control visibility of the component

Now, when you select a date in `DatePicker`, the application will send a request to the business server to get available time slots. However, you don’t want a `Dropdown` to be visible until there is data to display. How can you hide it?

For this purpose, you can use the `visible` attribute on `Dropdown` and connect it with server data. The business server can control the visibility of the component based on a set condition.

So, you need to make the following changes:

1. Define `is_dropdown_visible` in the `data` model of the screen.
2. Connect a property via dynamic binding `"visible": "${data.is_dropdown_visible}"`.
3. Ensure that the server returns the correct data.

**Update your code:**

_NOTE: The current version of the playground doesn’t support endpoint requests_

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

# Select date

Select date

Start

Managed by the business. Learn more [Learn more](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components)

## Summary

You now have a dynamic component set up. If you’re facing any challenges, you can ask a question on the developer forum.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *