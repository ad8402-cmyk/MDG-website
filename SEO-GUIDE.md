# SEO guide: MDG Makeup & Hair

Prepared 8 December 2026. Covers: an urgent fix for the current Wix site, what is built into the
four new website versions, the launch checklist, and how to grow your Google ranking beyond the website.

---

## 1. Urgent: the current Wix site is hidden from Google

Every page of www.mdgmakeuphairbrisbane.com.au currently carries a `noindex` tag, which tells Google
**not to show the site in search results**. Wix has also not published a sitemap. Until this changes,
nobody can find the site by searching, however good it is.

**Fix it today in Wix** (takes a minute, no need to wait for the new site):
1. Open your Wix dashboard → **Settings** → **SEO** (in some accounts: **Marketing & SEO → SEO Tools**).
2. Turn **on** "Let search engines index your site".
3. Also check each page: in the Editor, open **Pages → ⋯ → SEO basics** and make sure
   "Let search engines index this page" is on for the 7 main pages.
4. While you're there, unpublish or hide the leftover pages **/faq** (it still shows Wix's template
   placeholder text publicly), **/service-page** and **/cart-page**, and decide whether **/book-online**
   ("Make-up class for over 40's, $185") is still a current offer.

Wix menu names change from time to time; if they differ, search Wix's help centre for "noindex site".

---

## 2. What is built into all four new versions

| Area | What's done |
|---|---|
| Page titles & descriptions | Written for each page around what brides and event clients actually search ("bridal makeup Brisbane", "wedding hair and makeup Brisbane", "formal hair and makeup Brisbane"), within Google's length limits. The current site has generic titles ("Home \| MDG Makeup") and no descriptions. |
| Same page addresses | /about-us, /our-services, /our-pricing, /make-up-hair, /photography and /contact stay exactly as they are, so nothing is lost when you switch. |
| Business details for Google | Structured data (schema.org) describing MDG as a beauty and hair business serving Greater Brisbane and surrounds, with phone, email, Instagram, founder, services and prices. This helps Google show your business details and can enable richer results. |
| FAQ | The pricing page answers 9 real questions (trials, deposits, travel, early starts, extensions) with FAQ structured data. |
| Prices as text | The price lists are real text, not just images. Google can't read prices inside images; now it can, and so can screen readers. |
| Image descriptions | All 216 portfolio photos have accurate, unique descriptions (alt text), which helps them appear in Google Images. |
| Speed | Small tile images, WebP format, lazy loading, reserved image sizes (no jumping content), no third-party scripts. Speed is a Google ranking factor, especially on phones. |
| Mobile & accessibility | Mobile-first layouts, readable contrast, keyboard-friendly menus and galleries. |
| Social sharing | Share previews for Facebook, Instagram DMs, WhatsApp, iMessage etc. (title, description, image). |
| Launch kit | `launch/sitemap.xml`, `launch/robots.txt` and redirect pages for the old Wix-only addresses. |

**Note on the testimonials:** they stay on the site as requested, but they are deliberately *not*
marked up as Google review stars. Google only allows that for genuine reviews, and these four read like
Wix's sample text. Replacing them with real client reviews (see 4.2) is one of the best things you can do
for trust and conversions.

---

## 3. Launch-day checklist

1. Choose the version; it gets moved to the root of the site.
2. Remove the draft "noindex" tags (each page has a marked line) and replace the draft `robots.txt`
   with `launch/robots.txt`. Add `launch/sitemap.xml` and the `launch/redirects/` pages.
