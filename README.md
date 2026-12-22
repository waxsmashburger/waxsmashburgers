# WAX Smash Burgers website

`website/` is plain HTML, CSS and JavaScript. There is no build step.

## 1. Connect the Google Sheet

1. Create a Google Sheet on the account that should own the leads.
2. Open Extensions > Apps Script, replace what is there with `google-sheet/Code.gs`, and save.
3. Choose Deploy > New deployment > Web app. Set "Execute as" to yourself and "Who has access" to Anyone.
4. Approve the permissions and copy the web app URL. It ends in `/exec`.
5. Paste it into `website/js/config.js`.

Catering requests go to a "Quote requests" tab and contact messages to a "Messages" tab. Each one also emails the account owner, and replying to a contact email goes to the customer. If you edit the script later, use Deploy > Manage deployments > Edit > New version, so the URL stays the same.

If the Sheet can't be reached, the visitor gets a pre-written text to send.

## 2. Put it online (Vercel)

The site is hosted on Vercel (project `waxsmashburgers` in the WAX Vercel account) from the GitHub repo `waxsmashburger/waxsmashburgers`. `vercel.json` tells Vercel there is no build step and to serve the `website/` folder.

Vercel's GitHub connection deploys the site:

- Every push to `main` deploys to production at https://waxsmashburgers.com.
- Every pull request gets a preview deploy, and Vercel posts its link on the pull request.

DNS is on Cloudflare: two A records for `@` and a CNAME for `www`, all set to "DNS only". `www` redirects to the bare domain.

If the domain is different, replace `https://waxsmashburgers.com` in the HTML files, `robots.txt` and `sitemap.xml`.

## 3. Before you announce it

- Send one test quote and one contact message from a phone. Check the rows, the emails and the text fallback.
- Confirm the phone number, address, halal wording and Google rating on the pages.
- Set the same hours in the Google Business Profile, Yelp and Apple Maps.
- Submit `sitemap.xml` in Google Search Console.
- Use the home page as the website link in the Google Business Profile and the Instagram bio. Add `?utm_source=instagram` to the Instagram one so the Sheet shows where catering leads come from.

## Analytics

Every page loads Google Tag Manager container `GTM-WM4TPJ79`, which sends Google Analytics (`G-99YTMC20S6`). Manage tags in Tag Manager, not in the HTML, and publish the container after changes.

The site also pushes these events to `dataLayer`: `directions`, `quote_start`, `quote_saved`, `quote_text_offered`, `quote_text`, `call`, `contact_sent`. To record one in Analytics, add a Custom Event trigger with that name in Tag Manager and attach it to a GA4 Event tag.
