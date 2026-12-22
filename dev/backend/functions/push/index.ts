// Edge function `push`: sends Web Push notifications. Called only by the database (pg_net) with a shared secret.
// VAPID keys are generated here on first use and kept in osh_pay_secrets (service role only); the public half is
// served to the app through the osh_push_config() RPC. Nothing secret passes through chat or the repository.
import { createClient } from "npm:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});
const SUBJECT = Deno.env.get("APP_URL") || "https://oshpaz.pages.dev";
const J = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "content-type": "application/json" } });
const b64u = (u8: Uint8Array) => btoa(String.fromCharCode(...u8)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");

type L = "ru" | "tg" | "en";
const T: Record<string, Record<L, [string, string]>> = {
  new_order: { ru: ["Новая заявка", "{a}"], tg: ["Дархости нав", "{a}"], en: ["New request", "{a}"] },
  accepted: { ru: ["Специалист принял заявку", "Откройте заказ"], tg: ["Мутахассис дархостро қабул кард", "Фармоишро кушоед"], en: ["The specialist accepted your request", "Open the order"] },
  declined: { ru: ["Специалист отклонил заявку", "Выберите другого специалиста"], tg: ["Мутахассис дархостро рад кард", "Мутахассиси дигарро интихоб кунед"], en: ["The specialist declined your request", "Choose another specialist"] },
  done: { ru: ["Заказ выполнен", "Оставьте отзыв о специалисте"], tg: ["Фармоиш иҷро шуд", "Дар бораи мутахассис шарҳ гузоред"], en: ["Order completed", "Leave a review"] },
  cancelled: { ru: ["Клиент отменил заказ", "{a}"], tg: ["Мизоҷ фармоишро бекор кард", "{a}"], en: ["The client cancelled the order", "{a}"] },
  avail: { ru: ["Специалист уже на Oshpaz", "Откройте приложение и выберите время"], tg: ["Мутахассис аллакай дар Oshpaz", "Барномаро кушоед ва вақтро интихоб кунед"], en: ["A specialist is now on Oshpaz", "Open the app and choose a time"] },
  trip: { ru: ["Повар выехал к вам", "Смотрите на карте, где он"], tg: ["Ошпаз ба сӯи шумо баромад", "Дар харита бинед, ки ӯ куҷост"], en: ["Your chef is on the way", "See where they are on the map"] },
  here: { ru: ["Повар на месте", "Встречайте"], tg: ["Ошпаз расид", "Пешвоз гиред"], en: ["Your chef has arrived", "Please meet them"] },
  msg: { ru: ["Новое сообщение", "Откройте чат по заказу"], tg: ["Паёми нав", "Чати фармоишро кушоед"], en: ["New message", "Open the order chat"] },
};

async function secret(name: string): Promise<string | null> {
  const { data } = await db.from("osh_pay_secrets").select("value").eq("name", name).maybeSingle();
  return data?.value ?? null;
}
async function vapid(): Promise<{ pub: string; priv: string }> {
  const pub0 = await secret("vapid_public"), priv0 = await secret("vapid_private");
  if (pub0 && priv0) return { pub: pub0, priv: priv0 };
  const kp = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
  const jwk = await crypto.subtle.exportKey("jwk", kp.privateKey);
  const pub = b64u(new Uint8Array(await crypto.subtle.exportKey("raw", kp.publicKey)));
  const ins = await db.from("osh_pay_secrets").upsert([{ name: "vapid_private", value: jwk.d! }], { onConflict: "name", ignoreDuplicates: true }).select();
  if (ins.data && ins.data.length) await db.from("osh_pay_secrets").upsert([{ name: "vapid_public", value: pub }], { onConflict: "name" });
  for (let i = 0; i < 10; i++) {
    const p = await secret("vapid_public"), q = await secret("vapid_private");
    if (p && q) return { pub: p, priv: q };
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error("vapid_unavailable");
}
function same(a: string, b: string) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return J({ error: "method" }, 405);
  const hook = await secret("push_hook");
  if (!hook || !same(req.headers.get("x-hook-secret") || "", hook)) return J({ error: "forbidden" }, 403);
  let b: any;
  try { b = await req.json(); } catch { return J({ error: "bad_json" }, 400); }
  const keys = await vapid();
  if (b.kind === "init") return J({ ok: true, public: keys.pub });
  const t = T[String(b.kind)];
  if (!t || !/^[0-9a-f-]{36}$/.test(String(b.uid)) || !/^[A-Za-z0-9_-]{4,40}$/.test(String(b.oid || "x_x_x"))) return J({ error: "bad_request" }, 400);
  webpush.setVapidDetails(SUBJECT, keys.pub, keys.priv);
  const { data: subs } = await db.from("osh_push_subs").select("id,endpoint,p256dh,auth,lang,fails").eq("uid", b.uid).limit(10);
  let sent = 0, gone = 0, failed = 0;
  const url = "./?o=" + String(b.oid || "");
  const topic = (String(b.kind).slice(0, 1) + String(b.oid || "")).replace(/[^A-Za-z0-9_-]/g, "").slice(0, 32);
  await Promise.all((subs || []).map(async (s) => {
    const lang = (["ru", "tg", "en"].includes(s.lang) ? s.lang : "ru") as L;
    const a = String(b.a || "");
    const payload = JSON.stringify({ title: t[lang][0].replace("{a}", a), body: t[lang][1].replace("{a}", a), url, tag: topic || "oshpaz" });
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, payload, { TTL: 43200, urgency: "high", topic: topic || undefined });
      sent++;
      await db.from("osh_push_subs").update({ last_ok: new Date().toISOString(), fails: 0 }).eq("id", s.id);
    } catch (e: any) {
      const code = e?.statusCode;
      if (code === 404 || code === 410) { gone++; await db.from("osh_push_subs").delete().eq("id", s.id); }
      else {
        failed++;
        if ((s.fails || 0) + 1 >= 5) await db.from("osh_push_subs").delete().eq("id", s.id);
        else await db.from("osh_push_subs").update({ fails: (s.fails || 0) + 1 }).eq("id", s.id);
      }
    }
  }));
  return J({ total: (subs || []).length, sent, gone, failed });
});
