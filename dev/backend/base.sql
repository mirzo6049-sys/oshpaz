
-- ==== 20261206142930 oshpaz_schema_v1
create table public.osh_accounts(
  id text primary key check (id ~ '^(992[0-9]{9}|g_[a-z0-9_-]{6,30})$'),
  uid uuid not null unique references auth.users(id) on delete cascade,
  role text not null check (role in ('client','chef')),
  ban boolean not null default false,
  adm boolean not null default false,
  doc jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
create table public.osh_chefs(
  id text primary key references public.osh_accounts(id) on delete cascade,
  uid uuid not null references auth.users(id) on delete cascade,
  doc jsonb not null,
  created_at timestamptz not null default now()
);
create table public.osh_orders(
  id text primary key check (id ~ '^[A-Za-z0-9_-]{4,40}$'),
  chef_id text not null,
  chef_uid uuid,
  client_id text not null,
  client_uid uuid,
  doc jsonb not null,
  created_at timestamptz not null default now()
);
create index osh_orders_chef on public.osh_orders(chef_uid);
create index osh_orders_client on public.osh_orders(client_uid);
create table public.osh_busy(
  order_id text primary key,
  chef_id text not null,
  d1 text not null,
  d2 text not null,
  s int not null,
  e int not null
);
create index osh_busy_chef on public.osh_busy(chef_id);
create table public.osh_msgs(
  id text primary key check (id ~ '^[A-Za-z0-9_-]{4,40}$'),
  oid text not null,
  from_id text not null,
  uid uuid not null,
  doc jsonb not null,
  created_at timestamptz not null default now()
);
create index osh_msgs_oid on public.osh_msgs(oid);
create table public.osh_dph(
  id text primary key check (id ~ '^[A-Za-z0-9_-]{2,60}$'),
  cid text not null,
  uid uuid not null,
  doc jsonb not null,
  created_at timestamptz not null default now()
);
create index osh_dph_cid on public.osh_dph(cid);

alter table public.osh_accounts enable row level security;
alter table public.osh_chefs enable row level security;
alter table public.osh_orders enable row level security;
alter table public.osh_busy enable row level security;
alter table public.osh_msgs enable row level security;
alter table public.osh_dph enable row level security;

create or replace function public.osh_my_id() returns text
language plpgsql stable security definer set search_path = '' as $$
declare v_phone text; v_mail text; v_loc text; v_dom text;
begin
  if auth.uid() is null then return null; end if;
  select regexp_replace(u.phone, '^\+', '') into v_phone
    from auth.users u where u.id = auth.uid() and u.phone_confirmed_at is not null;
  if v_phone ~ '^992[0-9]{9}$' then return v_phone; end if;
  select lower(u.email) into v_mail
    from auth.users u where u.id = auth.uid() and u.email_confirmed_at is not null;
  if v_mail is null then return null; end if;
  v_dom := split_part(v_mail, '@', 2);
  v_loc := replace(split_part(split_part(v_mail, '@', 1), '+', 1), '.', '');
  if v_dom not in ('gmail.com', 'googlemail.com') or v_loc !~ '^[a-z0-9_-]{6,30}$' then return null; end if;
  return 'g_' || v_loc;
end $$;

create or replace function public.osh_role() returns text
language sql stable security definer set search_path = '' as $$
  select a.role from public.osh_accounts a where a.uid = auth.uid() and not a.ban
$$;

create or replace function public.osh_is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists(select 1 from public.osh_accounts a where a.uid = auth.uid() and a.adm and not a.ban)
$$;

create or replace function public.osh_can_order(p_oid text) returns boolean
language sql stable security definer set search_path = '' as $$
  select public.osh_is_admin() or exists(
    select 1 from public.osh_orders o
     where o.id = p_oid and (o.client_uid = auth.uid() or o.chef_uid = auth.uid()))
$$;

create or replace function public.osh_sys() returns boolean
language sql stable set search_path = '' as $$ select coalesce(current_setting('osh.sys', true), '') = '1' $$;

create or replace function public.osh_t_accounts() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_doc jsonb;
begin
  v_doc := coalesce((select jsonb_object_agg(k, v) from jsonb_each(new.doc) e(k, v)
                      where k in ('name', 'tel', 'email', 'favs')), '{}'::jsonb);
  if length(btrim(coalesce(v_doc->>'name', ''))) not between 1 and 60 then
    raise exception 'bad_name' using errcode = 'P0001'; end if;
  if coalesce(v_doc->>'tel', '') !~ '^992[0-9]{9}$' then
    raise exception 'bad_tel' using errcode = 'P0001'; end if;
  if coalesce(v_doc->>'email', '') <> '' and length(v_doc->>'email') > 120 then
    raise exception 'bad_email' using errcode = 'P0001'; end if;
  if length(v_doc::text) > 20000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  v_doc := jsonb_set(v_doc, '{name}', to_jsonb(btrim(v_doc->>'name')));
  new.doc := v_doc || jsonb_build_object('phone', new.id, 'role', new.role, 'ban', new.ban, 'adm', new.adm);
  return new;
end $$;
create trigger osh_accounts_biu before insert or update on public.osh_accounts
  for each row execute function public.osh_t_accounts();

create or replace function public.osh_register(p_role text, p_doc jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_id text := public.osh_my_id(); v_row public.osh_accounts;
begin
  if auth.uid() is null or v_id is null then raise exception 'not_verified' using errcode = 'P0001'; end if;
  if p_role not in ('client', 'chef') then raise exception 'bad_role' using errcode = 'P0001'; end if;
  if exists(select 1 from public.osh_accounts where id = v_id or uid = auth.uid()) then
    raise exception 'exists' using errcode = 'P0001'; end if;
  insert into public.osh_accounts(id, uid, role, doc) values (v_id, auth.uid(), p_role, coalesce(p_doc, '{}'::jsonb))
    returning * into v_row;
  return v_row.doc;
end $$;

create or replace function public.osh_admin_account(p_id text, p_ban boolean default null, p_adm boolean default null) returns void
language plpgsql security definer set search_path = '' as $$
declare v_me public.osh_accounts;
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_me from public.osh_accounts where uid = auth.uid();
  if v_me.id = p_id then raise exception 'self' using errcode = 'P0001'; end if;
  if not exists(select 1 from public.osh_accounts where id = p_id) then raise exception 'not_found' using errcode = 'P0001'; end if;
  update public.osh_accounts set ban = coalesce(p_ban, ban), adm = coalesce(p_adm, adm) where id = p_id;
  if p_ban is not null then
    update public.osh_chefs set doc = doc || jsonb_build_object('ban', p_ban) where id = p_id;
  end if;
end $$;

create or replace function public.osh_delete_account(p_id text default null) returns void
language plpgsql security definer set search_path = '' as $$
declare v_me public.osh_accounts; v_t public.osh_accounts; v_target text;
begin
  select * into v_me from public.osh_accounts where uid = auth.uid();
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_target := coalesce(p_id, v_me.id);
  if v_target <> v_me.id and not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_t from public.osh_accounts where id = v_target;
  if not found then raise exception 'not_found' using errcode = 'P0001'; end if;
  if exists(select 1 from public.osh_orders o
             where (o.client_id = v_target or o.chef_id = v_target) and (o.doc->>'st')::int < 3) then
    raise exception 'active_orders' using errcode = 'P0001'; end if;
  perform set_config('osh.sys', '1', true);
  delete from public.osh_dph where cid = v_target;
  delete from public.osh_msgs where from_id = v_target;
  update public.osh_orders set client_id = '', client_uid = null,
         doc = doc || jsonb_build_object('cname', 'Удалённый пользователь', 'cphone', '')
   where client_id = v_target;
  update public.osh_orders set chef_id = '', chef_uid = null,
         doc = doc || jsonb_build_object('cname2', 'Удалённый повар')
   where chef_id = v_target;
  delete from public.osh_chefs where id = v_target;
  delete from public.osh_accounts where id = v_target;
  delete from auth.users where id = v_t.uid;
  perform set_config('osh.sys', '0', true);
end $$;

create or replace function public.osh_t_chefs() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_acc public.osh_accounts; v_ver jsonb; v_ban jsonb;
begin
  if public.osh_sys() then return new; end if;
  if tg_op = 'INSERT' then
    select * into v_acc from public.osh_accounts where uid = auth.uid() and not ban;
    if not found or v_acc.role <> 'chef' then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := v_acc.id; new.uid := v_acc.uid;
    v_ver := 'false'::jsonb; v_ban := 'false'::jsonb;
  else
    new.id := old.id; new.uid := old.uid;
    select * into v_acc from public.osh_accounts where id = new.id;
    if public.osh_is_admin() then
      v_ver := coalesce(new.doc->'ver', old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(new.doc->'ban', old.doc->'ban', 'false'::jsonb);
    else
      v_ver := coalesce(old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(old.doc->'ban', 'false'::jsonb);
    end if;
  end if;
  if length(new.doc::text) > 200000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  new.doc := new.doc || jsonb_build_object('id', new.id, 'phone', v_acc.doc->>'tel', 'ver', v_ver, 'ban', v_ban);
  return new;
end $$;
create trigger osh_chefs_biu before insert or update on public.osh_chefs
  for each row execute function public.osh_t_chefs();

create or replace function public.osh_t_orders_ins() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_a public.osh_accounts; v_c public.osh_chefs; d jsonb := new.doc;
  v_days int; v_hrs int; v_ppl int; v_s int; v_e int; v_d1 text; v_d2 text;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found or v_a.role <> 'client' then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_c from public.osh_chefs where id = d->>'cid';
  if not found or coalesce((v_c.doc->>'ver')::boolean, false) is not true
     or coalesce((v_c.doc->>'ban')::boolean, false) then
    raise exception 'chef_unavailable' using errcode = 'P0001'; end if;
  v_days := (d->>'days')::int; v_hrs := (d->>'hrs')::int; v_ppl := (d->>'ppl')::int;
  if v_days not between 1 and 30 or v_hrs not between 1 and 16 or v_ppl < 1 or v_ppl > coalesce((v_c.doc->>'max')::int, 50) then
    raise exception 'bad_params' using errcode = 'P0001'; end if;
  if coalesce(d->>'time', '') !~ '^([01]?[0-9]|2[0-3]):[0-5][0-9]$' or coalesce(d->>'date', '') !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' then
    raise exception 'bad_time' using errcode = 'P0001'; end if;
  v_d1 := d->>'date'; v_d2 := ((v_d1::date) + (v_days - 1))::text;
  if v_d1::date < current_date - 1 then raise exception 'past' using errcode = 'P0001'; end if;
  v_s := split_part(d->>'time', ':', 1)::int; v_e := v_s + v_hrs;
  if exists(select 1 from public.osh_busy b
             where b.chef_id = v_c.id and b.d1 <= v_d2 and v_d1 <= b.d2 and b.s < v_e and v_s < b.e) then
    raise exception 'busy' using errcode = 'P0001'; end if;
  if length(d::text) > 8000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  new.chef_id := v_c.id; new.chef_uid := v_c.uid; new.client_id := v_a.id; new.client_uid := v_a.uid;
  new.doc := (d - 'rv' - 'rtxt' - 'rvhide') || jsonb_build_object('id', new.id, 'cid', v_c.id, 'cphone', v_a.id,
      'cname', v_a.doc->>'name', 'cname2', v_c.doc->>'name', 'st', 0,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint);
  return new;
end $$;
create trigger osh_orders_bi before insert on public.osh_orders
  for each row execute function public.osh_t_orders_ins();

create or replace function public.osh_t_orders_upd() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_chef boolean; v_cli boolean; v_adm boolean; o int; n int;
  keys text[] := array['st', 'rv', 'rtxt', 'rvhide'];
begin
  if public.osh_sys() then return new; end if;
  if public.osh_role() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_adm := public.osh_is_admin();
  v_chef := auth.uid() = old.chef_uid; v_cli := auth.uid() = old.client_uid;
  new.id := old.id; new.chef_id := old.chef_id; new.chef_uid := old.chef_uid;
  new.client_id := old.client_id; new.client_uid := old.client_uid;
  new.doc := new.doc || jsonb_build_object('id', old.doc->'id', 'ts', old.doc->'ts', 'cname', old.doc->'cname',
      'cname2', old.doc->'cname2', 'cphone', old.doc->'cphone', 'cid', old.doc->'cid');
  if length(new.doc::text) > 8000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  if not v_adm then
    if (new.doc - keys) is distinct from (old.doc - keys) then
      raise exception 'immutable' using errcode = 'P0001'; end if;
    if new.doc->'rvhide' is distinct from old.doc->'rvhide' then
      raise exception 'forbidden' using errcode = 'P0001'; end if;
    o := (old.doc->>'st')::int; n := (new.doc->>'st')::int;
    if n is distinct from o then
      if not ((v_chef and (o, n) in ((0,1),(0,9),(1,3),(1,9),(2,3),(2,9)))
           or (v_cli and (o, n) in ((0,8),(1,2),(1,8),(2,8)))) then
        raise exception 'bad_transition' using errcode = 'P0001'; end if;
    end if;
    if new.doc->'rv' is distinct from old.doc->'rv' or new.doc->'rtxt' is distinct from old.doc->'rtxt' then
      if not (v_cli and o = 3 and old.doc->'rv' is null
              and (new.doc->>'rv')::int between 1 and 5 and length(coalesce(new.doc->>'rtxt', '')) <= 300) then
        raise exception 'bad_review' using errcode = 'P0001'; end if;
    end if;
  end if;
  return new;
end $$;
create trigger osh_orders_bu before update on public.osh_orders
  for each row execute function public.osh_t_orders_upd();

create or replace function public.osh_t_orders_busy() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_s int; v_hrs int; v_days int;
begin
  if tg_op = 'DELETE' then delete from public.osh_busy where order_id = old.id; return old; end if;
  if (new.doc->>'st')::int < 3 and new.chef_id <> '' then
    v_s := split_part(new.doc->>'time', ':', 1)::int; v_hrs := (new.doc->>'hrs')::int; v_days := (new.doc->>'days')::int;
    insert into public.osh_busy(order_id, chef_id, d1, d2, s, e)
    values (new.id, new.chef_id, new.doc->>'date', ((new.doc->>'date')::date + (v_days - 1))::text, v_s, v_s + v_hrs)
    on conflict (order_id) do update set chef_id = excluded.chef_id, d1 = excluded.d1, d2 = excluded.d2, s = excluded.s, e = excluded.e;
  else
    delete from public.osh_busy where order_id = new.id;
  end if;
  return new;
end $$;
create trigger osh_orders_busy after insert or update or delete on public.osh_orders
  for each row execute function public.osh_t_orders_busy();

create or replace function public.osh_t_msgs() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_a public.osh_accounts; v_t text;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  new.oid := new.doc->>'oid';
  if not exists(select 1 from public.osh_orders o
                 where o.id = new.oid and (o.client_uid = v_a.uid or o.chef_uid = v_a.uid)) then
    raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_t := left(btrim(coalesce(new.doc->>'t', '')), 300);
  if v_t = '' then raise exception 'empty' using errcode = 'P0001'; end if;
  new.from_id := v_a.id; new.uid := v_a.uid;
  new.doc := jsonb_build_object('id', new.id, 'oid', new.oid, 'from', v_a.id, 't', v_t,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint);
  return new;
end $$;
create trigger osh_msgs_bi before insert on public.osh_msgs
  for each row execute function public.osh_t_msgs();

create or replace function public.osh_t_dph() returns trigger
language plpgsql security definer set search_path = '' as $$
declare v_a public.osh_accounts; v_cid text; v_adm boolean;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_adm := public.osh_is_admin();
  if tg_op = 'UPDATE' then
    if not (old.uid = auth.uid() or v_adm) then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := old.id; new.cid := old.cid; new.uid := old.uid; v_cid := old.cid;
  else
    v_cid := new.doc->>'cid';
    if v_cid = 'lib' then
      if not v_adm then raise exception 'forbidden' using errcode = 'P0001'; end if;
    elsif not (v_cid = v_a.id and v_a.role = 'chef') then
      raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.cid := v_cid; new.uid := v_a.uid;
  end if;
  if length(coalesce(new.doc->>'n', '')) not between 1 and 80
     or coalesce(new.doc->>'d', '') !~ '^data:image/(jpeg|png|webp);base64,'
     or length(new.doc->>'d') > 250000 then
    raise exception 'bad_photo' using errcode = 'P0001'; end if;
  new.doc := jsonb_build_object('id', new.id, 'cid', new.cid, 'n', new.doc->>'n', 'd', new.doc->>'d');
  return new;
end $$;
create trigger osh_dph_biu before insert or update on public.osh_dph
  for each row execute function public.osh_t_dph();

create policy osh_accounts_sel on public.osh_accounts for select to authenticated
  using (uid = (select auth.uid()) or (select public.osh_is_admin()));
create policy osh_accounts_upd on public.osh_accounts for update to authenticated
  using (uid = (select auth.uid()) and (select public.osh_role()) is not null)
  with check (uid = (select auth.uid()));

create policy osh_chefs_sel on public.osh_chefs for select to authenticated using (true);
create policy osh_chefs_ins on public.osh_chefs for insert to authenticated
  with check ((select public.osh_role()) = 'chef');
create policy osh_chefs_upd on public.osh_chefs for update to authenticated
  using ((uid = (select auth.uid()) and (select public.osh_role()) is not null) or (select public.osh_is_admin()))
  with check ((uid = (select auth.uid()) and (select public.osh_role()) is not null) or (select public.osh_is_admin()));

create policy osh_orders_sel on public.osh_orders for select to authenticated
  using (client_uid = (select auth.uid()) or chef_uid = (select auth.uid()) or (select public.osh_is_admin()));
create policy osh_orders_ins on public.osh_orders for insert to authenticated
  with check ((select public.osh_role()) = 'client');
create policy osh_orders_upd on public.osh_orders for update to authenticated
  using (client_uid = (select auth.uid()) or chef_uid = (select auth.uid()) or (select public.osh_is_admin()))
  with check (true);

create policy osh_busy_sel on public.osh_busy for select to authenticated using (true);

create policy osh_msgs_sel on public.osh_msgs for select to authenticated using (public.osh_can_order(oid));
create policy osh_msgs_ins on public.osh_msgs for insert to authenticated
  with check ((select public.osh_role()) is not null);
create policy osh_msgs_del on public.osh_msgs for delete to authenticated
  using (uid = (select auth.uid()) or (select public.osh_is_admin()));

create policy osh_dph_sel on public.osh_dph for select to authenticated using (true);
create policy osh_dph_ins on public.osh_dph for insert to authenticated
  with check ((select public.osh_role()) is not null);
create policy osh_dph_upd on public.osh_dph for update to authenticated
  using (uid = (select auth.uid()) or (select public.osh_is_admin())) with check (true);
create policy osh_dph_del on public.osh_dph for delete to authenticated
  using (uid = (select auth.uid()) or (select public.osh_is_admin()));

revoke all on public.osh_accounts, public.osh_chefs, public.osh_orders, public.osh_busy, public.osh_msgs, public.osh_dph from public, anon, authenticated;
grant select on public.osh_accounts, public.osh_chefs, public.osh_orders, public.osh_busy, public.osh_msgs, public.osh_dph to authenticated;
grant update (doc) on public.osh_accounts to authenticated;
grant insert (id, doc), update (doc) on public.osh_chefs to authenticated;
grant insert (id, doc), update (doc) on public.osh_orders to authenticated;
grant insert (id, doc), delete on public.osh_msgs to authenticated;
grant insert (id, doc), update (doc), delete on public.osh_dph to authenticated;

revoke all on function public.osh_my_id(), public.osh_role(), public.osh_is_admin(), public.osh_can_order(text), public.osh_sys(),
  public.osh_register(text, jsonb), public.osh_admin_account(text, boolean, boolean), public.osh_delete_account(text),
  public.osh_t_accounts(), public.osh_t_chefs(), public.osh_t_orders_ins(), public.osh_t_orders_upd(), public.osh_t_orders_busy(),
  public.osh_t_msgs(), public.osh_t_dph() from public, anon, authenticated;
grant execute on function public.osh_my_id(), public.osh_role(), public.osh_is_admin(), public.osh_can_order(text), public.osh_sys(),
  public.osh_register(text, jsonb), public.osh_admin_account(text, boolean, boolean), public.osh_delete_account(text) to authenticated;

alter publication supabase_realtime add table public.osh_accounts, public.osh_chefs, public.osh_orders, public.osh_busy, public.osh_msgs, public.osh_dph;;

-- ==== 20261206155117 telegram_gateway_sms_hook
create extension if not exists pg_net;

create or replace function public.osh_send_sms(event jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public, vault, net
as $$
declare
  tok text;
  ph  text := coalesce(event->'user'->>'phone','');
  otp text := coalesce(event->'sms'->>'otp','');
begin
  if ph !~ '^\+?992[0-9]{9}$' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 400, 'message', 'Only Tajikistan numbers (+992) are supported'));
  end if;
  if otp !~ '^[0-9]{4,8}$' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 400, 'message', 'Bad code'));
  end if;
  select decrypted_secret into tok from vault.decrypted_secrets where name = 'telegram_gateway_token' limit 1;
  if tok is null or tok = '' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 503, 'message', 'Telegram Gateway is not configured'));
  end if;
  perform net.http_post(
    url := 'https://gatewayapi.telegram.org/sendVerificationMessage',
    headers := jsonb_build_object('Content-Type', 'application/json', 'Authorization', 'Bearer ' || tok),
    body := jsonb_build_object('phone_number', '+' || ltrim(ph, '+'), 'code', otp, 'ttl', 300),
    timeout_milliseconds := 3000
  );
  return '{}'::jsonb;
