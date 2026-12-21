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
