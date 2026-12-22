// Real Postgres in memory (PGlite) with the deployed schema: base.sql + every newer migration. Used by sql.test.mjs and server.mjs.
import { PGlite } from '@electric-sql/pglite';
import { pgcrypto } from '@electric-sql/pglite/contrib/pgcrypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const H = path.dirname(fileURLToPath(import.meta.url)), B = path.join(H, '../backend');
const STUB = `
create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls; create role supabase_auth_admin nologin;
create schema auth; create schema storage; create schema extensions; create schema net; create extension pgcrypto schema extensions; grant usage on schema extensions to public; set search_path = public, extensions; create schema vault;
create table auth.users(id uuid primary key default gen_random_uuid(), email text, phone text, encrypted_password text, email_confirmed_at timestamptz, phone_confirmed_at timestamptz);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.uid', true), '')::uuid $$;
grant usage on schema auth, storage, public to anon, authenticated; grant execute on function auth.uid() to anon, authenticated;
create table storage.buckets(id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
create table storage.objects(id uuid primary key default gen_random_uuid(), bucket_id text, name text, owner_id text, metadata jsonb, created_at timestamptz default now(), unique(bucket_id, name));
alter table storage.objects enable row level security; grant select, insert, update, delete on storage.objects to anon, authenticated;
create function net.http_post(url text, headers jsonb default '{}', body jsonb default '{}', timeout_milliseconds int default 1000) returns bigint language sql as $$ select 1::bigint $$;
create table vault.decrypted_secrets(name text, decrypted_secret text);
create publication supabase_realtime;
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;
`;
export async function makeDb() {
  const db = new PGlite({ extensions: { pgcrypto } });
  await db.exec(STUB);
  let base = fs.readFileSync(path.join(B, 'base.sql'), 'utf8').replace(/^.*(create|drop) extension.*$/gm, '').replace(/;\s*;/g, ';');
  for (const part of base.split(/^-- ==== /m).slice(1)) { try { await db.exec('-- ' + part) } catch (e) { throw new Error('base: ' + part.slice(0, 60) + ' :: ' + e.message) } }
  for (const f of fs.readdirSync(path.join(B, 'migrations')).filter(f => /^\d{8}_/.test(f) && f > '20261207_z').sort()) await db.exec(fs.readFileSync(path.join(B, 'migrations', f), 'utf8'));
  // one statement as a signed-in user, exactly how PostgREST does it
  const as = (uid, sql, params = []) => db.transaction(async tx => {
    await tx.query("select set_config('request.uid', $1, true)", [uid || '']);
    await tx.exec('set local role ' + (uid ? 'authenticated' : 'anon'));
    return (await tx.query(sql, params)).rows;
  });
  const user = async mail => (await db.query("insert into auth.users(email, email_confirmed_at) values ($1, now()) returning id", [mail])).rows[0].id;
  return { db, as, user };
}