end
$$;

revoke all on function public.osh_send_sms(jsonb) from public, anon, authenticated;
grant execute on function public.osh_send_sms(jsonb) to supabase_auth_admin;;

-- ==== 20261206160827 move_pg_net_to_extensions_schema
drop extension if exists pg_net;
create extension pg_net with schema extensions;;

-- ==== 20261206180833 security_hardening_part1_guard_audit_indexes
create index if not exists osh_chefs_uid_idx on public.osh_chefs(uid);
create index if not exists osh_msgs_uid_ct_idx on public.osh_msgs(uid, created_at);
create index if not exists osh_msgs_oid_idx on public.osh_msgs(oid);
create index if not exists osh_orders_clientuid_ct_idx on public.osh_orders(client_uid, created_at);
create index if not exists osh_dph_uid_ct_idx on public.osh_dph(uid, created_at);

create table if not exists public.osh_audit(
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  actor text, action text not null, target text, meta jsonb);
alter table public.osh_audit enable row level security;
revoke all on public.osh_audit from anon, authenticated;

create table if not exists public.osh_sms_log(
  id bigint generated always as identity primary key,
  phone text not null, at timestamptz not null default now());
create index if not exists osh_sms_log_phone_at on public.osh_sms_log(phone, at);
alter table public.osh_sms_log enable row level security;
revoke all on public.osh_sms_log from anon, authenticated;

