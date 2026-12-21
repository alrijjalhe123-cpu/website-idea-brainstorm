// Good Works: donor alerts.
// The database calls this function when an urgent blood request is posted (see the
// "donor alerts" part of supabase/schema.sql). It finds donors who turned on alerts for a
// matching blood type in the same city and sends each one a push notification.
//
// Nothing to configure here: its settings live in the database Vault.
//   - good_works_alert_secret: the password the database sends when it wakes this function.
//   - good_works_vapid_public / _private: the push keys. On its first run this function makes them
//     itself, so the private key never leaves Supabase. Open the function's address in a browser
//     to see the public key, which goes in assets/config.js as "vapid".
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.
import webpush from "npm:web-push@3.6.7";

const SITE = "https://alrijjalhe123-cpu.github.io/website-idea-brainstorm/";
const URL_ = Deno.env.get("SUPABASE_URL") ?? "";
const KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";
const headers: Record<string, string> = { apikey: KEY, "Content-Type": "application/json" };
if (KEY.startsWith("eyJ")) headers.Authorization = `Bearer ${KEY}`;

async function rpc(name: string, args: unknown = {}) {
  const r = await fetch(`${URL_}/rest/v1/rpc/${name}`, { method: "POST", headers, body: JSON.stringify(args) });
  if (!r.ok) throw new Error(`${name}: ${r.status} ${await r.text()}`);
  const t = await r.text();
  return t ? JSON.parse(t) : null;
}

type Config = { good_works_alert_secret?: string; good_works_vapid_public?: string; good_works_vapid_private?: string };
async function config(): Promise<Config> {
  let c: Config = await rpc("alert_config");
  if (!c.good_works_vapid_private) {
    const k = webpush.generateVAPIDKeys();
    await rpc("set_alert_vapid", { p_public: k.publicKey, p_private: k.privateKey });
    c = await rpc("alert_config");
  }
  return c;
}

const nice = (t: string) => t.replace("-", "−");
function message(lang: string, q: { blood_type: string; units: number; hospital: string; city: string }) {
  if (lang === "ar") {
    const t = "\u2066" + nice(q.blood_type) + "\u2069"; // keep "O−" left to right inside Arabic
    return {
      title: `عاجل: مطلوب دم ${t} في ${q.city}`,
      body: `${q.hospital} يحتاج ${q.units} ${q.units === 1 ? "وحدة" : "وحدات"}. يمكنك المساعدة. اضغط لمعرفة رقم المستشفى.`,
    };
  }
  return {
    title: `Urgent: ${nice(q.blood_type)} blood needed in ${q.city}`,
    body: `${q.hospital} needs ${q.units} unit${q.units === 1 ? "" : "s"}. You can help. Tap to see the hospital's number.`,
  };
}

Deno.serve(async (req) => {
  try {
    const c = await config();
    // GET: show the public push key (it is public by design)
    if (req.method === "GET") return Response.json({ vapid: c.good_works_vapid_public });

    if (req.method !== "POST" || !c.good_works_alert_secret || req.headers.get("x-alert-secret") !== c.good_works_alert_secret) {
      return new Response("Not allowed", { status: 401 });
    }
    webpush.setVapidDetails(SITE, c.good_works_vapid_public!, c.good_works_vapid_private!);
    const id = Number((await req.json()).request_id);
    if (!Number.isInteger(id)) return new Response("Bad request", { status: 400 });

    const r = await fetch(`${URL_}/rest/v1/blood_requests?id=eq.${id}&select=blood_type,units,hospital,city`, { headers });
    const [q] = r.ok ? await r.json() : [];
    if (!q) return Response.json({ matched: 0, note: "request not found" });

    const targets: { id: number; endpoint: string; p256dh: string; auth: string; lang: string }[] =
      (await rpc("alert_targets", { p_request: id })) ?? [];
    const gone: number[] = [];
    let sent = 0;
    await Promise.all(targets.map(async (t) => {
      const payload = JSON.stringify({ ...message(t.lang, q), url: `blood-donor/?req=${id}#requests`, tag: `req-${id}`, lang: t.lang });
      try {
        await webpush.sendNotification({ endpoint: t.endpoint, keys: { p256dh: t.p256dh, auth: t.auth } }, payload,
          { TTL: 6 * 3600, urgency: "high" });
        sent++;
      } catch (e) {
        const code = (e as { statusCode?: number }).statusCode;
        // 404 and 410 mean the browser turned alerts off or the app was removed
        if (code === 404 || code === 410) gone.push(t.id);
        console.log(`push failed (${code ?? (e as Error).message}) for alert ${t.id}`);
      }
    }));
    if (gone.length) await rpc("drop_donor_alerts", { p_ids: gone });
    console.log(`request ${id}: ${targets.length} matched, ${sent} sent, ${gone.length} removed`);
    return Response.json({ matched: targets.length, sent, removed: gone.length });
  } catch (e) {
    console.error(e);
    return new Response("Error", { status: 500 });
  }
});
