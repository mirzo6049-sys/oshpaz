// Test bench: serves the built site with a fake supabase-js talking to a real local Postgres. node server.mjs [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { makeDb } from './db.mjs';
const H = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(H, '../..'), PORT = +process.argv[2] || 8765;
const { db, as } = await makeDb(); let rev = 0; const blobs = new Map(); let seq = 0;
const MT = { html: 'text/html; charset=utf-8', js: 'text/javascript', jpg: 'image/jpeg', png: 'image/png', webmanifest: 'application/json', css: 'text/css' };
const id = s => { if (!/^[a-z_][a-z0-9_]*$/.test(s)) throw new Error('ident ' + s); return '"' + s + '"' };
const body = r => new Promise(ok => { const c = []; r.on('data', x => c.push(x)); r.on('end', () => ok(Buffer.concat(c))) });
async function api(p, uid, b, u) {
  if (p === 'rev') return { rev };
  if (p === 'login') { let r = (await db.query('select id from auth.users where email=$1', [b.email])).rows[0]; if (!r) r = (await db.query('insert into auth.users(email,email_confirmed_at) values($1,now()) returning id', [b.email])).rows[0]; return r }
  if (p === 'sql') { rev++; return { rows: (await db.query(b.q, b.p || [])).rows } }
  if (p === 'as') { rev++; return { rows: await as(b.uid, b.q, b.p || []) } }
  if (p === 'rpc') { rev++; const k = Object.keys(b.a), named = k.map((x, i) => `${id(x)} => $${i + 1}`).join(','); const r = await as(uid, `select public.${id(b.f)}(${named}) r`, k.map(x => b.a[x])); return { data: r[0].r, error: null } }
  if (p === 'rm') { rev++; for (const n of b.L) { const r = await as(uid, 'delete from storage.objects where bucket_id=$1 and name=$2 returning id', [b.b, n]); if (r.length) blobs.delete(b.b + '/' + n) } return { data: [], error: null } }
  if (p === 'q') { const T = 'public.' + id(b.t), P = [], w = b.w.length ? ' where ' + b.w.map(([k, v]) => { P.push(v); return `${id(k)}=$${P.length}` }).join(' and ') : b.in ? ` where ${id(b.in[0])} = any($${P.push(b.in[1])})` : '';
    if (b.op === 'select') return { data: await as(uid, `select ${b.cols === '*' ? '*' : b.cols.split(',').map(id).join(',')} from ${T}${w}`, P), error: null };
    rev++; if (b.op === 'delete') { await as(uid, `delete from ${T}${w}`, P); return { data: null, error: null } }
    const ks = Object.keys(b.d), off = P.length; ks.forEach(k => P.push(b.d[k]));
    const sql = b.op === 'insert' ? `insert into ${T}(${ks.map(id)}) values(${ks.map((_, i) => '$' + (i + 1 + off))})` : `update ${T} set ${ks.map((k, i) => `${id(k)}=$${i + 1 + off}`)}${w}`;
    return { data: await as(uid, sql + (b.ret ? ` returning ${b.ret.split(',').map(id)}` : ''), P), error: null } }
  throw new Error('no route ' + p) }
async function pay(p, uid, b) { rev++; // same contract as functions/pay; the "bank" answers through /mock/sql from the test
  if (p === '/create') { const ref = 'ref' + (++seq); await db.query("select public.osh_pay_create($1,$2,$3,'sandbox',$4)", [b.order_id, uid, b.provider, ref]); return { url: '/?bank=' + ref + '&pay=' + b.order_id } }
  if (p === '/status') { const o = (await db.query('select doc from public.osh_orders where id=$1 and client_uid=$2', [b.order_id, uid])).rows[0]; const y = (await db.query('select status, fail_reason from public.osh_payments where order_id=$1 order by created_at desc limit 1', [b.order_id])).rows[0]; return { paid: !!o.doc.paid, st: o.doc.st, payment: y && { status: y.status, reason: y.fail_reason } } } }
let Q = Promise.resolve(); // PGlite has one connection
http.createServer(async (q, r) => { const u = new URL(q.url, 'http://x'), uid = q.headers['x-uid'] || '', J = o => { r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify(o)) };
  const run = f => { const p = Q.then(f); Q = p.catch(() => {}); return p };
  try {
    if (u.pathname.startsWith('/functions/v1/pay')) { const b = JSON.parse(await body(q)); return J(await run(() => pay(u.pathname.slice(17), (q.headers.authorization || '').slice(7), b))) }
    if (u.pathname === '/mock/up') { const d = await body(q); rev++; await run(() => as(uid, 'insert into storage.objects(bucket_id,name,owner_id) values($1,$2,$3)', [u.searchParams.get('b'), u.searchParams.get('p'), uid])); blobs.set(u.searchParams.get('b') + '/' + u.searchParams.get('p'), [q.headers['content-type'], d]); return J({ data: {}, error: null }) }
    if (u.pathname === '/mock/down') { const k = [u.searchParams.get('b'), u.searchParams.get('p')], ok = (await run(() => as(uid, 'select id from storage.objects where bucket_id=$1 and name=$2', k))).length; const x = blobs.get(k.join('/')); if (!ok || !x) { r.writeHead(404); return r.end() } r.writeHead(200, { 'content-type': x[0] }); return r.end(x[1]) }
    if (u.pathname.startsWith('/mock/')) { const b = JSON.parse((await body(q)).toString() || '{}'); return J(await run(() => api(u.pathname.slice(6), uid, b, u))) }
    if (u.pathname === '/config.js') { r.writeHead(200, { 'content-type': 'text/javascript' }); return r.end(`window.OSH_SB={url:location.origin,key:'k',google:false,phone:false,trip:true};`) }
    if (u.pathname === '/vendor/supabase.js') { r.writeHead(200, { 'content-type': 'text/javascript' }); return r.end(fs.readFileSync(path.join(H, 'mock-supabase.js'))) }
    const f = path.join(ROOT, path.normalize(u.pathname === '/' ? '/index.html' : u.pathname)); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end() }
    r.writeHead(200, { 'content-type': MT[f.split('.').pop()] || 'application/octet-stream' }); r.end(fs.readFileSync(f))
  } catch (e) { J({ data: null, error: { message: String(e.message) }, rows: null }) } }).listen(PORT, () => console.log('ready ' + PORT));
