-- Good Works: shared database for food sharing, volunteering and blood donors.
-- Run this once in Supabase: Dashboard → SQL Editor → New query → paste → Run.
-- It is safe to run again: it replaces the functions, and only creates tables that don't exist yet.
--
-- Security model
--   * Visitors (the "anon" role) can READ only the public columns listed below.
--   * Visitors can't write to the tables directly. Every change goes through a function that
--     checks its input. Creating a post returns a secret edit_token that only that browser keeps.
--     Deleting or resolving a post needs that token, so visitors can't remove other people's posts.
--   * Volunteer sign-up names and contacts are never readable by visitors. Organisers see them
--     in the Supabase dashboard (Table Editor → volunteer_signups).
--   * Blood donors are stored WITHOUT phone numbers.
--   * Spam protection: each visitor (by connection, stored only as a one-way hash) can create only a few
--     posts per hour, and text with web links is refused. A nightly job deletes old posts.

create extension if not exists pgcrypto;

-- ------------------------------------------------------------------ tables
create table if not exists public.food_posts (
  id            bigint generated always as identity primary key,
  item          text not null check (char_length(item) between 1 and 120),
  serves        int  not null default 1 check (serves between 1 and 500),
  type          text not null check (type in ('Bakery','Cooked meal','Fruit & veg','Packaged','Dairy')),
  area          text not null check (char_length(area) between 1 and 80),
  contact       text not null check (char_length(contact) between 1 and 120),
  note          text not null default '' check (char_length(note) <= 200),
  created_at    timestamptz not null default now(),
  pickup_until  timestamptz not null,
  claimed       boolean not null default false,
  edit_token    uuid not null default gen_random_uuid(),
  claim_token   uuid
);

create table if not exists public.volunteer_ops (
  id          bigint generated always as identity primary key,
  title       text not null check (char_length(title) between 1 and 120),
  org         text not null check (char_length(org) between 1 and 120),
  cause       text not null check (cause in ('Food','Shelter','Education','Environment','Elderly','Health')),
  day         date not null,
  time_from   time not null,
  time_to     time not null check (time_to > time_from),
  spots       int  not null check (spots between 1 and 500),
  taken       int  not null default 0 check (taken >= 0 and taken <= spots),
  created_at  timestamptz not null default now(),
  edit_token  uuid not null default gen_random_uuid()
);

create table if not exists public.volunteer_signups (
  id            bigint generated always as identity primary key,
  op_id         bigint not null references public.volunteer_ops(id) on delete cascade,
  name          text not null check (char_length(name) between 1 and 80),
  contact       text not null check (char_length(contact) between 1 and 120),
  created_at    timestamptz not null default now(),
  cancel_token  uuid not null default gen_random_uuid()
);

create table if not exists public.blood_donors (
  id             bigint generated always as identity primary key,
  first_name     text not null check (char_length(first_name) between 1 and 40),
  blood_type     text not null check (blood_type in ('O-','O+','A-','A+','B-','B+','AB-','AB+')),
  city           text not null check (char_length(city) between 1 and 80),
  last_donation  date check (last_donation <= current_date),
  created_at     timestamptz not null default now(),
  edit_token     uuid not null default gen_random_uuid()
);

create table if not exists public.blood_requests (
  id          bigint generated always as identity primary key,
  blood_type  text not null check (blood_type in ('O-','O+','A-','A+','B-','B+','AB-','AB+')),
  units       int  not null check (units between 1 and 50),
  hospital    text not null check (char_length(hospital) between 1 and 120),
  city        text not null check (char_length(city) between 1 and 80),
  contact     text not null check (char_length(contact) between 1 and 120),
  created_at  timestamptz not null default now(),
  resolved    boolean not null default false,
  edit_token  uuid not null default gen_random_uuid()
);

-- ------------------------------------------------------------------ who can read what
-- Optional map location (added later, so also safe on an existing database).
-- Food posts are stored rounded to about 1 km so a home address is never shown.
alter table public.food_posts     add column if not exists lat double precision check (lat between -90 and 90),
                                  add column if not exists lng double precision check (lng between -180 and 180);
alter table public.volunteer_ops  add column if not exists lat double precision check (lat between -90 and 90),
                                  add column if not exists lng double precision check (lng between -180 and 180);
alter table public.blood_requests add column if not exists lat double precision check (lat between -90 and 90),
                                  add column if not exists lng double precision check (lng between -180 and 180);

alter table public.food_posts        enable row level security;
alter table public.volunteer_ops     enable row level security;
alter table public.volunteer_signups enable row level security;
alter table public.blood_donors      enable row level security;
alter table public.blood_requests    enable row level security;

