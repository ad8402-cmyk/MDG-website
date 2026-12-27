# MDG Makeup & Hair: static clone

A self-contained static rebuild of https://www.mdgmakeuphairbrisbane.com.au/ (a Wix site),
captured 8 December 2026. It has no Wix code and no external requests: every image,
font and the hero video are stored locally in `assets/`.

## Pages

| File | Original URL |
|---|---|
| `index.html` | `/` |
| `about-us.html` | `/about-us` |
| `our-services.html` | `/our-services` |
| `our-pricing.html` | `/our-pricing` |
| `make-up-hair.html` | `/make-up-hair` (the "Our Work" link) |
| `photography.html` | `/photography` |
| `contact.html` | `/contact` |

## View it

Open `index.html` in a browser, or serve the folder:

```bash
cd mdg-clone && python3 -m http.server 8000
```

Then go to http://localhost:8000.

## Structure

```
assets/css/style.css   all styles (colours and fonts are CSS variables at the top)
assets/js/main.js      mobile menu, sliders, lightbox, "Load More", forms
assets/img/            logo, banners, services, team, testimonials, price lists, brand logos
assets/img/thumbs/     small versions of the homepage gallery strip photos
assets/gallery/        140 make-up & hair photos + 62 photography photos (full size, used when zoomed)
assets/gallery/thumbs/ small 520px versions shown in the gallery grids, so pages load quickly
assets/video/hero.mp4  homepage hero video
assets/fonts/          Cinzel + Jost (SIL Open Font License, licences included)
```

## Differences from the original

- **Fonts:** headings use Cinzel, as on the original. The original body font is Futura/Avenir,
  which are licensed fonts, so this uses **Jost**, a free font closely modelled on Futura.
- **Forms:** Wix forms post to Wix's servers. Here, submitting a form opens the visitor's email app
  with a message to info@mdgmakeuphairbrisbane.com.au already filled in. To receive submissions
  directly, point the forms at a form service (Formspree, Netlify Forms, etc.).
- **Homepage gallery:** matches the original Wix gallery: 14 photos, 7 per page, crossfading
  automatically every few seconds, with arrows and a page counter on hover and click-to-zoom. On
  smaller screens it shows 4 (tablet) or 2 (phone) photos per page so they stay a usable size.
- **Mobile:** the original only scales the desktop layout down. This version is responsive, with a
  hamburger menu.
- **Images:** photos are stored at up to 1800px. The three price-list images were reduced from
  5400px to 1800px wide, which is still sharp at their display size.
- **Galleries:** like the original, Make-up & Hair shows 25 photos and Photography 10, and one
  "Load More" click shows the rest (140 and 62). The original cuts its last visible row partway;
  here the rows are shown whole.
- **Contact form:** the original's phone field has a country-code picker; here it is a plain phone field.
- **Price lists:** shown in the same fixed-size boxes as the original, so the top and bottom of the
  Formals & Events and Travel cards are trimmed exactly as on the live site.
- Not included: Wix's booking, store and analytics apps, cookie banner and chat widgets.

## Draft mode (remove before going live)

While this is a draft shared on a preview address, search engines are told not to index it,
so it can't compete with the live Wix site in search results. When the site moves to
mdgmakeuphairbrisbane.com.au:

1. Delete `robots.txt`.
2. Remove the `<meta name="robots" content="noindex, nofollow">` line (and the comment above it) from all 7 HTML pages.

## Website versions (drafts for review)

`versions/index.html` compares ten versions; each is a complete 7-page site:

| Folder | Version |
|---|---|
| `/` (root) | Current site: faithful copy of the Wix site |
| `versions/concierge/` | 1. Bridal Concierge: booking wizard with instant estimate (recommended) |
| `versions/editorial/` | 2. Editorial Luxe: magazine-style, filterable portfolio |
| `versions/minimal/` | 3. Soft Minimal: current look refined, fastest |
| `versions/glam/` | 4. Dark Glam: dark luxury theme, story-style lookbook |
| `versions/signature/` | 5. Signature: built on the reference site's full structure; adds `/bridal`, `/formals-events` and `/privacy-policy` (draft) pages |
| `versions/cinematic/` | 6. Cinematic: film-style chapters, video and interactive 3D (three.js, self-hosted); swap videos via `build/reels.json` |
| `versions/first-light/` | 7. First Light: one wedding day of moving Queensland light in soft pastels, drawn live as you scroll; facts and prices come from `versions/shared/mdg.py` |
| `versions/dressing-room/` | 8. The Dressing Room: a bridal morning as one film you scroll, rendered in Blender; facts and prices come from `versions/shared/mdg.py` |
| `versions/directors-cut/` | 9. Director’s Cut: the current website made cinematic in light, powdery pastels, with a live 3D house (foyer, gallery, arches) built in Blender behind the real pages and short films in the arches; facts and prices come from `versions/shared/mdg.py` |

The four new versions are SEO-optimised (see `SEO-GUIDE.md`, also as a PDF: `docs/MDG-SEO-Guide.pdf`) and use the same page addresses as the
Wix site. Each has a `build/build.py` that regenerates its pages from `assets/data/photos.json`;
edit the build script, not the generated HTML, when changing repeated parts such as the header and
footer. All drafts carry a `noindex` tag until launch.
