<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-experience -->
WhatsApp Business Platform

Was this helpful?

# WhatsApp Manager experience

Updated: Nov 5, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-experience.md)

Use WhatsApp Manager to set a max price as you create or edit a marketing template, compare delivery and cost [estimates](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing#estimate-reach-and-costs) across max prices, then review pricing in the template list or template insights. To use max price, you must be [enrolled](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/enroll-max-price).

Max price enters **open beta on October 1, 2026** and will be available to partners and businesses globally. ( [Geographic restrictions](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/get-started#geographic-availability-of-features) apply).

## About max price

When you set a maximum price, you set the ceiling (the most you’re willing to pay) per delivered message. You pay your max price or lower per message delivered. With max price, you can:

- **Maintain delivery rates similar to current WhatsApp marketing campaigns while potentially lowering costs**
- **Spend less per message and target a broader range of WhatsApp user cohorts** (Re-engage dormant or lapsed audiences at a max price lower than the fixed published rate, so reaching these audiences is more economical.)
- **Maximize delivery in peak moments for your most valuable WhatsApp users** (Some high-demand WhatsApp users are competitive to reach; by setting a higher max price to reach these users, you can increase delivery rates.)

View our [explainer asset on Highspot](https://l.facebook.com/l.php?u=https%3A%2F%2Fview-su2.highspot.com%2Fviewer%2F414de8935d4e521709864996492e4c82&h=AUAzr5vW5Y_bMYdI8nCff0r7WnNus4sFOA-zg1v1_qOreGSKsdx0RaOsPrvQuubhU6QHcLmwAjC9h1CkpcmIIvogdFs0diLtagVa9ItPzVTr5e-u69olNZORgQMo-Nx_RUmh8TR7h3twLg) to learn more.

## Set a template’s pricing

To set pricing when you create or edit a marketing message template:

1. In WhatsApp Manager, go to **Templates** \> **Manage templates** and select **Create template**, or edit an eligible template.
2. Select the **Marketing** category and continue to **Edit template**.
3. In the **Pricing** section, select one of the following options:

   - **Set maximum price** — Select the country where most recipients are located to see a suggested maximum price, and then enter your **Maximum price** per 1,000 message deliveries. The **Estimated results** panel updates with projected cost and delivery. You can also [set a different max price for specific countries](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/whatsapp-manager-experience/#set-max-price-overrides-for-specific-countries).
   - **Use default price** — Your business is charged the published rate for the country where each WhatsApp user is located. You don’t need to select a country or enter an amount.

![WhatsApp Manager template editor showing maximum price settings and estimated results](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/898864514_1667109111814403_1691923654324747364_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=7hqf2MkBxTIQ7kNvwEp1BO0&_nc_oc=AdpioXgtoMkvpyZQkMvfpL2wwfO7TiFTpTSnvNOedzz8eI0PB8oczTyXzKQGGGIfUhE&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQQ0C55xnObIGNWb6laEfn1rUjG5RTxM6CkXtGOiXinv1w&oe=6B18B1F7)

![WhatsApp Manager template editor showing the default price option selected](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/805959507_1608412454350736_7256321449639983906_n.png?_nc_cat=103&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=UfMfV6oxeScQ7kNvwFS34jE&_nc_oc=AdpzEumDzu78ZFv-R54uhvHD7SZZi4_SZ96hRBc7YW7dIgyC8lSU5tEssb7G7JjEQbs&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQRsyJnPz-KVVrT47K-7duTGq6LiWXvMx7c5Sz603H0cSw&oe=6B18C1D7)

## Set max price overrides for specific countries

When you select **Set maximum price**, you can raise or lower the max price for WhatsApp users in specific countries without creating a separate template for each country. Each override is a multiplier applied to the template’s **Maximum price**:

Max price for a country = **Maximum price** x **Bid amount multiplier**

Meta determines each WhatsApp user’s country from their phone number. Countries you don’t add use the **Maximum price** unchanged. As with any max price, you pay a country’s max price or lower per message delivered.

To add country overrides:

1. In the **Pricing** section, select **Set maximum price** and enter your **Maximum price**.
2. Select **Set different maximum prices by country or region**. A row appears for your first country.

![WhatsApp Manager Pricing section with Set different maximum prices by country or region selected and an empty country row](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/903929507_1667109058481075_3277362580964408247_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Pxvine9atrcQ7kNvwEdNmEG&_nc_oc=AdpdlexGY0kXKiFFkn_THdkL9PmIbjmzkQipiNkHYMAT-e0ub9BqKV2i_3OPe5hWUxQ&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQQlAkdysDvborP96-q_0BEvwtxHEy-KMXU5NE93qx9aNw&oe=6B18A339)

3. Select a **Country** and enter a **Bid amount multiplier** greater than 0 and no more than 10. A multiplier above 1 raises the max price for that country, which can increase delivery rates and cost per delivery. A multiplier below 1 lowers it. The **Approximate max price** field shows the resulting max price for that country.
4. To add another country, select **Add country**. To remove a country, select **X** next to it.

In this example, the **Maximum price** is $10. A multiplier of 2 for Hong Kong sets its max price to $20, and a multiplier of 0.8 for Mexico sets it to $8. All other countries use $10.

![WhatsApp Manager Pricing section with country overrides for Hong Kong at a multiplier of 2 and Mexico at a multiplier of 0.8](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/898864713_1667109088481072_1509401264024261275_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=o63-MxxeW7oQ7kNvwEBqHjX&_nc_oc=AdrL20BIMXLJYQinpZnE0arVgLW4AkfjwRUQMkAyAoH3NghWCjQH0Kmya-cRGoo6DAM&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQQoJxXkWXzchNQjUeiaE6stZpG3gbfSjkHFMCxiE9t0xw&oe=6B18B028)

If you switch the template to **Use default price**, its country overrides are removed. If you switch back to **Set maximum price** later, add the overrides again.

## View estimated results

When you select **Set maximum price**, the **Estimated results** panel displays:

- **Estimated cost per 1,000 people**
- **Estimated delivery per 1,000 people**

The estimates use historical Marketing Messages API data for the values you enter. Select a time window, such as **Based on the last 7 days**, to control the data used for the estimate. Actual results can vary.

## View pricing in Manage templates

The **Pricing** column in the **Manage templates** table displays each template’s pricing:

- **$X.XX · Maximum price** — The template has a maximum price. The amount is shown per 1,000 delivered messages.
- **Varies by country · Default price** — The template uses the published rate for each recipient’s country.

Use the information icon in the column heading to learn how each value is charged.

![WhatsApp Manager Manage templates table showing maximum price and default price values in the Pricing column](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/797754729_1608412507684064_6221761931106700034_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=ryKsqmPxvogQ7kNvwE9j40D&_nc_oc=AdqAnBdvgOq8kw5zI2cBHu1-0BKoOzJmV_Gh6ylei6WZ3xffD8GAXZtmghxdshEYh8M&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQQhGiIvXly5NF4JL_4D1sUcgl3gbjhyUBXzWO_Ilx_sUA&oe=6B18B3F6)

## View max price in template insights

On a template’s **Insights** page, view the maximum price per message under **Cost per message delivered**. Use this value to compare the price you set with the template’s delivery performance.

![WhatsApp Manager template Insights page showing maximum price per message under Cost per message delivered](https://scontent-lax7-1.xx.fbcdn.net/v/t39.2365-6/805588444_1608412511017397_8195632559158295805_n.png?_nc_cat=104&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=9fv9Sw0VQJkQ7kNvwEzGQIv&_nc_oc=Adqvgryx8U2CWjAQ7l3OwcHNSQRxxv9eMECMrnZFumA4XSAiRCK1GIYrXjXcAoRKvbE&_nc_zt=14&_nc_ht=scontent-lax7-1.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQTE5WjM6vOEalErJuyqg-Ev5b1ZSs2UuKmxDGx4NKHtmA&oe=6B18D614)

## Duplicate a template

Duplicate an approved marketing template to send the same content at a different max price. For eligibility, duplicate caps, and how duplicates work, see [Duplicate a template with a new max price](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/duplicate-templates).

You can duplicate a template if:

- It’s in the **Marketing** category.
- Its status is **Active** (approved).
- It hasn’t reached its [duplicate cap](https://developers.facebook.com/documentation/business-messaging/whatsapp/marketing-messages/pricing/duplicate-templates#duplicate-caps) of up to 25 duplicates, based on your business’s trust level.

To duplicate a template:

1. In WhatsApp Manager, go to **Templates** \> **Manage templates** and select the checkbox next to the template you want to duplicate.
2. Select **Duplicate** above the template list.

![WhatsApp Manager Manage templates list with one template selected and the Duplicate button above the list](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/903190137_1667109105147737_6039420953707248375_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=xSpv7DbdnvMQ7kNvwHPXc3e&_nc_oc=Adr23MWxRk5PxKnZb_e5PP8ohD1eEIdsrZhvX_cMHDWWlR_uh0vPXYCcZbCRYl6Gojg&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQRonCEhIkDZ25KYHfGUhUjPB803_85lJ5p8ZCAyN7yNkQ&oe=6B18C397)

3. In the **Duplicate template** dialog, enter a new **Template name**.

![Duplicate template dialog with a Template name field and Cancel and Create buttons](https://scontent-lax3-2.xx.fbcdn.net/v/t39.2365-6/904680870_1667109095147738_8054097231056115252_n.png?_nc_cat=102&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=hvxaTyTb46QQ7kNvwET2vbQ&_nc_oc=AdrHGJpkuX8Lvl0JC36P1tMkNsnS6okJNq_256G8LE8GKTwpFdYW3j0P1PClmaXlEF4&_nc_zt=14&_nc_ht=scontent-lax3-2.xx&_nc_gid=4juUNPKW3cZjH2Ib8gI5GQ&_nc_ss=7b289&oh=00_AQTuLo7Qp0EEffY4Zd4_wQC2ikFUzHBFK0zFniPNJGEExQ&oe=6B18CA16)

4. Select **Create**. This creates the duplicated template and opens it in the template editor, where you can edit its **Maximum price** if needed.

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *