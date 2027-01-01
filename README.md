# WAX Smash Burgers website

`website/` is plain HTML, CSS and JavaScript. There is no build step. `api/contact.js` is the only server code.

Catering price ($20 per person), the guest minimums (100 during booth hours, 50 at other times), the travel fee (from $100 beyond 10 miles of West LA) and the booth hours live in `website/js/catering-rules.js`. The quote form uses it to show the minimum note under Guests, and `api/contact.js` uses it to mark emails "Under minimum" (under 100 guests with any part of the event inside booth hours, or under 50 at other times; events can run past midnight). Both forms also ask "How did you hear about us?"; the answer is in the email, and on success the page pushes a `form_success` event to the dataLayer with `form_type` and `lead_source` only (no name, email, phone or message). The page copy repeats these numbers in plain HTML for visitors and search engines, so if they change, update the catering pages and the home page FAQ too.

After changing anything in `website/css` or `website/js`, run `python3 scripts/version-assets.py`. It stamps the CSS and JS links in every page with a hash of the file, so visitors get the new version right away instead of a cached copy.

## 1. Set up form emails

The catering quote form and the contact form both post to `api/contact.js`, a Vercel function that emails WAX through [Resend](https://resend.com). Contact emails use the customer's address as reply-to, so replying goes straight to them. Quote requests do the same, and also include the customer's phone number.

1. Create a Resend account and add the domain `waxsmashburgers.com` (Domains > Add domain).
2. Add the DNS records Resend shows in Cloudflare, with proxy status off. Wait until Resend shows the domain as verified.
3. Create an API key (API Keys > Create, "Sending access").
4. In Vercel, open the project's Settings > Environment Variables and add, for Production and Preview:
   - `RESEND_API_KEY`: the key from step 3
   - `CONTACT_TO`: the inbox that should receive requests (comma-separate several)
   - `CONTACT_FROM`: for example `WAX website <hello@waxsmashburgers.com>`
5. Redeploy (Deployments > ... > Redeploy) so the function picks them up.

Until `RESEND_API_KEY` and `CONTACT_TO` are set, or if sending fails, the visitor sees an error asking them to try again or call (909) 349-5175. Their entries stay in the form.

## Local SEO pages

`scripts/build-areas.py` builds the neighborhood pages (`/smash-burgers/<area>/`), the areas hub (`/smash-burgers/`), `/best-smash-burgers-los-angeles/`, `/halal-burgers-los-angeles/`, `sitemap.xml` and `llms.txt`, and adds "Areas we serve" to every footer. Areas near the stand get walk-up pages; South Bay and beyond get catering pages. The header, footer and business details come from `website/find-us/index.html`. Prices, hours and catering terms are repeated in the script, so when they change, update it and rerun:

    python3 scripts/build-areas.py && python3 scripts/version-assets.py

`robots.txt` is written by hand.

## Google reviews

The reviews strip on the home page and the catering page loads WAX's Google rating, review count and two recent reviews from `/api/reviews/` (`api/reviews.js`, Google Places API). Only 4 and 5 star reviews with text are shown, and Google returns at most 5. Vercel caches the answer for 6 hours.

1. In Google Cloud Console, create a project, enable **Places API (New)** and create an API key. Restrict the key to that API.
2. In Vercel > Project > Settings > Environment Variables, add `GOOGLE_PLACES_API_KEY`. `GOOGLE_PLACE_ID` is optional; without it the place is found by name and address.
3. Redeploy.

Until the key is set, or if Google fails, the strip shows the rating and quotes written in the HTML.

## 2. Put it online (Vercel)

The site is hosted on Vercel (project `waxsmashburgers` in the WAX Vercel account) from the GitHub repo `waxsmashburger/waxsmashburgers`. `vercel.json` tells Vercel there is no build step and to serve the `website/` folder.

Vercel's GitHub connection deploys the site:

- Every push to `main` deploys to production at https://waxsmashburgers.com.
- Every pull request gets a preview deploy, and Vercel posts its link on the pull request.

DNS is on Cloudflare: two A records for `@` and a CNAME for `www`, all set to "DNS only". `www` redirects to the bare domain.

If the domain is different, replace `https://waxsmashburgers.com` in the HTML files, `robots.txt` and `sitemap.xml`.

## 3. Before you announce it

- Send one test quote and one contact message from a phone. Check both emails arrive and that replying to the contact email reaches the sender.
- Confirm the phone number, address, halal wording and Google rating on the pages.
- Set the same hours in the Google Business Profile, Yelp and Apple Maps.
- Submit `sitemap.xml` in Google Search Console.
- Use the home page as the website link in the Google Business Profile and the Instagram bio. Add `?utm_source=instagram` to the Instagram one so request emails show where the lead came from.

## Analytics

Every page loads Google Tag Manager container `GTM-WM4TPJ79`, which sends Google Analytics (`G-99YTMC20S6`). Manage tags in Tag Manager, not in the HTML, and publish the container after changes.

The site also pushes these events to `dataLayer`: `directions`, `quote_start`, `quote_saved`, `quote_failed`, `call`, `contact_sent`, `contact_failed`. To record one in Analytics, add a Custom Event trigger with that name in Tag Manager and attach it to a GA4 Event tag.

## IndexNow (Bing and others)

The key file `website/6a587b1291f9bb2f1e8d9e93d54ad761.txt` must stay on the site.
`.github/workflows/indexnow.yml` runs after each push to `main` that changes HTML,
waits for the deploy, then sends the changed page URLs to IndexNow.
Manual: `python3 scripts/indexnow.py --all` (every sitemap URL) or pass URLs.
