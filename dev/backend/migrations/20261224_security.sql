-- Security review of 22.12.2026. Additive; old data is kept.

-- 1. The client's address: the specialist gets it from the server only after accepting (before, only the screen hid it)
create table public.osh_addr(
  id text primary key, client_uid uuid not null references auth.users(id) on delete cascade,
  doc jsonb not null, created_at timestamptz not null default now());
create index osh_addr_uid on public.osh_addr(client_uid);
alter table public.osh_addr enable row level security;
revoke all on public.osh_addr from anon, authenticated;
grant select on public.osh_addr to authenticated;
create policy osh_addr_sel on public.osh_addr for select to authenticated
  using (client_uid = (select auth.uid()) or (select public.osh_is_admin()));

-- runs after osh_orders_bi (triggers fire in name order)
create or replace function public.osh_t_orders_guard_ins() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if public.osh_sys() then return new; end if;
  if coalesce(new.doc->>'addr', '') <> '' then
    insert into public.osh_addr(id, client_uid, doc)
    values (new.id, new.client_uid, jsonb_build_object('id', new.id, 'addr', new.doc->>'addr'));
    new.doc := (new.doc - 'addr') || '{"ha":1}'::jsonb;
  end if;
  -- the test bank is for the administrator only: a client must never get a "paid" order without money
  if (new.doc->>'st')::int = 10 and public.osh_pay_settings()->>'mode' = 'test' and not public.osh_is_admin() then
    new.doc := new.doc || '{"st":0}'::jsonb;
  end if;
  return new;
end $f$;
create trigger osh_orders_guard_ins before insert on public.osh_orders for each row execute function public.osh_t_orders_guard_ins();

create or replace function public.osh_t_orders_guard_upd() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare o int := (old.doc->>'st')::int; n int := (new.doc->>'st')::int; v text;
begin
  if n in (1, 2, 3) and coalesce(new.doc->>'addr', '') = '' and coalesce(new.doc->>'ha', '0') = '1' then
    select doc->>'addr' into v from public.osh_addr where id = new.id;
    if v is not null then new.doc := new.doc || jsonb_build_object('addr', v); end if;
  end if;
  if public.osh_sys() then return new; end if;
  -- work cannot be reported as done before its day has come
  if n = 3 and o is distinct from 3 and not public.osh_is_admin() and coalesce(new.doc->>'nos', '0') <> '1'
     and (new.doc->>'date')::date > (now() at time zone 'Asia/Dushanbe')::date then
    raise exception 'too_early' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_orders_guard_upd before update on public.osh_orders for each row execute function public.osh_t_orders_guard_upd();

-- 2. A verified specialist cannot turn into another person: the name is changed only by the administrator
create or replace function public.osh_t_chefs_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if not public.osh_sys() and not public.osh_is_admin() then
    new.doc := new.doc || jsonb_build_object('name', old.doc->'name'); end if;
  return new;
end $f$;
create trigger osh_chefs_guard before update on public.osh_chefs for each row execute function public.osh_t_chefs_guard();

-- 3. The e-mail in a profile is the confirmed one, not what the browser sends
create or replace function public.osh_t_accounts_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v text;
begin
  select lower(u.email) into v from auth.users u where u.id = new.uid and u.email_confirmed_at is not null;
  new.doc := case when coalesce(v, '') = '' then new.doc - 'email' else new.doc || jsonb_build_object('email', v) end;
  new.doc := new.doc || jsonb_build_object('name', public.osh_txt(new.doc->>'name', 60));
  if new.doc->>'name' = '' then raise exception 'bad_name' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_accounts_guard before insert or update on public.osh_accounts for each row execute function public.osh_t_accounts_guard();

-- 4. Text and file names: no invisible direction marks (they make "cod.exe" look like "exe.doc"); the extension is always the real one
create or replace function public.osh_txt(p text, n int) returns text
language sql immutable set search_path = '' as $f$
  select left(btrim(regexp_replace(coalesce(p, ''), '[<>"`[:cntrl:]\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]', '', 'g')), n) $f$;
create or replace function public.osh_t_filename() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare b text := regexp_replace(public.osh_txt(new.doc->>'name', 120), '([.][A-Za-z0-9]{1,8})+$', '');
begin
  new.doc := new.doc || jsonb_build_object('name', left(coalesce(nullif(translate(b, '/\:*?|', '______'), ''), 'file'), 100)
    || '.' || substring(new.doc->>'path' from '[.]([a-z]+)$'));
  return new;
end $f$;
create trigger osh_docs_name before insert on public.osh_docs for each row execute function public.osh_t_filename();
create trigger osh_files_name before insert on public.osh_files for each row execute function public.osh_t_filename();

