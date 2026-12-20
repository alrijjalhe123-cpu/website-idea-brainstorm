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
- `assets/img/`: photos go here (see `assets/img/README.md` for the file names)
- `assets/credits.js`: photo credits

Each site saves its data in the visitor's own browser (`localStorage`), so nothing is shared between visitors yet. The sample entries (food posts, donors, medicines, etc.) are made-up examples.

## Run it

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server
```

You can also publish it with GitHub Pages (Settings → Pages → deploy from the `main` branch, root folder).

## Ideas for next steps

- Add real photos to `assets/img/`
- Add a shared database so community sites (food, volunteering, blood donors) show everyone's posts
- Remove or replace the sample data before real use
