<!-- source: https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/set-up-whatsapp-echo-bot -->
WhatsApp Business Platform

Was this helpful?

# Create a test webhook endpoint

Updated: May 21, 2026

Copy for LLM

[View as Markdown](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/set-up-whatsapp-echo-bot.md)

If you aren’t ready to create your own webhook endpoint yet, you can deploy a test webhook app on [Render.com⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.render.com%2F&h=AUBNy1vNoHmp6eOvBMOAij08ni7xAG3BSrEzqhuHuy2wK97nMAZQpFBhmxkEfwoSrAqQtMoh8nlUc5G2zeMoc5JBHyvd6SrjQygxnpKNvJY1GrrhQ49X_gH5I6dI5nCqi-SIG1CmkdGm2Q) that accepts webhook requests and dumps their contents to Render’s console.

_Only use this app for testing purposes._

## Requirements

- A [Render⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.render.com%2F&h=AUBNy1vNoHmp6eOvBMOAij08ni7xAG3BSrEzqhuHuy2wK97nMAZQpFBhmxkEfwoSrAqQtMoh8nlUc5G2zeMoc5JBHyvd6SrjQygxnpKNvJY1GrrhQ49X_gH5I6dI5nCqi-SIG1CmkdGm2Q) account.
- A [GitHub⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Fwww.github.com%2F&h=AUBNy1vNoHmp6eOvBMOAij08ni7xAG3BSrEzqhuHuy2wK97nMAZQpFBhmxkEfwoSrAqQtMoh8nlUc5G2zeMoc5JBHyvd6SrjQygxnpKNvJY1GrrhQ49X_gH5I6dI5nCqi-SIG1CmkdGm2Q) account.

## Step 1: Create a GitHub repository

Sign into your GitHub account and create a new repo (public or private) with a name of your choice. Within the repo, create an `app.js` file and paste this code into it:

```
// Import Express.js
const express = require('express');

// Create an Express app
const app = express();

// Middleware to parse JSON bodies
app.use(express.json());

// Set port and verify_token
const port = process.env.PORT || 3000;
const verifyToken = process.env.VERIFY_TOKEN;

// Route for GET requests
app.get('/', (req, res) => {
  const { 'hub.mode': mode, 'hub.challenge': challenge, 'hub.verify_token': token } = req.query;

  if (mode === 'subscribe' && token === verifyToken) {
    console.log('WEBHOOK VERIFIED');
    res.status(200).send(challenge);
  } else {
    res.status(403).end();
  }
});

// Route for POST requests
app.post('/', (req, res) => {
  const timestamp = new Date().toISOString().replace('T', ' ').slice(0, 19);
  console.log(`\n\nWebhook received ${timestamp}\n`);
  console.log(JSON.stringify(req.body, null, 2));
  res.status(200).end();
});

// Start the server
app.listen(port, () => {
  console.log(`\nListening on port ${port}\n`);
});
```

## Step 2: Deploy a Node Express app on Render

