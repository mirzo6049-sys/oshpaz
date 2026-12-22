// OSHPAZ payments core. Plain ES module, no Deno-only globals, so it can be unit-tested in Node.
// The server (not the browser) is the only place a payment can become "paid":
//   provider callback -> signature check -> status re-check through the provider API -> osh_pay_apply (SQL, idempotent)
const te = new TextEncoder();

export async function hmacHex(key, data) {
  const k = await crypto.subtle.importKey('raw', te.encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const s = await crypto.subtle.sign('HMAC', k, te.encode(data));
  return [...new Uint8Array(s)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export function safeEq(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}
export const money = (n) => Number(n).toFixed(2);

// Alif Acquiring: token = HMAC_SHA256(dataToSign, HMAC_SHA256(terminalPassword, terminalId))
export async function alifToken(terminalId, terminalPassword, dataToSign) {
  const secret = await hmacHex(terminalId, terminalPassword);
  return hmacHex(secret, dataToSign);
}

const ALIF_GATE = { korti_milli: 'korti_milli', alif: 'wallet' };
const OK_STATUS = new Set(['ok', 'settled', 'approved']);

export function makeHandler({ db, env, fetchFn }) {
  const E = (k) => env(k) || '';
  const APP_URL = () => (E('APP_URL') || 'https://oshpaz.pages.dev').replace(/\/+$/, '');
  const FN_URL = () => `${E('SUPABASE_URL').replace(/\/+$/, '')}/functions/v1/pay`;
  const ORIGINS = ['https://oshpaz.pages.dev', 'https://oshpaz.tj', 'https://www.oshpaz.tj'];
  let sandboxSecret = null;

  const cors = (req) => {
    const o = req.headers.get('origin') || '';
    return {
      'access-control-allow-origin': ORIGINS.includes(o) ? o : ORIGINS[0],
      'access-control-allow-headers': 'authorization, content-type, apikey, x-client-info',
      'access-control-allow-methods': 'POST, GET, OPTIONS',
      'access-control-max-age': '600',
      vary: 'origin',
    };
  };
  const json = (req, obj, status = 200) =>
    new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...cors(req) } });

  async function getSandboxSecret() {
    if (sandboxSecret) return sandboxSecret;
    const { data, error } = await db.from('osh_pay_secrets').select('value').eq('name', 'sandbox_hmac').maybeSingle();
    if (error || !data) throw new Error('sandbox_secret_missing');
    sandboxSecret = data.value;
    return sandboxSecret;
  }
  async function authUser(req) {
    const t = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
    if (!t) return null;
    const { data, error } = await db.auth.getUser(t);
    return error || !data || !data.user ? null : data.user;
  }
  async function isAdmin(uid) {
    const { data } = await db.from('osh_accounts').select('adm,ban').eq('uid', uid).maybeSingle();
    return !!(data && data.adm && !data.ban);
  }
  async function settings() {
    const { data, error } = await db.rpc('osh_pay_settings');
    if (error) throw error;
    return data || { mode: 'off', providers: {} };
  }
  async function apply(ref, status, txn, amount, cur, src, payload) {
    const { data, error } = await db.rpc('osh_pay_apply', {
      p_ref: ref, p_status: status, p_txn: txn == null ? null : String(txn),
      p_amount: amount == null || amount === '' ? null : Number(amount), p_cur: cur == null ? null : cur,
      p_src: src, p_payload: payload || {},
    });
    if (error) throw error;
    return data;
  }
  // strangers may knock on the webhook all day: write down the first 60 bad signatures an hour, not millions
  async function badSignature(payload) {
    const { count } = await db.from('osh_payment_events').select('id', { count: 'exact', head: true }).eq('kind', 'webhook_bad_signature').gt('at', new Date(Date.now() - 36e5).toISOString());
    if ((count || 0) < 60) await logEvent(null, 'webhook_bad_signature', false, payload);
  }
  async function logEvent(paymentId, kind, ok, payload) {
    await db.from('osh_payment_events').insert({ payment_id: paymentId || null, kind, ok, payload: payload || {} });
  }

  // ---------- Alif adapter (Korti Milli and Alif wallet through one acquiring terminal) ----------
  const alifCfg = () => {
    const id = E('ALIF_TERMINAL_ID'), pwd = E('ALIF_TERMINAL_PASSWORD');
    if (!id || !pwd) return null;
    return { id, pwd, base: E('ALIF_ENV') === 'prod' ? 'https://web.alif.tj' : 'https://test-web.alif.tj', cur: E('ALIF_CURRENCY') || 'TJS' };
  };
  async function alifPost(cfg, path, body, headers) {
    const r = await fetchFn(cfg.base + path, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json', ...(headers || {}) }, body: JSON.stringify(body) });
    const txt = await r.text();
    let j; try { j = JSON.parse(txt); } catch { throw new Error('alif_non_json_' + r.status); }
    return { status: r.status, body: j };
  }
  async function alifInit(cfg, { ref, amount, gate, info, phone, returnUrl }) {
    const callback = `${FN_URL()}/webhook/alif`;
    const body = { order_id: ref, amount: money(amount), gate, callback_url: callback, return_url: returnUrl, info, key: cfg.id };
    if (phone) body.phone = phone;
    body.token = await alifToken(cfg.id, cfg.pwd, cfg.id + ref + money(amount) + callback);
    const r = await alifPost(cfg, '/v2/', body, { gate });
    if (r.status !== 200 || !r.body || Number(r.body.code) !== 200 || !r.body.url) throw new Error('alif_init_failed');
    return r.body.url;
  }
  // returns { status, txn, amount } only when Alif's own signature on the answer is valid
  async function alifCheck(cfg, ref) {
    const body = { key: cfg.id, orderId: ref, token: await alifToken(cfg.id, cfg.pwd, cfg.id + ref) };
    const r = await alifPost(cfg, '/checktxn', body);
    const b = r.body || {};
    if (r.status !== 200 || !b.status || !b.token) return null;
    const want = await alifToken(cfg.id, cfg.pwd, String(b.orderId || ref) + String(b.status) + String(b.transactionId || ''));
    if (!safeEq(want, String(b.token))) return null;
    if (b.orderId != null && String(b.orderId) !== ref) return null; // the answer must be about this very payment
    return { status: String(b.status), txn: b.transactionId == null ? null : String(b.transactionId), amount: b.amount, orderId: String(b.orderId || ref) };
  }
  async function alifCancel(cfg, txn, amount, reason) {
    const a = money(amount);
    const body = { key: cfg.id, transaction_id: String(txn), amount: a, token: await alifToken(cfg.id, cfg.pwd, cfg.id + String(txn) + a) };
    if (reason) body.reason = String(reason).slice(0, 120);
    const r = await alifPost(cfg, '/cancel/standard', body);
    return r.status === 200;
  }
  const mapAlif = (s) => (OK_STATUS.has(s) ? 'ok' : s === 'failed' ? 'failed' : s === 'canceled' || s === 'cancelled' ? 'canceled' : 'pending');

  async function settleFromAlif(cfg, ref, src) {
    const c = await alifCheck(cfg, ref);
    if (!c) return null;
    const st = mapAlif(c.status);
    return apply(ref, st, c.txn, c.amount, cfg.cur, src, { provider_status: c.status });
  }

  // ---------- routes ----------
  async function create(req) {
    const user = await authUser(req);
    if (!user) return json(req, { error: 'unauthorized' }, 401);
    let b; try { b = await req.json(); } catch { return json(req, { error: 'bad_request' }, 400); }
    const orderId = String(b.order_id || ''), provider = String(b.provider || '');
    if (!/^[A-Za-z0-9_-]{4,40}$/.test(orderId) || !['korti_milli', 'alif', 'dc'].includes(provider)) return json(req, { error: 'bad_request' }, 400);
    const s = await settings();
    if (s.mode === 'off') return json(req, { error: 'pay_off' }, 409);
    let gate = 'sandbox', cfg = null;
    if (s.mode === 'live') {
      if (!(s.providers && s.providers[provider])) return json(req, { error: 'provider_unavailable' }, 503);
      if (provider === 'dc') return json(req, { error: 'provider_unavailable' }, 503);
      cfg = alifCfg();
      if (!cfg) return json(req, { error: 'provider_unavailable' }, 503);
      gate = ALIF_GATE[provider];
    }
    const ref = 'OSH' + Date.now().toString(36).toUpperCase() + crypto.randomUUID().replace(/-/g, '').slice(0, 5).toUpperCase();
    const { data, error } = await db.rpc('osh_pay_create', { p_order: orderId, p_uid: user.id, p_provider: provider, p_gate: gate, p_ref: ref });
    if (error) {
      const m = String(error.message || '');
      const code = ['pay_off', 'forbidden', 'not_payable', 'already_paid', 'rate_limit', 'bad_amount', 'bad_provider'].find((x) => m.includes(x)) || 'create_failed';
      return json(req, { error: code }, code === 'forbidden' ? 403 : code === 'rate_limit' ? 429 : 409);
    }
    const returnUrl = `${APP_URL()}/?pay=${encodeURIComponent(orderId)}`;
    try {
      let url;
      if (s.mode === 'test') {
        const sec = await getSandboxSecret();
        const open = await hmacHex(sec, `open|${ref}|${money(data.amount)}`);
        url = `${APP_URL()}/pay-sandbox.html?ref=${encodeURIComponent(ref)}&open=${open}&p=${provider}`;
      } else {
        url = await alifInit(cfg, { ref, amount: data.amount, gate, info: `OSHPAZ ${orderId}`, returnUrl });
      }
      return json(req, { url, ref, payment_id: data.payment_id, amount: data.amount, currency: 'TJS', mode: s.mode });
    } catch (e) {
      await apply(ref, 'failed', null, null, null, 'init', { reason: 'init_failed' }).catch(() => {});
      await logEvent(data.payment_id, 'init_error', false, { msg: String(e && e.message).slice(0, 120) }).catch(() => {});
      return json(req, { error: 'provider_error' }, 502);
    }
  }

  async function status(req) {
    const user = await authUser(req);
    if (!user) return json(req, { error: 'unauthorized' }, 401);
    let b = {}; try { b = await req.json(); } catch { /* GET */ }
    const orderId = String(b.order_id || new URL(req.url).searchParams.get('order_id') || '');
    if (!/^[A-Za-z0-9_-]{4,40}$/.test(orderId)) return json(req, { error: 'bad_request' }, 400);
    await db.rpc('osh_pay_expire');
    const { data: o } = await db.from('osh_orders').select('id,client_uid,doc').eq('id', orderId).maybeSingle();
    if (!o || o.client_uid !== user.id) return json(req, { error: 'not_found' }, 404);
    let { data: p } = await db.from('osh_payments').select('id,merchant_ref,provider,mode,status,fail_reason,amount,paid_at').eq('order_id', orderId).order('created_at', { ascending: false }).limit(1).maybeSingle();
    // lost webhook / user came back from the bank app: ask the provider ourselves
    if (p && ['created', 'pending'].includes(p.status) && p.mode === 'live') {
      const cfg = alifCfg();
      if (cfg) {
        try { await settleFromAlif(cfg, p.merchant_ref, 'status'); } catch (_) { /* keep pending */ }
        const r = await db.from('osh_payments').select('id,merchant_ref,provider,mode,status,fail_reason,amount,paid_at').eq('id', p.id).maybeSingle();
        if (r.data) p = r.data;
      }
    }
    const { data: o2 } = await db.from('osh_orders').select('doc').eq('id', orderId).maybeSingle();
    const doc = (o2 && o2.doc) || o.doc || {};
    return json(req, { st: doc.st, paid: doc.paid === 1, payment: p ? { status: p.status, provider: p.provider, reason: p.fail_reason, amount: p.amount, mode: p.mode } : null });
  }

  async function webhookAlif(req) {
    const cfg = alifCfg();
    if (!cfg) return json(req, { error: 'not_configured' }, 503);
    let b; try { b = await req.json(); } catch { return json(req, { error: 'bad_request' }, 400); }
    if (b && (b.event === 'cancel' || b.event === 'confirm')) {
      const want = await alifToken(cfg.id, cfg.pwd, cfg.id + String(b.transaction_id || b.transactionId || '') + String(b.status || ''));
      if (!safeEq(want, String(b.token || ''))) { await badSignature({ event: b.event }); return json(req, { error: 'bad_signature' }, 401); }
      if (b.event === 'cancel' && ['ok', 'canceled', 'cancelled', 'success'].includes(String(b.status))) {
        const { data: p } = await db.from('osh_payments').select('merchant_ref').eq('provider_txn', String(b.transaction_id || b.transactionId)).maybeSingle();
        if (p) await apply(p.merchant_ref, 'refunded', String(b.transaction_id || b.transactionId), null, null, 'alif-cancel', { event: 'cancel' });
      }
      return json(req, { ok: true });
    }
    const orderId = String(b.orderId || b.order_id || ''), st = String(b.status || ''), txn = String(b.transactionId || '');
    const want = await alifToken(cfg.id, cfg.pwd, orderId + st + txn);
    if (!orderId || !safeEq(want, String(b.token || ''))) {
      await badSignature({ ref: orderId.slice(0, 40) });
      return json(req, { error: 'bad_signature' }, 401);
    }
    // never trust the callback body alone: re-read the transaction from Alif
    const r = await settleFromAlif(cfg, orderId, 'alif-webhook');
    if (!r) return json(req, { error: 'recheck_failed' }, 502); // Alif will retry
    return json(req, { ok: true, result: r.result });
  }

  async function webhookSandbox(req) {
    const s = await settings();
    if (s.mode !== 'test') return json(req, { error: 'not_available' }, 403);
    let b; try { b = await req.json(); } catch { return json(req, { error: 'bad_request' }, 400); }
    const sec = await getSandboxSecret();
    const want = await hmacHex(sec, `cb|${b.ref}|${b.status}|${b.txn}|${b.amount}|${b.cur}`);
    if (!safeEq(want, String(b.sig || ''))) { await badSignature({ src: 'sandbox' }); return json(req, { error: 'bad_signature' }, 401); }
    const r = await apply(String(b.ref), String(b.status), b.txn, b.amount, b.cur, 'sandbox-webhook', { reason: b.reason });
    return json(req, { ok: true, result: r.result });
  }

  async function sandboxInfo(req, body) {
    const s = await settings();
    if (s.mode !== 'test') return json(req, { error: 'not_available' }, 403);
    const u = new URL(req.url);
    const ref = String((body && body.ref) || u.searchParams.get('ref') || ''), open = String((body && body.open) || u.searchParams.get('open') || '');
    const { data: p } = await db.from('osh_payments').select('id,order_id,amount,status,provider,mode').eq('merchant_ref', ref).maybeSingle();
    if (!p || p.mode !== 'test') return json(req, { error: 'not_found' }, 404);
    const sec = await getSandboxSecret();
    if (!safeEq(await hmacHex(sec, `open|${ref}|${money(p.amount)}`), open)) return json(req, { error: 'forbidden' }, 403);
    return { p, ref, sec, open, res: null };
  }
  async function sandboxGet(req, body) {
    const x = await sandboxInfo(req, body);
    if (x instanceof Response) return x;
    return json(req, { order_id: x.p.order_id, amount: x.p.amount, currency: 'TJS', provider: x.p.provider, status: x.p.status, return_url: `${APP_URL()}/?pay=${encodeURIComponent(x.p.order_id)}` });
  }
  async function sandboxDecide(req, b) {
    const x = await sandboxInfo(req, b);
    if (x instanceof Response) return x;
    const outcome = String(b.outcome || '');
    const map = { ok: ['ok', null], insufficient: ['failed', 'insufficient_funds'], cancel: ['canceled', 'user_cancelled'], declined: ['failed', 'declined'], wrong_amount: ['ok', null] };
    if (!map[outcome]) return json(req, { error: 'bad_request' }, 400);
    const amount = outcome === 'wrong_amount' ? Number(x.p.amount) - 1 : Number(x.p.amount);
    const txn = outcome === 'ok' || outcome === 'wrong_amount' ? 'SBX' + x.ref : '';
    const payload = { ref: x.ref, status: map[outcome][0], txn, amount, cur: 'TJS', reason: map[outcome][1] };
    payload.sig = await hmacHex(x.sec, `cb|${payload.ref}|${payload.status}|${payload.txn}|${payload.amount}|${payload.cur}`);
    // the sandbox "bank" talks to the same signed webhook route a real provider would use
    const wr = await handle(new Request(`${FN_URL()}/webhook/sandbox`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) }));
    const out = await wr.json().catch(() => ({}));
    return json(req, { ok: wr.status === 200, result: out.result || null, return_url: `${APP_URL()}/?pay=${encodeURIComponent(x.p.order_id)}` });
  }

  async function refund(req) {
    const user = await authUser(req);
    if (!user) return json(req, { error: 'unauthorized' }, 401);
    if (!(await isAdmin(user.id))) return json(req, { error: 'forbidden' }, 403);
    let b; try { b = await req.json(); } catch { return json(req, { error: 'bad_request' }, 400); }
    const { data: p } = await db.from('osh_payments').select('id,merchant_ref,provider,mode,status,provider_txn,refund_due,amount').eq('id', String(b.payment_id || '')).maybeSingle();
    if (!p) return json(req, { error: 'not_found' }, 404);
    if (p.status !== 'refund_pending') return json(req, { error: 'bad_state' }, 409);
    if (p.mode === 'test') {
      const r = await apply(p.merchant_ref, 'refunded', p.provider_txn, null, null, 'sandbox-refund', {});
      await logEvent(p.id, 'refund_done', true, { by: user.id, mode: 'test' });
      return json(req, { ok: true, result: r.result });
    }
    const cfg = alifCfg();
    if (!cfg || p.provider === 'dc' || !p.provider_txn) return json(req, { error: 'manual_refund_required' }, 409);
    if (Number(p.refund_due) !== Number(p.amount)) return json(req, { error: 'manual_refund_required' }, 409); // Alif cancels whole payments only
    const ok = await alifCancel(cfg, p.provider_txn, p.amount, 'refund');
    await logEvent(p.id, 'refund_requested', ok, { by: user.id });
    return ok ? json(req, { ok: true, result: 'requested' }) : json(req, { error: 'provider_error' }, 502);
  }

  async function handle(req) {
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
    if (Number(req.headers.get('content-length') || 0) > 20000) return json(req, { error: 'too_large' }, 413);
    const path = new URL(req.url).pathname.replace(/\/+$/, '');
    try {
      if (path.endsWith('/create') && req.method === 'POST') return await create(req);
      if (path.endsWith('/status')) return await status(req);
      if (path.endsWith('/webhook/alif') && req.method === 'POST') return await webhookAlif(req);
      if (path.endsWith('/webhook/sandbox') && req.method === 'POST') return await webhookSandbox(req);
      if (path.endsWith('/sandbox/info')) return await sandboxGet(req, req.method === 'POST' ? await req.json().catch(() => ({})) : {});
      if (path.endsWith('/sandbox/decide') && req.method === 'POST') return await sandboxDecide(req, await req.json().catch(() => ({})));
      if (path.endsWith('/refund') && req.method === 'POST') return await refund(req);
      return json(req, { error: 'not_found' }, 404);
    } catch (e) {
      console.error('pay error', e && e.message);
      return json(req, { error: 'server_error' }, 500);
    }
  }
  return handle;
}