3. Point the domain at the new site (steps in the README; keep your email (MX) records untouched).
4. **Google Search Console** (free, https://search.google.com/search-console):
   add the domain, verify it (DNS record), submit `https://www.mdgmakeuphairbrisbane.com.au/sitemap.xml`,
   then use **URL inspection → Request indexing** on the home page and pricing page.
5. **Bing Webmaster Tools** (free): you can import the site straight from Search Console. Bing also
   powers several AI assistants' search results.
6. Test with Google's **Rich Results Test** and **PageSpeed Insights** on the live address.
7. A week later, check Search Console → Pages for errors, and → Performance for your first search queries.
8. Add a short **privacy policy** page (the forms collect names, emails and phone numbers).

---

## 4. Boosting your ranking beyond the website

For a local service business, the biggest wins are off-site. In rough order of impact:

### 4.1 Google Business Profile (the most important single step)
This is what appears in Google Maps and the "map pack" when someone searches "bridal makeup artist near me".
1. Create or claim it at https://business.google.com.
2. Set it up as a **service-area business**: hide the street address and list the areas you actually
   travel to (e.g. Brisbane, Moreton Bay, Logan, Ipswich, Redland City).
3. Primary category **"Make-up artist"**; add any secondary categories that genuinely fit
   (for example hair-related or photography categories offered in the list).
4. Use exactly the same name, phone and website as the site: **MDG Makeup & Hair · 0410 616 408 ·
   www.mdgmakeuphairbrisbane.com.au**.
5. Add services with prices (from the price list), a description using natural keywords, and **lots of
   photos** (aim for 20+ to start, then add new work every week or two).
6. Post updates (formal season, new looks, availability for upcoming months) a couple of times a month.
7. Answer messages and Q&As quickly.

### 4.2 Reviews
Reviews are a major local ranking factor and the strongest persuader for brides.
- Ask every client, ideally the day after the wedding or event, with a direct link to your Google review form
  (Business Profile → "Ask for reviews" gives you a short link and QR code).
- Reply to every review, briefly and personally.
- Never buy reviews, offer discounts for them, or post reviews for clients; Google removes them and can suspend the profile.
- With permission, use real review quotes to replace the four sample testimonials on the website.

### 4.3 Consistent listings (citations)
Google cross-checks your name, phone and website across the web. List the business with **identical**
details on:
- Apple Business Connect (Apple Maps), Bing Places for Business
- Facebook page, Instagram bio, Pinterest business account
- Australian business directories such as Yellow Pages
- Wedding directories such as Easy Weddings and Hello May (check current listing fees; these also send
  real enquiries, not just SEO)

**Instagram:** the correct handle is **@mdg_makeup_hair** (instagram.com/mdg_makeup_hair). The new
site links to it everywhere. The live Wix site's footer still links to @mdg_makeup_hair_photography,
so update that link in Wix too, and use @mdg_makeup_hair on every listing.

### 4.4 Links from wedding and local websites
Links from relevant, reputable sites are the strongest signal after reviews.
- **Vendor credits:** ask photographers, venues, planners and florists you work with to credit and link
  "Hair & makeup: MDG Makeup & Hair" when they post a wedding or shoot. Do the same for them.
- **Real-wedding features:** submit weddings you've styled (with the couple's and photographer's permission)
  to Australian wedding blogs and magazines; they almost always credit suppliers with a link.
- **Styled shoots** with local photographers and venues: great content for everyone, plus credits.
- **Venue "preferred supplier" lists:** ask venues you work at regularly whether they keep one.
- Local business groups and chambers of commerce often list members with a link.

### 4.5 Content that answers what brides search
Each helpful page is another way to be found. Ideas that suit your expertise (only write about venues
and topics you genuinely know):
- "Your bridal trial: what to expect and what to bring"
- "Wedding-morning timeline: how early hair and makeup should start" (ties in your early-start policy)
- "Formal season makeup and hair: booking tips" (Queensland formal season is Term 4)
- "Getting ready at [venue you often work at]": photos, timing and parking tips
- "Hair extensions and padding for fine hair on your wedding day"
One good post a month beats many thin ones. Link each to pricing and the enquiry form.

### 4.6 Social media and Pinterest
Social posts don't rank you directly, but they drive branded searches and enquiries, which do help.
- **Pinterest** is where many brides plan looks: pin your best portfolio images linking back to the portfolio page.
- On Instagram, put the website link in the bio and mention "Brisbane bridal hair & makeup" in the bio text.

### 4.7 Measure what works
- Search Console (free): which searches show you, your position and clicks.
- Google Business Profile insights: calls, direction requests, website clicks.
- Ask every enquiry "How did you find us?" and keep a simple tally.
- Optional analytics: a privacy-friendly tool (e.g. Plausible) or Google Analytics 4. If you add
  Google Analytics, update the privacy policy. The new site has no tracking yet.

---

## 5. A simple monthly routine (about 2 hours a month)

| When | Task |
|---|---|
| Weekly | Add 2–3 new photos to Google Business Profile; ask recent clients for reviews; reply to reviews |
| Monthly | One Business Profile post; one blog/guide article or real-wedding feature; pin new work to Pinterest; check Search Console |
| Quarterly | Update prices/FAQ if anything changed (website, Business Profile and directories together); refresh the portfolio |

Realistic expectation: once the site is indexable and the Business Profile is set up, local results
typically start improving within weeks; competitive terms like "bridal makeup Brisbane" take months
of steady reviews, links and content.