revoke all on public.food_posts, public.volunteer_ops, public.volunteer_signups,
              public.blood_donors, public.blood_requests from anon, authenticated;

grant select (id, item, serves, type, area, contact, note, created_at, pickup_until, claimed, lat, lng)
  on public.food_posts to anon, authenticated;
grant select (id, title, org, cause, day, time_from, time_to, spots, taken, created_at, lat, lng)
  on public.volunteer_ops to anon, authenticated;
grant select (id, first_name, blood_type, city, last_donation, created_at)
  on public.blood_donors to anon, authenticated;
grant select (id, blood_type, units, hospital, city, contact, created_at, resolved, lat, lng)
  on public.blood_requests to anon, authenticated;
-- volunteer_signups: no grant at all, so visitors can never read names or contacts.

drop policy if exists "public read" on public.food_posts;
drop policy if exists "public read" on public.volunteer_ops;
drop policy if exists "public read" on public.blood_donors;
drop policy if exists "public read" on public.blood_requests;
create policy "public read" on public.food_posts     for select using (true);
create policy "public read" on public.volunteer_ops  for select using (true);
create policy "public read" on public.blood_donors   for select using (true);
create policy "public read" on public.blood_requests for select using (true);

-- ------------------------------------------------------------------ spam protection
-- One row per create action. "who" is a one-way hash of the visitor's connection address, never the address itself.
create table if not exists public.rate_events (
  id      bigint generated always as identity primary key,
  who     text not null,
  action  text not null,
  at      timestamptz not null default now()
);
create index if not exists rate_events_lookup on public.rate_events (action, who, at);
alter table public.rate_events enable row level security;
revoke all on public.rate_events from anon, authenticated;

-- Stops the call if this visitor did "p_action" p_per_hour times in the last hour,
-- or if the whole site gets a flood (40 times that from everyone together).
create or replace function public.guard(p_action text, p_per_hour int)
returns void
language plpgsql security definer set search_path = public as $$
declare
  h json := coalesce(nullif(current_setting('request.headers', true), ''), '{}')::json;
  ip text := coalesce(h->>'cf-connecting-ip', split_part(h->>'x-forwarded-for', ',', 1), 'unknown');
  v_who text := encode(sha256(convert_to('good-works:' || ip, 'UTF8')), 'hex');
begin
  if (select count(*) from rate_events where action = p_action and who = v_who and at > now() - interval '1 hour') >= p_per_hour then
    raise exception 'You have posted a lot in the last hour. Please try again later.' using errcode = 'GW429';
  end if;
  if (select count(*) from rate_events where action = p_action and at > now() - interval '1 hour') >= p_per_hour * 40 then
    raise exception 'The site is very busy right now. Please try again in a little while.' using errcode = 'GW429';
  end if;
  insert into rate_events (who, action) values (v_who, p_action);
end $$;

