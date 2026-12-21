# Pictures

Every picture spot has a drawing (`name.svg`), made by `tools/draw_illustrations.py`.
To change a drawing, edit that script and run `python3 tools/draw_illustrations.py`.

To use a real photo instead, put a JPG with the same name in this folder (for example `home.jpg`)
**and** add it to `assets/credits.js` (see below). Wide photos about 1920 px wide look best.

| File name | Where it appears |
|---|---|
| home.jpg | Home page, big photo at the top |
| about.jpg | Home page, "Why we build" |
| how.jpg | Home page, "How it works" |
| food-share.jpg | Share the Table, top photo and home page card |
| food-share-2.jpg | Share the Table, "How it works" |
| volunteer.jpg | Lend a Hand, top photo and home page card |
| volunteer-2.jpg | Lend a Hand, "For organisers" |
| blood-donor.jpg | Blood Donor Match, top photo and home page card |
| blood-donor-2.jpg | Blood Donor Match, "Compatibility" |
| medicine.jpg | My Medicines, top photo and home page card |
| medicine-2.jpg | My Medicines, "History" |
| budget.jpg | Student Budget, top photo and home page card |
| study.jpg | Study Planner, top photo and home page card |
| recycle.jpg | Which Bin?, top photo and home page card |
| recycle-2.jpg | Which Bin?, "Why it matters" |

Add each photo to `assets/credits.js` so it is used and credited, for example:

```js
window.PHOTO_CREDITS={
  "home":{"title":"Community garden","author":"Jane Doe","license":"CC BY 4.0","url":"https://example.com/photo-page"}
};
```