create or replace function public.osh_auth_guard() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  new.encrypted_password := '';
  if coalesce(new.email, '') <> '' and lower(new.email) !~ '^[^@]+@(gmail|googlemail)\.com$' then
    raise exception 'only_gmail' using errcode = 'P0001'; end if;
  if coalesce(new.phone, '') <> '' and new.phone !~ '^\+?992[0-9]{9}$' then
    raise exception 'only_tj_phone' using errcode = 'P0001'; end if;
  return new;
end $$;
revoke all on function public.osh_auth_guard() from public, anon, authenticated;
create or replace trigger osh_auth_guard before insert or update on auth.users
  for each row execute function public.osh_auth_guard();;

-- ==== 20261206180915 security_hardening_part2_rate_limits_server_pricing_audit
-- chat: per-user burst/day limits + per-order cap
create or replace function public.osh_t_msgs() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_a public.osh_accounts; v_t text;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  new.oid := new.doc->>'oid';
  if not exists(select 1 from public.osh_orders o
                 where o.id = new.oid and (o.client_uid = v_a.uid or o.chef_uid = v_a.uid)) then
    raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_t := left(btrim(coalesce(new.doc->>'t', '')), 300);
  if v_t = '' then raise exception 'empty' using errcode = 'P0001'; end if;
  if (select count(*) from public.osh_msgs where uid = v_a.uid and created_at > now() - interval '1 minute') >= 12
     or (select count(*) from public.osh_msgs where uid = v_a.uid and created_at > now() - interval '1 day') >= 500
     or (select count(*) from public.osh_msgs where oid = new.oid) >= 1000 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  new.from_id := v_a.id; new.uid := v_a.uid;
  new.doc := jsonb_build_object('id', new.id, 'oid', new.oid, 'from', v_a.id, 't', v_t,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint);
  return new;
end $f$;

-- orders: whitelist fields, server-side price calculation, rate limits
create or replace function public.osh_t_orders_ins() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_a public.osh_accounts; v_c public.osh_chefs; d jsonb := new.doc;
  v_days int; v_hrs int; v_ppl int; v_s int; v_e int; v_d1 text; v_d2 text;
  v_rate numeric; v_gr int; v_work numeric; v_groc numeric; v_dishes jsonb;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found or v_a.role <> 'client' then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_c from public.osh_chefs where id = d->>'cid';
  if not found or coalesce((v_c.doc->>'ver')::boolean, false) is not true
     or coalesce((v_c.doc->>'ban')::boolean, false) then
    raise exception 'chef_unavailable' using errcode = 'P0001'; end if;
  v_days := (d->>'days')::int; v_hrs := (d->>'hrs')::int; v_ppl := (d->>'ppl')::int;
  if v_days not between 1 and 30 or v_hrs not between 1 and 16 or v_ppl < 1 or v_ppl > coalesce((v_c.doc->>'max')::int, 50) then
    raise exception 'bad_params' using errcode = 'P0001'; end if;
  if coalesce(d->>'time', '') !~ '^([01]?[0-9]|2[0-3]):[0-5][0-9]$' or coalesce(d->>'date', '') !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' then
    raise exception 'bad_time' using errcode = 'P0001'; end if;
  v_d1 := d->>'date'; v_d2 := ((v_d1::date) + (v_days - 1))::text;
  if v_d1::date < current_date - 1 then raise exception 'past' using errcode = 'P0001'; end if;
  v_s := split_part(d->>'time', ':', 1)::int; v_e := v_s + v_hrs;
  if exists(select 1 from public.osh_busy b
             where b.chef_id = v_c.id and b.d1 <= v_d2 and v_d1 <= b.d2 and b.s < v_e and v_s < b.e) then
    raise exception 'busy' using errcode = 'P0001'; end if;
  if length(d::text) > 8000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  if (select count(*) from public.osh_orders where client_uid = v_a.uid and created_at > now() - interval '1 hour') >= 10
     or (select count(*) from public.osh_orders where client_uid = v_a.uid and (doc->>'st')::int < 3) >= 30 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  -- prices are computed on the server, never trusted from the client
  v_rate := (v_c.doc->>'rate')::numeric;
  if v_rate is null or v_rate < 0 then raise exception 'bad_params' using errcode = 'P0001'; end if;
  v_gr := case when d->>'gr' in ('1', 'true') then 1 else 0 end;
  v_work := v_rate * v_hrs * v_days;
  v_groc := case when v_gr = 1 then v_ppl * 45 * v_days else 0 end;
  v_dishes := case when jsonb_typeof(d->'dishes') = 'array'
    then (select coalesce(jsonb_agg(to_jsonb(left(x, 80))), '[]'::jsonb)
            from (select x from jsonb_array_elements_text(d->'dishes') x limit 30) q)
    else '[]'::jsonb end;
  new.chef_id := v_c.id; new.chef_uid := v_c.uid; new.client_id := v_a.id; new.client_uid := v_a.uid;
  new.doc := jsonb_build_object('id', new.id, 'cid', v_c.id, 'cphone', v_a.id,
      'cname', v_a.doc->>'name', 'cname2', v_c.doc->>'name', 'st', 0,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint,
      'days', v_days, 'ppl', v_ppl, 'hrs', v_hrs, 'date', v_d1, 'time', d->>'time',
      'di', left(coalesce(d->>'di', ''), 60), 'addr', left(coalesce(d->>'addr', ''), 160),
      'note', left(coalesce(d->>'note', ''), 300), 'dishes', v_dishes,
      'gr', v_gr, 'work', v_work, 'groc', v_groc);
  return new;