-- 5. Photos: the whole value must be base64 (before, only its beginning was checked, so markup could follow)
create or replace function public.osh_t_dph_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if public.osh_sys() then return new; end if;
  if coalesce(new.doc->>'d', '') !~ '^data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$' then raise exception 'bad_photo' using errcode = 'P0001'; end if;
  new.doc := new.doc || jsonb_build_object('n', public.osh_txt(new.doc->>'n', 80));
  if new.doc->>'n' = '' then raise exception 'bad_photo' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_dph_guard before insert or update on public.osh_dph for each row execute function public.osh_t_dph_guard();
-- photos of specialists who are not verified (or are blocked) are not shown to others
drop policy osh_dph_sel on public.osh_dph;
create policy osh_dph_sel on public.osh_dph for select to authenticated using (
  cid = 'lib' or uid = (select auth.uid()) or (select public.osh_is_admin())
  or exists(select 1 from public.osh_chefs c where c.id = osh_dph.cid));

-- 6. Chat: only while the order is active; messages stay as evidence (only the administrator can delete one)
create or replace function public.osh_t_msgs_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if public.osh_sys() then return new; end if;
  if not exists(select 1 from public.osh_orders o where o.id = new.oid and (o.doc->>'st')::int in (0, 1, 2)) then
    raise exception 'chat_closed' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_msgs_guard before insert on public.osh_msgs for each row execute function public.osh_t_msgs_guard();
drop policy osh_msgs_del on public.osh_msgs;
create policy osh_msgs_del on public.osh_msgs for delete to authenticated using ((select public.osh_is_admin()));

-- 7. Storage: limits per person and in total, so nobody can fill the disk
create or replace function public.osh_file_ok(p_bucket text, p_name text, p_write boolean) returns boolean
language plpgsql stable security definer set search_path = '' as $f$
declare v_f text := split_part(p_name, '/', 1); v_id text; v_role text;
begin
  select id, role into v_id, v_role from public.osh_accounts where uid = auth.uid() and not ban;
  if v_id is null then return false; end if;
  if not p_write and public.osh_is_admin() then return true; end if;
  if p_write and ((select count(*) from storage.objects where bucket_id in ('osh-docs', 'osh-files')
                    and owner_id = auth.uid()::text and created_at > now() - interval '1 day') >= 20
     or (select coalesce(sum(coalesce((metadata->>'size')::bigint, 0)), 0) from storage.objects where bucket_id in ('osh-docs', 'osh-files')) > 800000000) then
    return false; end if;
  if p_bucket = 'osh-docs' then
    if v_f <> v_id or v_role <> 'chef' then return false; end if;
    return not p_write or (p_name ~ '^[^/]+/[a-f0-9-]{36}[.](jpg|png|webp|pdf)$'
      and (select count(*) from storage.objects where bucket_id = p_bucket and split_part(name, '/', 1) = v_f) < 12);
  elsif p_bucket = 'osh-files' then
    if not exists(select 1 from public.osh_orders o where o.id = v_f and (o.client_uid = auth.uid() or o.chef_uid = auth.uid())
                    and (o.doc->>'st')::int <> 10 and (not p_write or (o.doc->>'st')::int in (0, 1, 2))) then return false; end if;
    return not p_write or (p_name ~ '^[^/]+/[a-f0-9-]{36}[.](jpg|png|webp|pdf|docx)$'
      and (select count(*) from storage.objects where bucket_id = p_bucket and split_part(name, '/', 1) = v_f) < 20);
  end if;
  return false;
end $f$;

-- 8. Test payments: only the administrator sees and uses them
create or replace function public.osh_pay_config() returns jsonb
language plpgsql security definer set search_path = '' as $f$
declare s jsonb := public.osh_pay_settings(); m text := s->>'mode';
begin
  if auth.uid() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if m = 'test' and not public.osh_is_admin() then m := 'off'; end if;
  perform public.osh_pay_expire();
  return jsonb_build_object('mode', m, 'fee_pct', s->'fee_pct', 'hold_min', s->'hold_min',
    'providers', jsonb_build_object(
      'korti_milli', (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'korti_milli')::boolean, false)),
      'alif',        (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'alif')::boolean, false)),
      'dc',          (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'dc')::boolean, false))));
end $f$;
create or replace function public.osh_t_payments_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if new.mode = 'test' and not exists(select 1 from public.osh_accounts where uid = new.client_uid and adm and not ban) then
    raise exception 'pay_off' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_payments_guard before insert on public.osh_payments for each row execute function public.osh_t_payments_guard();

