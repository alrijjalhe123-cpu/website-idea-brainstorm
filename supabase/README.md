# Shared database (Supabase)

Without this, every visitor only sees what they saved in their own browser.
With it, **Share the Table**, **Lend a Hand** and **Blood Donor Match** share one live database:
a post made on one phone shows up for everyone.

## Set it up (about 5 minutes, free)

1. Create a free account at [supabase.com](https://supabase.com) and click **New project**.
   Pick any name and a strong database password (you won't need it in the code).
2. When the project is ready, open **SQL Editor → New query**, paste everything from
   [`schema.sql`](schema.sql) and click **Run**. It should say "Success. No rows returned".
3. Open **Project Settings → API** (or **Connect**) and copy:
   - **Project URL**, like `https://abcdefghijklm.supabase.co`
   - the **anon public** key (a long text starting with `eyJ`, or a "publishable" key starting with `sb_publishable_`)
4. Paste both into [`assets/config.js`](../assets/config.js), commit and push.
   GitHub Pages updates in a minute or two.

**Never** put the `service_role` / secret key in the site. The anon key is meant to be public:
the rules in `schema.sql` decide what visitors can do with it.

## What visitors can and can't do

| | Can | Can't |
|---|---|---|
| Food posts | See posts, post food, claim | Remove or un-claim someone else's post |
| Volunteering | See opportunities and spots left, add one, sign up, cancel their own sign-up | See anyone's name or contact, sign up when it's full |
| Blood donors | See first name, blood type, city, last donation date | See any phone number (none is stored) |
| Urgent requests | See requests with the hospital contact, post one | Resolve someone else's request |

When someone creates something, the database returns a secret code that is kept only in
their browser. Removing or resolving needs that code. If they clear their browser data,
you can still remove anything in Supabase: **Table Editor**, pick the table, delete the row.

Volunteer names and contacts are in **Table Editor → volunteer_signups**, visible only to you.

## Good to know

- The free plan pauses a project after a week with no visits. Open the Supabase dashboard and click **Restore** if that happens.
- Anyone can post, so check the tables now and then and delete spam.
  If spam becomes a problem, the next step is adding sign-in or a captcha.
- The schema is safe to run again after changes: it keeps your data.