end $f$;

-- dish photos: hourly and per-chef caps
create or replace function public.osh_t_dph() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_a public.osh_accounts; v_cid text; v_adm boolean;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_adm := public.osh_is_admin();
  if tg_op = 'UPDATE' then
    if not (old.uid = auth.uid() or v_adm) then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := old.id; new.cid := old.cid; new.uid := old.uid; v_cid := old.cid;
  else
    v_cid := new.doc->>'cid';
    if v_cid = 'lib' then
      if not v_adm then raise exception 'forbidden' using errcode = 'P0001'; end if;
    elsif not (v_cid = v_a.id and v_a.role = 'chef') then
      raise exception 'forbidden' using errcode = 'P0001'; end if;
    if v_cid <> 'lib' and (
         (select count(*) from public.osh_dph where uid = v_a.uid and created_at > now() - interval '1 hour') >= 40
         or (select count(*) from public.osh_dph where cid = v_cid) >= 60) then
      raise exception 'rate_limit' using errcode = 'P0001'; end if;
    new.cid := v_cid; new.uid := v_a.uid;
  end if;
  if length(coalesce(new.doc->>'n', '')) not between 1 and 80
     or coalesce(new.doc->>'d', '') !~ '^data:image/(jpeg|png|webp);base64,'
     or length(new.doc->>'d') > 250000 then
    raise exception 'bad_photo' using errcode = 'P0001'; end if;
  new.doc := jsonb_build_object('id', new.id, 'cid', new.cid, 'n', new.doc->>'n', 'd', new.doc->>'d');
  return new;
end $f$;

-- chefs: audit admin verification / ban decisions
create or replace function public.osh_t_chefs() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_acc public.osh_accounts; v_ver jsonb; v_ban jsonb;
begin
  if public.osh_sys() then return new; end if;
  if tg_op = 'INSERT' then
    select * into v_acc from public.osh_accounts where uid = auth.uid() and not ban;
    if not found or v_acc.role <> 'chef' then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := v_acc.id; new.uid := v_acc.uid;
    v_ver := 'false'::jsonb; v_ban := 'false'::jsonb;
  else
    new.id := old.id; new.uid := old.uid;
    select * into v_acc from public.osh_accounts where id = new.id;
    if public.osh_is_admin() then
      v_ver := coalesce(new.doc->'ver', old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(new.doc->'ban', old.doc->'ban', 'false'::jsonb);
      if v_ver is distinct from old.doc->'ver' or v_ban is distinct from old.doc->'ban' then
        insert into public.osh_audit(actor, action, target, meta)
        values ((select a.id from public.osh_accounts a where a.uid = auth.uid()), 'chef_review', old.id,
                jsonb_build_object('ver', v_ver, 'ban', v_ban));
      end if;
    else
      v_ver := coalesce(old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(old.doc->'ban', 'false'::jsonb);
    end if;
  end if;
  if length(new.doc::text) > 200000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  new.doc := new.doc || jsonb_build_object('id', new.id, 'phone', v_acc.doc->>'tel', 'ver', v_ver, 'ban', v_ban);
  return new;
end $f$;

-- admin account actions: audited
create or replace function public.osh_admin_account(p_id text, p_ban boolean default null, p_adm boolean default null)
returns void language plpgsql security definer set search_path = '' as $f$
declare v_me public.osh_accounts;
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_me from public.osh_accounts where uid = auth.uid();
  if v_me.id = p_id then raise exception 'self' using errcode = 'P0001'; end if;
  if not exists(select 1 from public.osh_accounts where id = p_id) then raise exception 'not_found' using errcode = 'P0001'; end if;
  update public.osh_accounts set ban = coalesce(p_ban, ban), adm = coalesce(p_adm, adm) where id = p_id;
  if p_ban is not null then
    update public.osh_chefs set doc = doc || jsonb_build_object('ban', p_ban) where id = p_id;
  end if;
  insert into public.osh_audit(actor, action, target, meta)
  values (v_me.id, 'admin_account', p_id, jsonb_build_object('ban', p_ban, 'adm', p_adm));
end $f$;

-- Telegram/SMS code throttle: per-number and global daily cap (protects the Gateway balance)
create or replace function public.osh_send_sms(event jsonb) returns jsonb
language plpgsql security definer set search_path = 'public', 'vault', 'net' as $f$
declare
  tok text;
  ph  text := coalesce(event->'user'->>'phone', '');
  otp text := coalesce(event->'sms'->>'otp', '');
begin
  if ph !~ '^\+?992[0-9]{9}$' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 400, 'message', 'Only Tajikistan numbers (+992) are supported'));
  end if;
  if otp !~ '^[0-9]{4,8}$' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 400, 'message', 'Bad code'));
  end if;
  delete from public.osh_sms_log where at < now() - interval '2 days';
  if (select count(*) from public.osh_sms_log where phone = ltrim(ph, '+') and at > now() - interval '1 hour') >= 5
     or (select count(*) from public.osh_sms_log where at > now() - interval '1 day') >= 500 then
    return jsonb_build_object('error', jsonb_build_object('http_code', 429, 'message', 'rate limit: too many codes, try later'));
  end if;
  select decrypted_secret into tok from vault.decrypted_secrets where name = 'telegram_gateway_token' limit 1;
  if tok is null or tok = '' then
    return jsonb_build_object('error', jsonb_build_object('http_code', 503, 'message', 'Telegram Gateway is not configured'));
  end if;
  insert into public.osh_sms_log(phone) values (ltrim(ph, '+'));
  perform net.http_post(
    url := 'https://gatewayapi.telegram.org/sendVerificationMessage',
    headers := jsonb_build_object('Content-Type', 'application/json', 'Authorization', 'Bearer ' || tok),
    body := jsonb_build_object('phone_number', '+' || ltrim(ph, '+'), 'code', otp, 'ttl', 300),
    timeout_milliseconds := 3000);
  return '{}'::jsonb;
end $f$;;

-- ==== 20261206193658 payments_core_tables_and_functions
create table public.osh_settings(
  key text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now());
alter table public.osh_settings enable row level security;
revoke all on public.osh_settings from anon, authenticated;
insert into public.osh_settings(key, value) values ('payments', jsonb_build_object(
  'mode','off','fee_pct',12,'hold_min',30,
  'providers', jsonb_build_object('korti_milli',false,'alif',false,'dc',false)));

create table public.osh_pay_secrets(name text primary key, value text not null);
alter table public.osh_pay_secrets enable row level security;
revoke all on public.osh_pay_secrets from anon, authenticated;
insert into public.osh_pay_secrets(name, value)
values ('sandbox_hmac', encode(sha256((gen_random_uuid()::text || gen_random_uuid()::text)::bytea), 'hex'));

create table public.osh_payments(
  id uuid primary key default gen_random_uuid(),
  order_id text not null references public.osh_orders(id) on delete restrict,
  client_uid uuid not null,
  chef_id text not null,
  provider text not null check (provider in ('korti_milli','alif','dc')),
  gate text not null,
  mode text not null check (mode in ('test','live')),
  merchant_ref text not null unique,
  provider_txn text,
  amount numeric(12,2) not null check (amount > 0),
  currency text not null default 'TJS' check (currency = 'TJS'),
  status text not null default 'created'
    check (status in ('created','pending','paid','failed','cancelled','refund_pending','refunded')),
  fail_reason text,
  fee_pct numeric(5,2),
  fee_amount numeric(12,2),
  chef_amount numeric(12,2),
  refund_due numeric(12,2) not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  paid_at timestamptz,
  refunded_at timestamptz);
create unique index osh_payments_one_paid on public.osh_payments(order_id) where status = 'paid';
create unique index osh_payments_txn on public.osh_payments(provider, provider_txn) where provider_txn is not null;
create index osh_payments_order on public.osh_payments(order_id);
create index osh_payments_status on public.osh_payments(status, created_at desc);
alter table public.osh_payments enable row level security;
revoke all on public.osh_payments from anon;
revoke insert, update, delete on public.osh_payments from authenticated;
create policy osh_payments_sel on public.osh_payments for select to authenticated
  using (client_uid = (select auth.uid()) or (select public.osh_is_admin()));

