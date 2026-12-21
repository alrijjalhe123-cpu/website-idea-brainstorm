# Pictures

Every picture spot uses a real photo (`name.jpg`) from [Unsplash](https://unsplash.com), free to use under the
[Unsplash License](https://unsplash.com/license). The photos are listed in `assets/credits.js`.

To change a photo, replace the JPG with one of the same name (about 1600 px wide, under 400 KB)
and update its entry in `assets/credits.js`. Your own photos of real local people and places will look best of all.

The old drawings (`name.svg`, made by `tools/draw_illustrations.py`) are only used if a photo is missing.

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

Each photo must be listed in `assets/credits.js` to be used, for example:

```js
window.PHOTO_CREDITS={
  "home":{"title":"Community garden","author":"Jane Doe","license":"CC BY 4.0","url":"https://example.com/photo-page"}
};
```