-- Refuses text that contains web links, the usual sign of spam.
create or replace function public.no_links(variadic p_texts text[])
returns void
language plpgsql immutable set search_path = public as $$
begin
  -- email addresses are fine (they're allowed as contacts), so they are removed before checking
  if exists (select 1 from unnest(p_texts) t
             where regexp_replace(coalesce(t, ''), '\S+@\S+', '', 'g') ~* '(https?:|www\.|\.(com|net|org|ru|xyz|io|ly|info|biz|top)(/|\s|$))') then
    raise exception 'Links are not allowed in posts.' using errcode = 'GW400';
  end if;
end $$;

revoke all on function public.guard(text, int), public.no_links(text[]) from public, anon, authenticated;

-- Nightly clean-up: old food posts, past volunteer days (with their sign-ups),
-- resolved or month-old blood requests, and the spam-protection log.
create or replace function public.cleanup_old_posts()
returns void
language plpgsql security definer set search_path = public as $$
begin
  delete from food_posts     where pickup_until < now() - interval '2 days';
  delete from volunteer_ops  where day < current_date - 7;
  delete from blood_requests where (resolved and created_at < now() - interval '2 days') or created_at < now() - interval '30 days';
  delete from rate_events    where at < now() - interval '1 day';
  delete from donor_alerts   where created_at < now() - interval '400 days';
end $$;
revoke all on function public.cleanup_old_posts() from public, anon, authenticated;

do $$
begin
  if exists (select 1 from pg_available_extensions where name = 'pg_cron') then
    create extension if not exists pg_cron;
    perform cron.schedule('good-works-cleanup', '17 3 * * *', 'select public.cleanup_old_posts()');
  end if;
end $$;

-- ------------------------------------------------------------------ food sharing
drop function if exists public.create_food_post(text,int,text,text,text,text,int);
create or replace function public.create_food_post(p_item text, p_serves int, p_type text, p_area text,
                                        p_contact text, p_note text, p_hours int,
                                        p_lat double precision default null, p_lng double precision default null)
returns table (id bigint, edit_token uuid)
language sql security definer set search_path = public as $$
  select public.guard('food_post', 6);
  select public.no_links(p_item, p_area, p_contact, p_note);
  insert into food_posts (item, serves, type, area, contact, note, pickup_until, lat, lng)
  values (trim(p_item), p_serves, p_type, trim(p_area), trim(p_contact), coalesce(trim(p_note), ''),
          now() + make_interval(hours => least(greatest(p_hours, 1), 168)),
          case when p_lng is not null then round(p_lat::numeric, 2) end,
          case when p_lat is not null then round(p_lng::numeric, 2) end)
  returning food_posts.id, food_posts.edit_token;
$$;

create or replace function public.claim_food_post(p_id bigint)
returns uuid
language sql security definer set search_path = public as $$
  select public.guard('food_claim', 20);
  update food_posts set claimed = true, claim_token = gen_random_uuid()
  where id = p_id and not claimed and pickup_until > now()
  returning claim_token;
$$;

create or replace function public.unclaim_food_post(p_id bigint, p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  update food_posts set claimed = false, claim_token = null where id = p_id and claim_token = p_token;
  return found;
end $$;

create or replace function public.delete_food_post(p_id bigint, p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  delete from food_posts where id = p_id and edit_token = p_token;
  return found;
end $$;

-- ------------------------------------------------------------------ volunteering
drop function if exists public.create_volunteer_op(text,text,text,date,time,time,int);
create or replace function public.create_volunteer_op(p_title text, p_org text, p_cause text, p_day date,
                                           p_from time, p_to time, p_spots int,
                                           p_lat double precision default null, p_lng double precision default null)
returns table (id bigint, edit_token uuid)
language sql security definer set search_path = public as $$
  select public.guard('volunteer_op', 6);
  select public.no_links(p_title, p_org);
  insert into volunteer_ops (title, org, cause, day, time_from, time_to, spots, lat, lng)
  values (trim(p_title), trim(p_org), p_cause, p_day, p_from, p_to, p_spots,
          case when p_lng is not null then round(p_lat::numeric, 5) end,
          case when p_lat is not null then round(p_lng::numeric, 5) end)
  returning volunteer_ops.id, volunteer_ops.edit_token;
$$;

create or replace function public.delete_volunteer_op(p_id bigint, p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  delete from volunteer_ops where id = p_id and edit_token = p_token;
  return found;
end $$;

create or replace function public.signup_volunteer(p_op_id bigint, p_name text, p_contact text)
returns uuid
language plpgsql security definer set search_path = public as $$
declare t uuid;
begin
  perform public.guard('volunteer_signup', 10);
  perform public.no_links(p_name, p_contact);
  -- the row lock stops two people taking the last spot at the same time
  perform 1 from volunteer_ops where id = p_op_id and taken < spots and day >= current_date for update;
  if not found then return null; end if;
  update volunteer_ops set taken = taken + 1 where id = p_op_id;
  insert into volunteer_signups (op_id, name, contact) values (p_op_id, trim(p_name), trim(p_contact))
  returning cancel_token into t;
  return t;
end $$;

create or replace function public.cancel_volunteer_signup(p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
declare op bigint;
begin
  delete from volunteer_signups where cancel_token = p_token returning op_id into op;
  if op is null then return false; end if;
  update volunteer_ops set taken = greatest(taken - 1, 0) where id = op;
  return true;
end $$;

-- ------------------------------------------------------------------ blood donors
create or replace function public.create_blood_donor(p_first_name text, p_type text, p_city text, p_last date)
returns table (id bigint, edit_token uuid)
language sql security definer set search_path = public as $$
  select public.guard('blood_donor', 3);
  select public.no_links(p_first_name, p_city);
  insert into blood_donors (first_name, blood_type, city, last_donation)
  values (trim(p_first_name), p_type, trim(p_city), p_last)
  returning blood_donors.id, blood_donors.edit_token;
$$;

create or replace function public.delete_blood_donor(p_id bigint, p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  delete from blood_donors where id = p_id and edit_token = p_token;
  return found;
end $$;

drop function if exists public.create_blood_request(text,int,text,text,text);
create or replace function public.create_blood_request(p_type text, p_units int, p_hospital text, p_city text, p_contact text,
                                            p_lat double precision default null, p_lng double precision default null)
returns table (id bigint, edit_token uuid)
language sql security definer set search_path = public as $$
  select public.guard('blood_request', 4);
  select public.no_links(p_hospital, p_city, p_contact);
  insert into blood_requests (blood_type, units, hospital, city, contact, lat, lng)
  values (p_type, p_units, trim(p_hospital), trim(p_city), trim(p_contact),
          case when p_lng is not null then round(p_lat::numeric, 5) end,
          case when p_lat is not null then round(p_lng::numeric, 5) end)
  returning blood_requests.id, blood_requests.edit_token;
$$;

create or replace function public.resolve_blood_request(p_id bigint, p_token uuid, p_resolved boolean default true)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  update blood_requests set resolved = p_resolved where id = p_id and edit_token = p_token;
  return found;
end $$;

-- ------------------------------------------------------------------ permissions for the functions
revoke all on function
  public.create_food_post(text,int,text,text,text,text,int,double precision,double precision), public.claim_food_post(bigint),
  public.unclaim_food_post(bigint,uuid), public.delete_food_post(bigint,uuid),
  public.create_volunteer_op(text,text,text,date,time,time,int,double precision,double precision), public.delete_volunteer_op(bigint,uuid),
  public.signup_volunteer(bigint,text,text), public.cancel_volunteer_signup(uuid),
  public.create_blood_donor(text,text,text,date), public.delete_blood_donor(bigint,uuid),
  public.create_blood_request(text,int,text,text,text,double precision,double precision), public.resolve_blood_request(bigint,uuid,boolean)
from public;
grant execute on function
  public.create_food_post(text,int,text,text,text,text,int,double precision,double precision), public.claim_food_post(bigint),
  public.unclaim_food_post(bigint,uuid), public.delete_food_post(bigint,uuid),
  public.create_volunteer_op(text,text,text,date,time,time,int,double precision,double precision), public.delete_volunteer_op(bigint,uuid),
  public.signup_volunteer(bigint,text,text), public.cancel_volunteer_signup(uuid),
  public.create_blood_donor(text,text,text,date), public.delete_blood_donor(bigint,uuid),
  public.create_blood_request(text,int,text,text,text,double precision,double precision), public.resolve_blood_request(bigint,uuid,boolean)
to anon, authenticated;

-- ================================================================== donor alerts
-- A donor can ask to be told when someone in their city needs blood they can give.
-- The browser gives us a "push subscription" (a private address for that phone or computer).
-- It is stored here, never readable by visitors, and used only by the donor-alerts server function
-- (supabase/functions/donor-alerts) to send the notification. No name, phone or email is stored.
create table if not exists public.donor_alerts (
  id          bigint generated always as identity primary key,
  blood_type  text not null check (blood_type in ('O-','O+','A-','A+','B-','B+','AB-','AB+')),
  city        text not null check (char_length(city) between 1 and 60),
  ready_from  date not null default current_date,
  lang        text not null default 'en' check (lang in ('en','ar')),
  endpoint    text not null unique check (endpoint ~ '^https://' and char_length(endpoint) <= 1000),
  p256dh      text not null check (char_length(p256dh) <= 200),
  auth        text not null check (char_length(auth) <= 100),
  edit_token  uuid not null default gen_random_uuid(),
  sent_day    date,
  sent_count  int not null default 0,
  created_at  timestamptz not null default now()
);
alter table public.donor_alerts enable row level security;
revoke all on public.donor_alerts from anon, authenticated;

-- can a donor of type d give red cells to a patient of type p?
create or replace function public.can_give(d text, p text)
returns boolean language sql immutable set search_path = '' as $$
  select (right(d,1) = '-' or right(p,1) = '+')
     and (left(d,1) = 'O' or (d like 'AB%' and p like 'AB%')
          or (left(d,1) = 'A' and d not like 'AB%' and left(p,1) = 'A')
          or (left(d,1) = 'B' and (p like 'B%' or p like 'AB%')));
$$;

-- turn alerts on (or update them) for this browser; returns the token used to turn them off
create or replace function public.save_donor_alert(p_type text, p_city text, p_last date, p_lang text,
                                                   p_endpoint text, p_p256dh text, p_auth text)
returns uuid
language plpgsql security definer set search_path = public as $$
declare t uuid;
begin
  perform public.guard('donor_alert', 6);
  perform public.no_links(p_city);
  insert into donor_alerts (blood_type, city, ready_from, lang, endpoint, p256dh, auth)
  values (p_type, trim(p_city), greatest(current_date, coalesce(p_last + 56, current_date)),
          case when p_lang = 'ar' then 'ar' else 'en' end, p_endpoint, p_p256dh, p_auth)
  on conflict (endpoint) do update set blood_type = excluded.blood_type, city = excluded.city,
    ready_from = excluded.ready_from, lang = excluded.lang, p256dh = excluded.p256dh, auth = excluded.auth
  returning edit_token into t;
  return t;
end $$;

create or replace function public.delete_donor_alert(p_token uuid)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  delete from donor_alerts where edit_token = p_token;
  return found;
end $$;

-- for the server function only: who should hear about request p_request?
-- Matching blood, same city, ready to give, and at most 3 alerts a day per donor.
create or replace function public.alert_targets(p_request bigint)
returns table (id bigint, endpoint text, p256dh text, auth text, lang text)
language plpgsql security definer set search_path = public as $$
declare r blood_requests;
begin
  select * into r from blood_requests where blood_requests.id = p_request and not resolved;
  if not found then return; end if;
  return query
  update donor_alerts a
     set sent_count = case when a.sent_day = current_date then a.sent_count + 1 else 1 end,
         sent_day = current_date
   where public.can_give(a.blood_type, r.blood_type)
     and lower(a.city) = lower(r.city)
     and a.ready_from <= current_date
     and (a.sent_day is distinct from current_date or a.sent_count < 3)
  returning a.id, a.endpoint, a.p256dh, a.auth, a.lang;
end $$;

-- for the server function only: forget browsers that no longer accept alerts
create or replace function public.drop_donor_alerts(p_ids bigint[])
returns void
language sql security definer set search_path = public as $$
  delete from donor_alerts where id = any(p_ids);
$$;

revoke all on function public.save_donor_alert(text,text,date,text,text,text,text), public.delete_donor_alert(uuid),
  public.alert_targets(bigint), public.drop_donor_alerts(bigint[]) from public, anon, authenticated;
grant execute on function public.save_donor_alert(text,text,date,text,text,text,text), public.delete_donor_alert(uuid)
  to anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    grant execute on function public.alert_targets(bigint), public.drop_donor_alerts(bigint[]) to service_role;
  end if;
end $$;

-- for the server function only: its settings, kept in the encrypted Vault.
--   good_works_alert_secret  password the database uses to wake the function (made by the database)
--   good_works_vapid_public / good_works_vapid_private  the push keys (made by the function on its first run)
create or replace function public.alert_config()
returns jsonb
language plpgsql security definer set search_path = public as $$
declare j jsonb;
begin
  select coalesce(jsonb_object_agg(name, decrypted_secret), '{}') into j from vault.decrypted_secrets
   where name in ('good_works_alert_secret', 'good_works_vapid_public', 'good_works_vapid_private');
  return j;
end $$;

create or replace function public.set_alert_vapid(p_public text, p_private text)
returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from vault.secrets where name = 'good_works_vapid_private') then return false; end if;
  perform vault.create_secret(p_public, 'good_works_vapid_public');
  perform vault.create_secret(p_private, 'good_works_vapid_private');
  return true;
end $$;
revoke all on function public.alert_config(), public.set_alert_vapid(text, text) from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'service_role') then
    grant execute on function public.alert_config(), public.set_alert_vapid(text, text) to service_role;
  end if;
end $$;

-- When a blood request is posted, wake the server function. It needs two Vault secrets
-- (see supabase/README.md, "Donor alerts"): good_works_alert_url and good_works_alert_secret.
-- If they or the pg_net extension are missing, requests are still saved; only the alerts are skipped.
do $$ begin
  if exists (select 1 from pg_available_extensions where name = 'pg_net') then
    if exists (select 1 from pg_namespace where nspname = 'extensions') then
      create extension if not exists pg_net with schema extensions;
    else
      create extension if not exists pg_net;
    end if;
  end if;
end $$;

create or replace function public.notify_donor_alerts()
returns trigger
language plpgsql security definer set search_path = public as $$
declare u text; s text;
begin
  begin
    select decrypted_secret into u from vault.decrypted_secrets where name = 'good_works_alert_url';
    select decrypted_secret into s from vault.decrypted_secrets where name = 'good_works_alert_secret';
    if u is not null and s is not null then
      perform net.http_post(url := u, body := jsonb_build_object('request_id', new.id),
        headers := jsonb_build_object('Content-Type', 'application/json', 'x-alert-secret', s));
    end if;
  exception when others then
    null; -- never block a blood request because an alert could not be sent
  end;
  return new;
end $$;
revoke all on function public.notify_donor_alerts() from public, anon, authenticated;

drop trigger if exists blood_request_alerts on public.blood_requests;
create trigger blood_request_alerts after insert on public.blood_requests
  for each row execute function public.notify_donor_alerts();
