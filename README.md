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

The site is hosted on Vercel (project `waxsmashburgers`) from the GitHub repo `waxsmashburger/waxsmashburgers`. `vercel.json` tells Vercel there is no build step and to serve the `website/` folder.

Deploys run from GitHub Actions (`.github/workflows/deploy.yml`):

- Every push to `main` deploys to production at https://waxsmashburgers.com.
- Every pull request gets a preview deploy, and its link is posted on the pull request.
- To redeploy without a change, open the repo's Actions tab > Deploy to Vercel > Run workflow.

The workflow needs three repository secrets: `VERCEL_TOKEN` (create one at vercel.com/account/tokens), `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` (both in `.vercel/project.json` after `vercel link`). If deploys start failing with an authentication error, the token has probably expired: make a new one and run `gh secret set VERCEL_TOKEN -R waxsmashburger/waxsmashburgers`.

DNS is on Cloudflare: two A records for `@` and a CNAME for `www`, all set to "DNS only". `www` redirects to the bare domain.

If the domain is different, replace `https://waxsmashburgers.com` in the HTML files, `robots.txt` and `sitemap.xml`.

## 3. Before you announce it

- Send one test quote and one contact message from a phone. Check the rows, the emails and the text fallback.
- Confirm the phone number, address, halal wording and Google rating on the pages.
- Set the same hours in the Google Business Profile, Yelp and Apple Maps.
- Submit `sitemap.xml` in Google Search Console.
- Use the home page as the website link in the Google Business Profile and the Instagram bio. Add `?utm_source=instagram` to the Instagram one so the Sheet shows where catering leads come from.

Events sent to `dataLayer`: `directions`, `quote_start`, `quote_saved`, `quote_text_offered`, `quote_text`, `call`, `contact_sent`. Add a Google Tag Manager or Analytics snippet to record them.
