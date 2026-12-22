// node qa/pay.test.mjs — the payment function refuses forged bank answers (no network, no database)
import { makeHandler, alifToken } from '../backend/functions/pay/core.js';
const ID = 'term1', PW = 'secret', ref = 'OSHREF1'; let events = 0, applied = [], bank = { status: 'ok', transactionId: 'T9', amount: '240.00', orderId: ref };
const q = n => { const o = { select: () => o, eq: () => o, gt: () => Promise.resolve({ count: events }), maybeSingle: async () => ({ data: null }), insert: async () => { events++; return {} } }; return o };
const db = { from: q, rpc: async (f, a) => { if (f === 'osh_pay_apply') applied.push(a); return { data: f === 'osh_pay_settings' ? { mode: 'live', providers: {} } : { result: 'paid' } } }, auth: { getUser: async () => ({ data: {}, error: 1 }) } };
const h = makeHandler({ db, env: k => ({ ALIF_TERMINAL_ID: ID, ALIF_TERMINAL_PASSWORD: PW, SUPABASE_URL: 'https://x' })[k] || '', fetchFn: async () => new Response(JSON.stringify({ ...bank, token: await alifToken(ID, PW, bank.orderId + bank.status + bank.transactionId) })) });
const post = (p, b, hd = {}) => h(new Request('https://x/functions/v1/pay' + p, { method: 'POST', headers: { 'content-type': 'application/json', ...hd }, body: JSON.stringify(b) }));
let bad = 0; const ok = (n, c) => { console.log((c ? '  ok   ' : '  FAIL ') + n); if (!c) bad++ };
const good = { orderId: ref, status: 'ok', transactionId: 'T9' }; good.token = await alifToken(ID, PW, ref + 'ok' + 'T9');
ok('поддельная подпись отклонена', (await post('/webhook/alif', { ...good, token: 'f'.repeat(64) })).status === 401 && !applied.length);
for (let i = 0; i < 200; i++) await post('/webhook/alif', { ...good, token: 'x' }); ok('журнал не залить мусором', events <= 60);
ok('настоящий ответ принят, сумма взята у банка', (await post('/webhook/alif', good)).status === 200 && applied[0].p_amount === 240);
applied = []; bank = { ...bank, orderId: 'OTHER' }; ok('ответ банка о другом платеже не засчитан', (await post('/webhook/alif', good)).status === 502 && !applied.length);
ok('песочница закрыта в боевом режиме', (await post('/webhook/sandbox', {})).status === 403 && (await post('/sandbox/decide', {})).status === 403);
ok('без входа платёж не создать и возврат не сделать', (await post('/create', {})).status === 401 && (await post('/refund', {})).status === 401);
ok('чужой сайт не получает доступ', (await post('/create', {}, { origin: 'http://localhost:8765' })).headers.get('access-control-allow-origin') === 'https://oshpaz.pages.dev');
process.exit(bad ? 1 : 0);