create table public.osh_payment_events(
  id bigint generated always as identity primary key,
  payment_id uuid references public.osh_payments(id) on delete set null,
  kind text not null,
  provider text,
  ok boolean not null default true,
  dedupe text unique,
  payload jsonb not null default '{}'::jsonb,
  at timestamptz not null default now());
create index osh_payment_events_pay on public.osh_payment_events(payment_id, at);
alter table public.osh_payment_events enable row level security;
revoke all on public.osh_payment_events from anon;
revoke insert, update, delete on public.osh_payment_events from authenticated;
create policy osh_payment_events_sel on public.osh_payment_events for select to authenticated
  using ((select public.osh_is_admin()));

create or replace function public.osh_pay_settings() returns jsonb
language sql stable security definer set search_path = '' as
$$ select value from public.osh_settings where key = 'payments' $$;

create or replace function public.osh_pay_expire() returns void
language plpgsql security definer set search_path = '' as
$$
declare v_hold int := coalesce((public.osh_pay_settings()->>'hold_min')::int, 30);
begin
  perform set_config('osh.sys', '1', true);
  with ex as (
    update public.osh_orders set doc = doc || jsonb_build_object('st', 8, 'exp', 1)
     where (doc->>'st')::int = 10 and created_at < now() - make_interval(mins => v_hold)
    returning id)
  update public.osh_payments set status = 'cancelled', fail_reason = 'expired', updated_at = now()
   where status in ('created','pending') and order_id in (select id from ex);
  perform set_config('osh.sys', '0', true);
end $$;

create or replace function public.osh_pay_config() returns jsonb
language plpgsql security definer set search_path = '' as
$$
declare s jsonb := public.osh_pay_settings(); m text := s->>'mode';
begin
  if auth.uid() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  perform public.osh_pay_expire();
  return jsonb_build_object('mode', m, 'fee_pct', s->'fee_pct', 'hold_min', s->'hold_min',
    'providers', jsonb_build_object(
      'korti_milli', (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'korti_milli')::boolean, false)),
      'alif',        (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'alif')::boolean, false)),
      'dc',          (m = 'test') or (m = 'live' and coalesce((s->'providers'->>'dc')::boolean, false))));
end $$;

create or replace function public.osh_pay_create(p_order text, p_uid uuid, p_provider text, p_gate text, p_ref text)
returns jsonb language plpgsql security definer set search_path = '' as
$$
declare s jsonb := public.osh_pay_settings(); m text := s->>'mode';
  o public.osh_orders; amt numeric; work numeric; pid uuid; n int;
begin
  if m not in ('test','live') then raise exception 'pay_off' using errcode = 'P0001'; end if;
  if p_provider not in ('korti_milli','alif','dc') then raise exception 'bad_provider' using errcode = 'P0001'; end if;
  perform public.osh_pay_expire();
  select * into o from public.osh_orders where id = p_order for update;
  if not found or o.client_uid is distinct from p_uid then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if (o.doc->>'st')::int <> 10 then raise exception 'not_payable' using errcode = 'P0001'; end if;
  if exists(select 1 from public.osh_payments where order_id = p_order and status in ('paid','refund_pending','refunded')) then
    raise exception 'already_paid' using errcode = 'P0001'; end if;
  select count(*) into n from public.osh_payments where order_id = p_order;
  if n >= 8 or (select count(*) from public.osh_payments where client_uid = p_uid and created_at > now() - interval '1 hour') >= 30 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  work := coalesce((o.doc->>'work')::numeric, 0);
  amt := work + coalesce((o.doc->>'groc')::numeric, 0);
  if amt <= 0 then raise exception 'bad_amount' using errcode = 'P0001'; end if;
  update public.osh_payments set status = 'cancelled', fail_reason = 'superseded', updated_at = now()
   where order_id = p_order and status in ('created','pending');
  insert into public.osh_payments(order_id, client_uid, chef_id, provider, gate, mode, merchant_ref, amount,
                                  fee_pct, fee_amount, chef_amount)
  values (p_order, p_uid, o.chef_id, p_provider, p_gate, m, p_ref, amt,
          (s->>'fee_pct')::numeric, round(work * (s->>'fee_pct')::numeric / 100, 2),
          amt - round(work * (s->>'fee_pct')::numeric / 100, 2))
  returning id into pid;
  insert into public.osh_payment_events(payment_id, kind, provider, payload)
  values (pid, 'create', p_provider, jsonb_build_object('gate', p_gate, 'amount', amt, 'mode', m));
  return jsonb_build_object('payment_id', pid, 'amount', amt, 'currency', 'TJS', 'mode', m);
end $$;

create or replace function public.osh_pay_apply(p_ref text, p_status text, p_txn text, p_amount numeric,
                                                p_cur text, p_src text, p_payload jsonb)
returns jsonb language plpgsql security definer set search_path = '' as
$$
declare p public.osh_payments; o public.osh_orders; v_key text;
  tsms bigint := (extract(epoch from clock_timestamp()) * 1000)::bigint;
begin
  select * into p from public.osh_payments where merchant_ref = p_ref for update;
  if not found then
    insert into public.osh_payment_events(kind, ok, payload)
    values ('apply_unknown_ref', false, jsonb_build_object('ref', left(coalesce(p_ref,''), 80), 'status', p_status));
    return jsonb_build_object('result', 'unknown');
  end if;
  v_key := p_src || '|' || p_ref || '|' || p_status || '|' || coalesce(p_txn, '');
  insert into public.osh_payment_events(payment_id, kind, provider, dedupe, payload)
  values (p.id, 'apply', p.provider, v_key,
          jsonb_build_object('status', p_status, 'txn', p_txn, 'amount', p_amount, 'cur', p_cur, 'src', p_src))
  on conflict (dedupe) do nothing;

  if p_status = 'ok' then
    if p.status in ('paid','refund_pending','refunded') then
      return jsonb_build_object('result', 'duplicate', 'status', p.status); end if;
    if p_cur is distinct from 'TJS' or p_amount is distinct from p.amount then
      update public.osh_payments set status = 'failed', fail_reason = 'amount_mismatch', provider_txn = p_txn,
             refund_due = coalesce(p_amount, 0), updated_at = now() where id = p.id;
      insert into public.osh_payment_events(payment_id, kind, provider, ok, payload)
      values (p.id, 'amount_mismatch', p.provider, false,
              jsonb_build_object('expected', p.amount, 'got', p_amount, 'cur', p_cur));
      return jsonb_build_object('result', 'mismatch');
    end if;
    select * into o from public.osh_orders where id = p.order_id for update;
    if (o.doc->>'st')::int <> 10
       or exists(select 1 from public.osh_payments where order_id = p.order_id and id <> p.id and status = 'paid') then
      update public.osh_payments set status = 'refund_pending', provider_txn = p_txn, paid_at = now(),
             refund_due = p.amount, fail_reason = 'late_or_double', updated_at = now() where id = p.id;
      insert into public.osh_audit(actor, action, target, meta)
      values ('system', 'pay_late_or_double', p.order_id, jsonb_build_object('payment', p.id, 'amount', p.amount));
      return jsonb_build_object('result', 'late');
    end if;
    update public.osh_payments set status = 'paid', provider_txn = p_txn, paid_at = now(), fail_reason = null,
           updated_at = now() where id = p.id;
    perform set_config('osh.sys', '1', true);
    update public.osh_orders set doc = doc || jsonb_build_object('st', 0, 'paid', 1, 'payid', p.id::text,
           'pm', p.provider, 'paidat', tsms, 'paidamt', p.amount) where id = p.order_id;
    perform set_config('osh.sys', '0', true);
    insert into public.osh_audit(actor, action, target, meta)
    values ('system', 'pay_ok', p.order_id, jsonb_build_object('payment', p.id, 'amount', p.amount, 'provider', p.provider));
    return jsonb_build_object('result', 'paid');
  elsif p_status in ('failed','canceled') then
    if p.status in ('created','pending') then
      update public.osh_payments set status = case when p_status = 'failed' then 'failed' else 'cancelled' end,
             fail_reason = left(coalesce(p_payload->>'reason', p_status), 120), updated_at = now() where id = p.id;
      return jsonb_build_object('result', p_status);
    end if;
    return jsonb_build_object('result', 'ignored', 'status', p.status);
  elsif p_status = 'pending' then
    if p.status = 'created' then
      update public.osh_payments set status = 'pending', updated_at = now() where id = p.id; end if;
    return jsonb_build_object('result', 'pending');
  elsif p_status = 'refunded' then
    if p.status in ('paid','refund_pending') then
      update public.osh_payments set status = 'refunded', refunded_at = now(), refund_due = 0, updated_at = now() where id = p.id;
      return jsonb_build_object('result', 'refunded');
    end if;
    return jsonb_build_object('result', 'ignored', 'status', p.status);
  end if;
  return jsonb_build_object('result', 'ignored');
end $$;

