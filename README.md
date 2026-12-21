# website-idea-brainstorm

**Good Works**: seven small, free websites that help solve everyday problems, plus a home page that links them.

| Folder | Site | What it does |
|---|---|---|
| `food-share/` | Share the Table | Neighbours post extra food and others claim it before it goes to waste |
| `volunteer/` | Lend a Hand | Find local volunteering slots this week and sign up |
| `blood-donor/` | Blood Donor Match | Find compatible blood donors nearby; post urgent requests |
| `medicine/` | My Medicines | Daily medicine checklist, next-dose countdown, refill alerts |
| `budget/` | Student Budget | Monthly spending tracker with category chart and savings goal |
| `study/` | Study Planner | Turns exam dates into a daily revision plan, with a focus timer |
| `recycle/` | Which Bin? | Look up which bin an item goes in, plus a sorting quiz |
| `map/` | Help Near You | One map of food to share, volunteering and urgent blood requests nearby |

## How it's built

Plain HTML, CSS and JavaScript. There's no build step and nothing to install.

- `index.html`: home page
- `assets/site.css`: shared design (colours, buttons, cards, nav, footer)
- `assets/site.js`: shared helpers (top menu, footer, toasts, saving, photos)
- `assets/img/`: the photos (from Unsplash), plus fallback drawings (see `assets/img/README.md`)
- `tools/draw_illustrations.py`: draws all the illustrations; run `python3 tools/draw_illustrations.py` after changing it
- `assets/credits.js`: the list of photos and their credits
- `assets/config.js` and `assets/db.js`: connection to the shared database (optional)
- `supabase/`: the database setup script and a step-by-step guide

The personal tools (medicines, budget, study, recycling) save data only in the visitor's own browser (`localStorage`).

The community sites (food sharing, volunteering, blood donors) can share one live database on Supabase.
Follow [`supabase/README.md`](supabase/README.md) to turn it on. Until `assets/config.js` is filled in,
they also save to the browser and show made-up sample entries.

Blood donors' phone numbers are never stored or shown. Patients post an urgent request with the hospital's
contact, and donors call the hospital.

## Arabic version

Every page also works in Arabic, right to left. The **العربية / English** button in the top menu switches
language, and the choice is remembered. Visitors whose browser is set to Arabic get Arabic automatically,
and a link can force a language with `?lang=ar` or `?lang=en`.

- `assets/i18n.js`: picks the language, sets the page direction and swaps English text for Arabic
- `tools/ar_strings.py`: all the Arabic translations, keyed by the English text
- `assets/i18n/ar.js`: generated from that file; after changing a translation, run `python3 tools/build_ar.py`

The pages are written in English. In the page scripts, text built from parts goes through `G.t('{n} left', {n})`,
so the Arabic can put the parts in its own order. Posts that visitors write are shown as they were typed.

## Map

`map/` shows food, volunteering and urgent blood requests that have a location, with filters, place search
and a "Near me" button that sorts the list by distance. Each form on those three boards has an optional
"Add a location" step with a small map. Food locations are stored rounded to about 1 km and shown as a
circle, so a giver's home is never pinned. Blood donors are never shown on the map.

It uses [Leaflet](https://leafletjs.com) (kept in `assets/vendor/leaflet/`), map tiles from
[OpenStreetMap](https://www.openstreetmap.org/copyright) and place search from Nominatim. Both are free for
light use; if the site gets heavy traffic, switch the tile address in `assets/map.js` to a tile service with a key.

## Donor alerts

On the blood donor page, a donor can turn on alerts for their blood type and city. When an urgent request
that they can help with is posted, their phone shows a notification that opens the request. It uses web push
(no app store, email or phone number) through a small Supabase server function in
`supabase/functions/donor-alerts/`. Setup is in [`supabase/README.md`](supabase/README.md#donor-alerts).

## Link previews

When a page is shared in WhatsApp, X, Facebook, LinkedIn or Telegram it shows a card with a photo, the page
name and a short description. The pictures are in `assets/share/`, and the tags are between
`<!-- share:start -->` and `<!-- share:end -->` in each page. Both are made by `node tools/link_previews.js`.
Run it again after changing a description, or set `BASE` in it first if the site moves to its own domain.

## Install as an app

Good Works can be installed on a phone or computer and opens like an app, even without internet.
On Android and in Chrome or Edge, press **Install app** in the top menu. On iPhone and iPad the same button
shows how to use Safari's Share → Add to Home Screen. Long-press the app icon on Android to jump straight to a tool.

- `manifest.webmanifest`: the app's name, icons, colours, shortcuts and screenshots
- `sw.js`: keeps a copy of the pages so they open offline. Pages and scripts always try the network first,
  so changes show at once. The shared boards still need internet to load new posts.
- The icons and install screenshots are made by `node tools/link_previews.js` (with the site served on port 8765).

## Run it

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server
```

You can also publish it with GitHub Pages (Settings → Pages → deploy from the `main` branch, root folder).

## Ideas for next steps

- Swap the stock photos for real photos of your own community
- Add sign-in or a captcha if the shared boards get spam
- Remove or replace the sample data before real use
