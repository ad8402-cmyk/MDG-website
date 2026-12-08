# Launch files

Copy these two files to the root of the live site on launch day, replacing the draft `robots.txt`:

- `sitemap.xml`: lists the 7 pages at their permanent addresses (the same addresses the Wix site uses).
- `robots.txt`: allows search engines and points them to the sitemap.

See `SEO-GUIDE.md` in the repository root for the full launch checklist.

## Redirects for old Wix pages

`redirects/` holds small pages for addresses that existed on the Wix site but aren't part of the new
site. Copy them to the site root on launch day (e.g. `redirects/faq.html` → `/faq.html`), so anyone
following an old link or bookmark lands on the right new page:

| Old address | Goes to |
|---|---|
| /portfolio | /make-up-hair |
| /faq | /our-pricing#faq |
| /book-online | /contact |
| /booking-calendar | /contact |
| /service-page | /our-services |
| /cart-page | / (home) |

GitHub Pages can't do true server redirects, so these use an instant browser redirect plus a
canonical link, which Google treats as a redirect. If the site moves to a host with redirect rules
(Netlify, Cloudflare Pages), use permanent (301) redirects there instead.