create or replace function public.osh_t_orders_refund() returns trigger
language plpgsql security definer set search_path = '' as
$$
declare v_p public.osh_payments; v_due numeric; o int := (old.doc->>'st')::int; n int := (new.doc->>'st')::int;
begin
  if n in (8,9) and o not in (8,9) and coalesce(new.doc->>'paid', '0') = '1' then
    select * into v_p from public.osh_payments where order_id = new.id and status = 'paid' for update;
    if found then
      if n = 9 or o = 0 or public.osh_is_admin() or ((new.doc->>'date')::date - current_date) >= 2 then
        v_due := v_p.amount; else v_due := 0; end if;
      if v_due > 0 then
        update public.osh_payments set status = 'refund_pending', refund_due = v_due, updated_at = now() where id = v_p.id;
        insert into public.osh_audit(actor, action, target, meta)
        values ('system', 'refund_due', new.id, jsonb_build_object('payment', v_p.id, 'amount', v_due));
      end if;
    end if;
  end if;
  return new;
end $$;
create trigger osh_orders_refund after update on public.osh_orders
  for each row execute function public.osh_t_orders_refund();

create or replace function public.osh_admin_payments(p_limit int default 300) returns jsonb
language plpgsql security definer set search_path = '' as
$$
declare v_items jsonb; v_stats jsonb;
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select coalesce(jsonb_agg(x order by (x->>'created')::timestamptz desc), '[]'::jsonb) into v_items from (
    select jsonb_build_object('id', p.id, 'order', p.order_id, 'provider', p.provider, 'mode', p.mode,
      'amount', p.amount, 'cur', p.currency, 'status', p.status, 'reason', p.fail_reason, 'txn', p.provider_txn,
      'fee', p.fee_amount, 'chef', p.chef_amount, 'due', p.refund_due, 'created', p.created_at, 'paid', p.paid_at,
      'refunded', p.refunded_at, 'client', o.doc->>'cname', 'chefname', o.doc->>'cname2') as x
    from public.osh_payments p left join public.osh_orders o on o.id = p.order_id
    order by p.created_at desc limit greatest(1, least(coalesce(p_limit, 300), 1000))) q;
  select jsonb_build_object(
    'total', count(*),
    'paid', count(*) filter (where status in ('paid')),
    'failed', count(*) filter (where status in ('failed','cancelled')),
    'pending', count(*) filter (where status in ('created','pending')),
    'refund_due', count(*) filter (where status = 'refund_pending'),
    'refunded', count(*) filter (where status = 'refunded'),
    'sum_paid', coalesce(sum(amount) filter (where status = 'paid'), 0),
    'fee_sum', coalesce(sum(fee_amount) filter (where status = 'paid'), 0),
    'refund_due_sum', coalesce(sum(refund_due) filter (where status = 'refund_pending'), 0),
    'refunded_sum', coalesce(sum(amount) filter (where status = 'refunded'), 0)) into v_stats
  from public.osh_payments;
  return jsonb_build_object('settings', public.osh_pay_settings(), 'stats', v_stats, 'items', v_items);
end $$;

create or replace function public.osh_admin_pay_events(p_payment uuid) returns jsonb
language plpgsql security definer set search_path = '' as
$$
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('at', e.at, 'kind', e.kind, 'ok', e.ok, 'payload', e.payload) order by e.at)
                     from public.osh_payment_events e where e.payment_id = p_payment), '[]'::jsonb);
end $$;

create or replace function public.osh_admin_set_pay(p_mode text, p_providers jsonb, p_fee numeric) returns jsonb
language plpgsql security definer set search_path = '' as
$$
declare s jsonb := public.osh_pay_settings(); v_me text;
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if p_mode not in ('off','test','live') then raise exception 'bad_mode' using errcode = 'P0001'; end if;
  if p_fee is not null and (p_fee < 0 or p_fee > 40) then raise exception 'bad_fee' using errcode = 'P0001'; end if;
  s := jsonb_set(s, '{providers}', coalesce(p_providers, s->'providers'));
  if p_mode = 'live' and not (
      coalesce((s->'providers'->>'korti_milli')::boolean, false) or coalesce((s->'providers'->>'alif')::boolean, false)
      or coalesce((s->'providers'->>'dc')::boolean, false)) then
    raise exception 'no_provider' using errcode = 'P0001'; end if;
  s := jsonb_set(s, '{mode}', to_jsonb(p_mode));
  if p_fee is not null then s := jsonb_set(s, '{fee_pct}', to_jsonb(p_fee)); end if;
  update public.osh_settings set value = s, updated_at = now() where key = 'payments';
  select id into v_me from public.osh_accounts where uid = auth.uid();
  insert into public.osh_audit(actor, action, target, meta) values (v_me, 'pay_settings', 'payments', s);
  return s;
end $$;

create or replace function public.osh_admin_refund_manual(p_payment uuid, p_note text) returns jsonb
language plpgsql security definer set search_path = '' as
$$
declare p public.osh_payments; v_me text;
begin
  if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into p from public.osh_payments where id = p_payment for update;
  if not found then raise exception 'not_found' using errcode = 'P0001'; end if;
  if p.status <> 'refund_pending' then raise exception 'bad_state' using errcode = 'P0001'; end if;
  update public.osh_payments set status = 'refunded', refunded_at = now(), refund_due = 0, updated_at = now() where id = p.id;
  select id into v_me from public.osh_accounts where uid = auth.uid();
  insert into public.osh_payment_events(payment_id, kind, provider, payload)
  values (p.id, 'refund_manual', p.provider, jsonb_build_object('by', v_me, 'note', left(coalesce(p_note, ''), 200)));
  insert into public.osh_audit(actor, action, target, meta) values (v_me, 'refund_manual', p.order_id, jsonb_build_object('payment', p.id));
  return jsonb_build_object('status', 'refunded');
end $$;

revoke execute on function public.osh_pay_settings(), public.osh_pay_expire(),
  public.osh_pay_create(text, uuid, text, text, text),
  public.osh_pay_apply(text, text, text, numeric, text, text, jsonb),
  public.osh_t_orders_refund() from public, anon, authenticated;
grant execute on function public.osh_pay_settings(), public.osh_pay_expire(),
  public.osh_pay_create(text, uuid, text, text, text),
  public.osh_pay_apply(text, text, text, numeric, text, text, jsonb) to service_role;
revoke execute on function public.osh_pay_config(), public.osh_admin_payments(int), public.osh_admin_pay_events(uuid),
  public.osh_admin_set_pay(text, jsonb, numeric), public.osh_admin_refund_manual(uuid, text) from public, anon;
grant execute on function public.osh_pay_config(), public.osh_admin_payments(int), public.osh_admin_pay_events(uuid),
  public.osh_admin_set_pay(text, jsonb, numeric), public.osh_admin_refund_manual(uuid, text) to authenticated, service_role;;

-- ==== 20261206193918 payments_gate_orders_and_chat
create or replace function public.osh_t_orders_ins() returns trigger
language plpgsql security definer set search_path = '' as
$function$
declare v_a public.osh_accounts; v_c public.osh_chefs; d jsonb := new.doc;
  v_days int; v_hrs int; v_ppl int; v_s int; v_e int; v_d1 text; v_d2 text;
  v_rate numeric; v_gr int; v_work numeric; v_groc numeric; v_dishes jsonb; v_st int;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found or v_a.role <> 'client' then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_c from public.osh_chefs where id = d->>'cid';
  if not found or coalesce((v_c.doc->>'ver')::boolean, false) is not true
     or coalesce((v_c.doc->>'ban')::boolean, false) then
    raise exception 'chef_unavailable' using errcode = 'P0001'; end if;
  v_days := (d->>'days')::int; v_hrs := (d->>'hrs')::int; v_ppl := (d->>'ppl')::int;
  if v_days not between 1 and 30 or v_hrs not between 1 and 16 or v_ppl < 1 or v_ppl > coalesce((v_c.doc->>'max')::int, 50) then
    raise exception 'bad_params' using errcode = 'P0001'; end if;
  if coalesce(d->>'time', '') !~ '^([01]?[0-9]|2[0-3]):[0-5][0-9]$' or coalesce(d->>'date', '') !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' then
    raise exception 'bad_time' using errcode = 'P0001'; end if;
  v_d1 := d->>'date'; v_d2 := ((v_d1::date) + (v_days - 1))::text;
  if v_d1::date < current_date - 1 then raise exception 'past' using errcode = 'P0001'; end if;
  v_s := split_part(d->>'time', ':', 1)::int; v_e := v_s + v_hrs;
  perform public.osh_pay_expire();
  if exists(select 1 from public.osh_busy b
             where b.chef_id = v_c.id and b.d1 <= v_d2 and v_d1 <= b.d2 and b.s < v_e and v_s < b.e) then
    raise exception 'busy' using errcode = 'P0001'; end if;
  if length(d::text) > 8000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  if (select count(*) from public.osh_orders where client_uid = v_a.uid and created_at > now() - interval '1 hour') >= 10
     or (select count(*) from public.osh_orders where client_uid = v_a.uid and (doc->>'st')::int < 3) >= 30 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  v_st := case when public.osh_pay_settings()->>'mode' in ('test','live') then 10 else 0 end;
  if v_st = 10 and (select count(*) from public.osh_orders where client_uid = v_a.uid and (doc->>'st')::int = 10) >= 3 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  v_rate := (v_c.doc->>'rate')::numeric;
  if v_rate is null or v_rate < 0 then raise exception 'bad_params' using errcode = 'P0001'; end if;
  v_gr := case when d->>'gr' in ('1', 'true') then 1 else 0 end;
  v_work := v_rate * v_hrs * v_days;
  v_groc := case when v_gr = 1 then v_ppl * 45 * v_days else 0 end;
  v_dishes := case when jsonb_typeof(d->'dishes') = 'array'
    then (select coalesce(jsonb_agg(to_jsonb(left(x, 80))), '[]'::jsonb)
            from (select x from jsonb_array_elements_text(d->'dishes') x limit 30) q)
    else '[]'::jsonb end;
  new.chef_id := v_c.id; new.chef_uid := v_c.uid; new.client_id := v_a.id; new.client_uid := v_a.uid;
  new.doc := jsonb_build_object('id', new.id, 'cid', v_c.id, 'cphone', v_a.id,
      'cname', v_a.doc->>'name', 'cname2', v_c.doc->>'name', 'st', v_st,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint,
      'days', v_days, 'ppl', v_ppl, 'hrs', v_hrs, 'date', v_d1, 'time', d->>'time',
      'di', left(coalesce(d->>'di', ''), 60), 'addr', left(coalesce(d->>'addr', ''), 160),
      'note', left(coalesce(d->>'note', ''), 300), 'dishes', v_dishes,
      'gr', v_gr, 'work', v_work, 'groc', v_groc);
  return new;