Follow Render’s instructions for [deploying a Node Express app⁠](https://l.facebook.com/l.php?u=https%3A%2F%2Frender.com%2Fdocs%2Fdeploy-node-express-app&h=AUBNy1vNoHmp6eOvBMOAij08ni7xAG3BSrEzqhuHuy2wK97nMAZQpFBhmxkEfwoSrAqQtMoh8nlUc5G2zeMoc5JBHyvd6SrjQygxnpKNvJY1GrrhQ49X_gH5I6dI5nCqi-SIG1CmkdGm2Q), with these differences:

- Skip step 1.
- Use these settings for step 3:
  - Build command: `npm install express`
  - Start command: `node app.js`
  - In the **Environment Variables** section, add the variable `VERIFY_TOKEN` and set it to a string of your choice (for example, `vibecode`).

When you’re done, click the **Deploy your web service** button. Clicking **Deploy your web service** takes you to the app log where you will see your app being built, which can take a few minutes. You’ll know it’s done when you see “Your service is live” in the log.

![Render test webhook app Events page with app log highlighting the Your service is live message](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/518314752_779138407775567_4233589617658404934_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=dhxGWg3NQWoQ7kNvwEOfM8w&_nc_oc=Adr7DsI6NZYFrVaOTxaP0vpKSTANB4nrFV2NgS8aawdToG9FqCRQSLP9OeDPPE49mxY&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ReQWOU_VuDr-u6vzEFy_jw&_nc_ss=7b289&oh=00_AQQ_EueUd6q12eXoa77bxUFw6WT_mqNVOkuDP8CcZi7jXA&oe=6B193EC5)

Copy your deployed test webhook app URL, which appears at the top of the page under your GitHub repo name. (If you view the URL, you’ll get a 403 error, which is expected).

## Step 3: Add your test webhook app URL to your Meta app

Open a new window/tab, and navigate to the (Meta) [App Dashboard](https://developers.facebook.com/apps) \> **WhatsApp** \> **Webhooks** \> **Configuration** panel.

Paste your test webhook app URL in the **Callback URL** field, and add the `VERIFY_TOKEN` environment variable string you set earlier to the **Verify token** field, then click **Verify and save**.

![App Dashboard WhatsApp Configuration panel highlighting the Callback URL and Verify token fields](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/518348561_1679202599393717_3427225193188619311_n.png?_nc_cat=111&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=G3713d1DKXIQ7kNvwFodv-W&_nc_oc=Adoe6iUh88796a8WFsRegrm7D-N97grdtfjMzzBuoR-gfuTL1e67OnPlqucWIkdZczI&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ReQWOU_VuDr-u6vzEFy_jw&_nc_ss=7b289&oh=00_AQQR5VySPiTUubfUx_WUCslHfJPkS494NBKX9HafkjeJZQ&oe=6B193670)

If verification is successful, the Meta app dashboard should refresh and you should see a list of webhook fields you can subscribe to.

_Subscribe to the **messages** webhook field if you haven’t already._

Also, in Render’s app log, if you see “WEBHOOK VERIFIED”, your test webhook app URL has been successfully verified.

![Render test webhook app log highlighting the WEBHOOK VERIFIED message confirming successful verification](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/516871315_2146397049169598_3394446764023076795_n.png?_nc_cat=101&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=USyepwaYTjoQ7kNvwEdefzi&_nc_oc=AdqkW0MYyPrA_qgw6-se8r2kFN2VGmCrV28PrkyBhd1Bx6LCAiy0Z3JyTesXapPaHqM&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ReQWOU_VuDr-u6vzEFy_jw&_nc_ss=7b289&oh=00_AQTORaYP3odr7Orf5qLlGGnUCuA65NZL_XHHQPhPGJDQOQ&oe=6B195F10)

## Step 4: Send a test message

Back in the Meta app dashboard **Configuration** panel, scroll down to the **messages** webhook field, subscribe to the field if you haven’t already, then click the **Test** link.

![App Dashboard Configuration webhook fields list highlighting the messages field set to Subscribed with a Test link](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/518357131_2083466912058941_6508814785021877118_n.png?_nc_cat=100&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=Ooxf7qheWUsQ7kNvwFoscjk&_nc_oc=AdrE_1YTNSsEzY4WiwALX02vIc88fE_hzl4SOpJTfYzrxmh1tIsrC_CK6SpXmp4on54&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ReQWOU_VuDr-u6vzEFy_jw&_nc_ss=7b289&oh=00_AQShZcrJ5lt5S7og1O4bHWI2qpTUpWEaZCZ6UqnmqxHDbw&oe=6B196CCB)

Clicking the **Test** link sends a test message to your test webhook app. Confirm that it appears in Render app log with “Webhook received” followed by a test JSON payload:

![Render test webhook app log highlighting a Webhook received entry followed by a test JSON payload](https://scontent-lax3-1.xx.fbcdn.net/v/t39.2365-6/516488905_709538035232698_4800340255912767794_n.png?_nc_cat=105&_nc_map=urlgen_bucketless&ccb=1-7&_nc_sid=e280be&_nc_ohc=X4osLBjbZooQ7kNvwH7IAXj&_nc_oc=Adprr70GSa9rLg10qxm6s_eUcqGddmOBCJ36EDQsMwNieG4iYZBO08b1cGFCRYRYUXM&_nc_zt=14&_nc_ht=scontent-lax3-1.xx&_nc_gid=ReQWOU_VuDr-u6vzEFy_jw&_nc_ss=7b289&oh=00_AQT0aHw6HE4K-2AAgFgo_tGX9DSFDLrvY-cl5VIqlgkYvg&oe=6B1957C1)

## Troubleshooting

If the test **messages** webhook doesn’t appear in the Render app dashboard log:

- Confirm that you successfully added your test webhook app URL to your Meta app (Step 3).
- Confirm that your app is subscribed to the **messages** webhook field.
- Make sure you are sending a **messages** test webhook; some test webhooks only work when your app is in Live mode, while others only work in Development mode ( **messages** test webhooks work in both modes).

Did you find this page helpful?

![Thumbs up icon](https://static.xx.fbcdn.net/rsrc.php/yR/r/OEXJ0_DJeZv.svg)

![Thumbs down icon](https://static.xx.fbcdn.net/rsrc.php/yb/r/qKPgNVNeatU.svg)

* * *