-- the "2 days before" refund rule counts days in Dushanbe, not in London
create or replace function public.osh_t_orders_refund() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_p public.osh_payments; v_due numeric; o int := (old.doc->>'st')::int; n int := (new.doc->>'st')::int;
begin
  if n in (8,9) and o not in (8,9) and coalesce(new.doc->>'paid', '0') = '1' then
    select * into v_p from public.osh_payments where order_id = new.id and status = 'paid' for update;
    if found then
      if n = 9 or o = 0 or public.osh_is_admin() or ((new.doc->>'date')::date - (now() at time zone 'Asia/Dushanbe')::date) >= 2 then
        v_due := v_p.amount; else v_due := 0; end if;
      if v_due > 0 then
        update public.osh_payments set status = 'refund_pending', refund_due = v_due, updated_at = now() where id = v_p.id;
        insert into public.osh_audit(actor, action, target, meta)
        values ('system', 'refund_due', new.id, jsonb_build_object('payment', v_p.id, 'amount', v_due));
      end if;
    end if;
  end if;
  return new;
end $f$;

-- 9. Push: our server may be asked to call only the real notification services of browsers
create or replace function public.osh_t_push_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if new.endpoint !~ '^https://(fcm[.]googleapis[.]com|android[.]googleapis[.]com|updates[.]push[.]services[.]mozilla[.]com|([a-z0-9-]+[.])*push[.]apple[.]com|([a-z0-9-]+[.])*notify[.]windows[.]com)/[^[:space:]]*$'
     or coalesce(new.p256dh, '') !~ '^[A-Za-z0-9_=+/-]{40,200}$' or coalesce(new.auth, '') !~ '^[A-Za-z0-9_=+/-]{10,60}$' then
    raise exception 'bad_endpoint' using errcode = 'P0001'; end if;
  return new;
end $f$;
create trigger osh_push_guard before insert or update of endpoint, p256dh, auth on public.osh_push_subs for each row execute function public.osh_t_push_guard();

-- 10. Deleting an account also removes the address and wishes from old orders
create or replace function public.osh_delete_account(p_id text default null) returns void
language plpgsql security definer set search_path = '' as $f$
declare v_me public.osh_accounts; v_t public.osh_accounts; v_target text;
begin
  select * into v_me from public.osh_accounts where uid = auth.uid();
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_target := coalesce(p_id, v_me.id);
  if v_target <> v_me.id and not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_t from public.osh_accounts where id = v_target;
  if not found then raise exception 'not_found' using errcode = 'P0001'; end if;
  perform public.osh_pay_expire();
  if exists(select 1 from public.osh_orders o
             where (o.client_id = v_target or o.chef_id = v_target) and ((o.doc->>'st')::int < 3 or (o.doc->>'st')::int = 10)) then
    raise exception 'active_orders' using errcode = 'P0001'; end if;
  perform set_config('osh.sys', '1', true);
  delete from public.osh_dph where cid = v_target;
  delete from public.osh_docs where cid = v_target;
  delete from public.osh_files where uid = v_t.uid;
  delete from public.osh_msgs where from_id = v_target;
  delete from public.osh_addr where client_uid = v_t.uid;
  update public.osh_orders set client_id = '', client_uid = null,
         doc = (doc - 'addr' - 'note' - 'ha') || jsonb_build_object('cname', 'Удалённый пользователь', 'cphone', '')
   where client_id = v_target;
  update public.osh_orders set chef_id = '', chef_uid = null,
         doc = doc || jsonb_build_object('cname2', 'Удалённый специалист')
   where chef_id = v_target;
  delete from public.osh_chefs where id = v_target;
  delete from public.osh_accounts where id = v_target;
  delete from auth.users where id = v_t.uid;
  perform set_config('osh.sys', '0', true);
end $f$;

-- 11. Rights: helpers are not callable from outside, and everything created later is closed until it is opened on purpose
revoke execute on function public.osh_t_orders_guard_ins(), public.osh_t_orders_guard_upd(), public.osh_t_chefs_guard(), public.osh_t_accounts_guard(),
  public.osh_t_filename(), public.osh_t_dph_guard(), public.osh_t_msgs_guard(), public.osh_t_payments_guard(), public.osh_t_push_guard(),
  public.osh_sys(), public.osh_norm_gmail(text) from public, anon, authenticated;
alter default privileges in schema public revoke all on tables from anon, authenticated;
alter default privileges in schema public revoke all on sequences from anon, authenticated;
alter default privileges in schema public revoke execute on functions from anon, authenticated;
alter default privileges revoke execute on functions from public;
alter publication supabase_realtime add table public.osh_addr;