end $function$;

create or replace function public.osh_t_orders_upd() returns trigger
language plpgsql security definer set search_path = '' as
$function$
declare v_chef boolean; v_cli boolean; v_adm boolean; o int; n int;
  keys text[] := array['st', 'rv', 'rtxt', 'rvhide'];
begin
  if public.osh_sys() then return new; end if;
  if public.osh_role() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_adm := public.osh_is_admin();
  v_chef := auth.uid() = old.chef_uid; v_cli := auth.uid() = old.client_uid;
  new.id := old.id; new.chef_id := old.chef_id; new.chef_uid := old.chef_uid;
  new.client_id := old.client_id; new.client_uid := old.client_uid;
  new.doc := new.doc || jsonb_build_object('id', old.doc->'id', 'ts', old.doc->'ts', 'cname', old.doc->'cname',
      'cname2', old.doc->'cname2', 'cphone', old.doc->'cphone', 'cid', old.doc->'cid');
  if length(new.doc::text) > 8000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  if not v_adm then
    if (new.doc - keys) is distinct from (old.doc - keys) then
      raise exception 'immutable' using errcode = 'P0001'; end if;
    if new.doc->'rvhide' is distinct from old.doc->'rvhide' then
      raise exception 'forbidden' using errcode = 'P0001'; end if;
    o := (old.doc->>'st')::int; n := (new.doc->>'st')::int;
    if n is distinct from o then
      if not ((v_chef and (o, n) in ((0,1),(0,9),(1,3),(1,9),(2,3),(2,9)))
           or (v_cli and (o, n) in ((0,8),(1,2),(1,8),(2,8),(10,8)))) then
        raise exception 'bad_transition' using errcode = 'P0001'; end if;
    end if;
    if new.doc->'rv' is distinct from old.doc->'rv' or new.doc->'rtxt' is distinct from old.doc->'rtxt' then
      if not (v_cli and o = 3 and old.doc->'rv' is null
              and (new.doc->>'rv')::int between 1 and 5 and length(coalesce(new.doc->>'rtxt', '')) <= 300) then
        raise exception 'bad_review' using errcode = 'P0001'; end if;
    end if;
  end if;
  return new;
end $function$;

create or replace function public.osh_t_msgs() returns trigger
language plpgsql security definer set search_path = '' as
$function$
declare v_a public.osh_accounts; v_t text;
begin
  if public.osh_sys() then return new; end if;
  select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  new.oid := new.doc->>'oid';
  if not exists(select 1 from public.osh_orders o
                 where o.id = new.oid and (o.client_uid = v_a.uid or o.chef_uid = v_a.uid)
                   and (o.doc->>'st')::int <> 10) then
    raise exception 'forbidden' using errcode = 'P0001'; end if;
  v_t := left(btrim(coalesce(new.doc->>'t', '')), 300);
  if v_t = '' then raise exception 'empty' using errcode = 'P0001'; end if;
  if (select count(*) from public.osh_msgs where uid = v_a.uid and created_at > now() - interval '1 minute') >= 12
     or (select count(*) from public.osh_msgs where uid = v_a.uid and created_at > now() - interval '1 day') >= 500
     or (select count(*) from public.osh_msgs where oid = new.oid) >= 1000 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  new.from_id := v_a.id; new.uid := v_a.uid;
  new.doc := jsonb_build_object('id', new.id, 'oid', new.oid, 'from', v_a.id, 't', v_t,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint);
  return new;
end $function$;

drop policy osh_orders_sel on public.osh_orders;
create policy osh_orders_sel on public.osh_orders for select to authenticated
  using ((client_uid = (select auth.uid()))
      or (chef_uid = (select auth.uid()) and (doc->>'st')::int <> 10)
      or (select public.osh_is_admin()));
drop policy osh_orders_upd on public.osh_orders;
create policy osh_orders_upd on public.osh_orders for update to authenticated
  using ((client_uid = (select auth.uid()))
      or (chef_uid = (select auth.uid()) and (doc->>'st')::int <> 10)
      or (select public.osh_is_admin()))
  with check (true);

create or replace function public.osh_can_order(p_oid text) returns boolean
language sql stable security definer set search_path = '' as
$function$
  select public.osh_is_admin() or exists(
    select 1 from public.osh_orders o
     where o.id = p_oid and (o.client_uid = auth.uid() or o.chef_uid = auth.uid())
       and (o.doc->>'st')::int <> 10)
$function$;;

-- ==== 20261206194041 payments_hold_slot_while_unpaid
create or replace function public.osh_t_orders_busy() returns trigger
language plpgsql security definer set search_path = '' as
$function$
declare v_s int; v_hrs int; v_days int; v_st int;
begin
  if tg_op = 'DELETE' then delete from public.osh_busy where order_id = old.id; return old; end if;
  v_st := (new.doc->>'st')::int;
  -- an unpaid order (st 10) holds the slot until it is paid or the hold expires
  if (v_st < 3 or v_st = 10) and new.chef_id <> '' then
    v_s := split_part(new.doc->>'time', ':', 1)::int; v_hrs := (new.doc->>'hrs')::int; v_days := (new.doc->>'days')::int;
    insert into public.osh_busy(order_id, chef_id, d1, d2, s, e)
    values (new.id, new.chef_id, new.doc->>'date', ((new.doc->>'date')::date + (v_days - 1))::text, v_s, v_s + v_hrs)
    on conflict (order_id) do update set chef_id = excluded.chef_id, d1 = excluded.d1, d2 = excluded.d2, s = excluded.s, e = excluded.e;
  else
    delete from public.osh_busy where order_id = new.id;
  end if;
  return new;
end $function$;;

-- ==== 20261206205232 hide_chef_phone_opaque_ids
create or replace function public.osh_t_chefs()
 returns trigger language plpgsql security definer set search_path to ''
as $function$
declare v_acc public.osh_accounts; v_ver jsonb; v_ban jsonb;
begin
  if public.osh_sys() then return new; end if;
  if tg_op = 'INSERT' then
    select * into v_acc from public.osh_accounts where uid = auth.uid() and not ban;
    if not found or v_acc.role <> 'chef' then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := v_acc.id; new.uid := v_acc.uid;
    v_ver := 'false'::jsonb; v_ban := 'false'::jsonb;
  else
    new.id := old.id; new.uid := old.uid;
    select * into v_acc from public.osh_accounts where id = new.id;
    if public.osh_is_admin() then
      v_ver := coalesce(new.doc->'ver', old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(new.doc->'ban', old.doc->'ban', 'false'::jsonb);
      if v_ver is distinct from old.doc->'ver' or v_ban is distinct from old.doc->'ban' then
        insert into public.osh_audit(actor, action, target, meta)
        values ((select a.id from public.osh_accounts a where a.uid = auth.uid()), 'chef_review', old.id,
                jsonb_build_object('ver', v_ver, 'ban', v_ban));
      end if;
    else
      v_ver := coalesce(old.doc->'ver', 'false'::jsonb);
      v_ban := coalesce(old.doc->'ban', 'false'::jsonb);
    end if;
  end if;
  if length(new.doc::text) > 200000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  new.doc := (new.doc - 'phone') || jsonb_build_object('id', new.id, 'ver', v_ver, 'ban', v_ban);
  return new;
end $function$;

create or replace function public.osh_my_id()
 returns text language plpgsql stable security definer set search_path to ''
as $function$
declare v_phone text; v_mail text; v_loc text; v_dom text; v_ex text; v_new text;
begin
  if auth.uid() is null then return null; end if;
  select a.id into v_ex from public.osh_accounts a where a.uid = auth.uid();
  v_new := 'u_' || substr(replace(auth.uid()::text, '-', ''), 1, 20);
  select regexp_replace(u.phone, '^\+', '') into v_phone
    from auth.users u where u.id = auth.uid() and u.phone_confirmed_at is not null;
  if v_phone ~ '^992[0-9]{9}$' then return coalesce(v_ex, v_new); end if;
  select lower(u.email) into v_mail
    from auth.users u where u.id = auth.uid() and u.email_confirmed_at is not null;
  if v_mail is null then return null; end if;
  v_dom := split_part(v_mail, '@', 2);
  v_loc := replace(split_part(split_part(v_mail, '@', 1), '+', 1), '.', '');
  if v_dom not in ('gmail.com', 'googlemail.com') or v_loc !~ '^[a-z0-9_-]{6,30}$' then return null; end if;
  return coalesce(v_ex, v_new);
end $function$;

alter table public.osh_accounts drop constraint osh_accounts_id_check;
alter table public.osh_accounts add constraint osh_accounts_id_check check (id ~ '^(992[0-9]{9}|g_[a-z0-9_-]{6,30}|u_[a-f0-9]{20})$');
alter table public.osh_chefs alter constraint osh_chefs_id_fkey deferrable initially immediate;

do $$
declare r record; v_new text;
begin
  perform set_config('osh.sys', '1', true);
  set constraints osh_chefs_id_fkey deferred;
  update public.osh_chefs set doc = doc - 'phone' where doc ? 'phone';
  for r in select a.id, a.uid from public.osh_accounts a where a.role = 'chef' and a.id !~ '^u_' loop
    v_new := 'u_' || substr(replace(r.uid::text, '-', ''), 1, 20);
    update public.osh_accounts set id = v_new where id = r.id;
    update public.osh_chefs set id = v_new, doc = jsonb_set(doc, '{id}', to_jsonb(v_new)) where id = r.id;
    insert into public.osh_audit(actor, action, target, meta) values ('system', 'rekey', v_new, jsonb_build_object('from', r.id));
  end loop;
  perform set_config('osh.sys', '0', true);
end $$;;

-- ==== 20261206205551 push_notifications
-- Web Push: device subscriptions, RPCs for the app, and triggers that ask the `push` edge function to notify.
create table if not exists public.osh_push_subs(
  id uuid primary key default gen_random_uuid(),
  uid uuid not null references auth.users(id) on delete cascade,
  endpoint text not null unique check (endpoint ~ '^https://' and length(endpoint) <= 700),
  p256dh text not null check (length(p256dh) between 40 and 200),
  auth text not null check (length(auth) between 10 and 100),
  lang text not null default 'ru' check (lang in ('ru','tg','en')),
  fails int not null default 0,
  created_at timestamptz not null default now(),
  last_ok timestamptz
);
create index if not exists osh_push_subs_uid on public.osh_push_subs(uid);
alter table public.osh_push_subs enable row level security;
revoke all on public.osh_push_subs from anon, authenticated;

insert into public.osh_pay_secrets(name, value)
values ('push_hook', encode(gen_random_bytes(32), 'hex'))
on conflict (name) do nothing;

-- public key for the app (the private half never leaves the edge function / secrets table)
create or replace function public.osh_push_config() returns text
language sql stable security definer set search_path to ''
as $$ select value from public.osh_pay_secrets where name = 'vapid_public' $$;
revoke all on function public.osh_push_config() from public, anon;
grant execute on function public.osh_push_config() to authenticated;

create or replace function public.osh_push_save(p_endpoint text, p_p256dh text, p_auth text, p_lang text default 'ru')
returns void language plpgsql security definer set search_path to ''
as $$
begin
  if auth.uid() is null or public.osh_role() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if p_endpoint is null or p_endpoint !~ '^https://' or length(p_endpoint) > 700 then raise exception 'bad_endpoint' using errcode = 'P0001'; end if;
  -- the same device always belongs to the person who is signed in on it now
  insert into public.osh_push_subs(uid, endpoint, p256dh, auth, lang)
  values (auth.uid(), p_endpoint, p_p256dh, p_auth, case when p_lang in ('ru','tg','en') then p_lang else 'ru' end)
  on conflict (endpoint) do update set uid = excluded.uid, p256dh = excluded.p256dh, auth = excluded.auth,
    lang = excluded.lang, fails = 0;
  delete from public.osh_push_subs where uid = auth.uid() and id not in (
    select id from public.osh_push_subs where uid = auth.uid() order by created_at desc limit 8);
end $$;
revoke all on function public.osh_push_save(text, text, text, text) from public, anon;
grant execute on function public.osh_push_save(text, text, text, text) to authenticated;

create or replace function public.osh_push_remove(p_endpoint text) returns void
language plpgsql security definer set search_path to ''
as $$
begin
  if auth.uid() is null then return; end if;
  delete from public.osh_push_subs where endpoint = p_endpoint and uid = auth.uid();
end $$;
revoke all on function public.osh_push_remove(text) from public, anon;
grant execute on function public.osh_push_remove(text) to authenticated;

-- one place that talks to the edge function; never blocks or fails the order/message that triggered it
create or replace function public.osh_push_send(p_uid uuid, p_kind text, p_a text, p_oid text) returns void
language plpgsql security definer set search_path to ''
as $$
declare v_secret text;
begin
  if p_uid is null then return; end if;
  if not exists(select 1 from public.osh_push_subs where uid = p_uid) then return; end if;
  select value into v_secret from public.osh_pay_secrets where name = 'push_hook';
  if v_secret is null then return; end if;
  perform net.http_post(
    url := 'https://wdojgpjfxxbropuilnwj.supabase.co/functions/v1/push',
    headers := jsonb_build_object('Content-Type', 'application/json', 'x-hook-secret', v_secret),
    body := jsonb_build_object('uid', p_uid, 'kind', p_kind, 'a', left(coalesce(p_a, ''), 40), 'oid', p_oid));
exception when others then null;
end $$;
revoke all on function public.osh_push_send(uuid, text, text, text) from public, anon, authenticated;

create or replace function public.osh_t_orders_push() returns trigger
language plpgsql security definer set search_path to ''
as $$
declare o int; n int;
begin
  n := (new.doc->>'st')::int;
  o := case when tg_op = 'UPDATE' then (old.doc->>'st')::int else null end;
  if n is not distinct from o then return new; end if;
  if n = 0 then
    perform public.osh_push_send(new.chef_uid, 'new_order', coalesce(new.doc->>'cname', '') || ' · ' || coalesce(new.doc->>'date', ''), new.id);
  elsif n = 1 then perform public.osh_push_send(new.client_uid, 'accepted', null, new.id);
  elsif n = 9 and o in (0, 1, 2) then perform public.osh_push_send(new.client_uid, 'declined', null, new.id);
  elsif n = 3 then perform public.osh_push_send(new.client_uid, 'done', null, new.id);
  elsif n = 8 and o in (0, 1, 2) then perform public.osh_push_send(new.chef_uid, 'cancelled', coalesce(new.doc->>'cname', ''), new.id);
  end if;
  return new;
end $$;
revoke all on function public.osh_t_orders_push() from public, anon, authenticated;
drop trigger if exists osh_orders_push on public.osh_orders;
create trigger osh_orders_push after insert or update on public.osh_orders
  for each row execute function public.osh_t_orders_push();

create or replace function public.osh_t_msgs_push() returns trigger
language plpgsql security definer set search_path to ''
as $$
declare r public.osh_orders;
begin
  select * into r from public.osh_orders where id = new.oid;
  if not found then return new; end if;
  if new.uid = r.client_uid then perform public.osh_push_send(r.chef_uid, 'msg', null, r.id);
  elsif new.uid = r.chef_uid then perform public.osh_push_send(r.client_uid, 'msg', null, r.id);
  end if;
  return new;
end $$;
revoke all on function public.osh_t_msgs_push() from public, anon, authenticated;
drop trigger if exists osh_msgs_push on public.osh_msgs;
create trigger osh_msgs_push after insert on public.osh_msgs
  for each row execute function public.osh_t_msgs_push();;

-- ==== 20261207112728 antispam_register
create or replace function public.osh_norm_gmail(p text)
returns text language sql immutable set search_path = '' as $$
  select case when p is null or position('@' in p) = 0 then null else
    replace(split_part(split_part(lower(p), '@', 1), '+', 1), '.', '') || '@gmail.com' end
$$;

create or replace function public.osh_register(p_role text, p_doc jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare v_id text := public.osh_my_id(); v_row public.osh_accounts; v_mail text;
begin
  if auth.uid() is null or v_id is null then raise exception 'not_verified' using errcode = 'P0001'; end if;
  if p_role not in ('client', 'chef') then raise exception 'bad_role' using errcode = 'P0001'; end if;
  if exists(select 1 from public.osh_accounts where id = v_id or uid = auth.uid()) then
    raise exception 'exists' using errcode = 'P0001'; end if;
  select public.osh_norm_gmail(u.email) into v_mail from auth.users u
   where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.email, '') <> '';
  if v_mail is not null and exists(
       select 1 from public.osh_accounts a join auth.users u on u.id = a.uid
        where a.uid <> auth.uid() and public.osh_norm_gmail(u.email) = v_mail) then
    raise exception 'exists_email' using errcode = 'P0001'; end if;
  if (select count(*) from public.osh_accounts where created_at > now() - interval '1 hour') >= 120 then
    raise exception 'rate_limit' using errcode = 'P0001'; end if;
  insert into public.osh_accounts(id, uid, role, doc) values (v_id, auth.uid(), p_role, coalesce(p_doc, '{}'::jsonb))
    returning * into v_row;
  return v_row.doc;
end $$;

revoke all on function public.osh_norm_gmail(text) from public, anon;
revoke all on function public.osh_register(text, jsonb) from public, anon;
grant execute on function public.osh_register(text, jsonb) to authenticated;;
