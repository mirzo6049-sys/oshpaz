-- "The chef is on the way": where the chef is right now, for the client of that order only.
-- One row per order with the LAST point (no history). Nobody reads the table directly: only the functions below, which check the order every time.
create table public.osh_trip(
  order_id text primary key references public.osh_orders(id) on delete cascade,
  st text not null default 'off' check (st in ('go', 'here', 'off')),
  lat double precision, lng double precision, acc real, hdg real, spd real,
  at timestamptz not null default now(), started_at timestamptz not null default now(), pushed_at timestamptz,
  check (st = 'go' or (lat is null and lng is null)));
alter table public.osh_trip enable row level security;
revoke all on public.osh_trip from public, anon, authenticated;

-- an order a chef may travel to: accepted, not finished, not past its last day
create or replace function public.osh_trip_open(p_doc jsonb) returns boolean language sql stable set search_path to '' as $$
  select (p_doc->>'st')::int in (1, 2) and coalesce(p_doc->>'kind', 'chef') = 'chef' and coalesce(p_doc->>'rem', '0') <> '1'
    and (p_doc->>'date')::date + greatest(coalesce((p_doc->>'days')::int, 1), 1) >= (now() at time zone 'Asia/Dushanbe')::date
$$;

-- forget points of trips nobody stopped (dead battery, closed browser)
create or replace function public.osh_trip_clean() returns void language sql security definer set search_path to '' as $$
  update public.osh_trip set st = 'off', lat = null, lng = null, acc = null, hdg = null, spd = null where st = 'go' and at < now() - interval '15 minutes';
  delete from public.osh_trip where at < now() - interval '2 days';
$$;

create or replace function public.osh_trip_put(p_oid text, p_lat double precision, p_lng double precision, p_acc real default null, p_hdg real default null, p_spd real default null)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare v_o public.osh_orders; v_t public.osh_trip; v_new boolean;
begin
  if public.osh_role() is distinct from 'chef' then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_o from public.osh_orders where id = p_oid and chef_uid = auth.uid();
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if not public.osh_trip_open(v_o.doc) then raise exception 'trip_closed' using errcode = 'P0001'; end if;
  if p_lat is null or p_lng is null or not (p_lat between -90 and 90) or not (p_lng between -180 and 180) or (p_lat = 0 and p_lng = 0)
     or coalesce(p_acc, 0) < 0 or coalesce(p_acc, 0) = 'NaN' or coalesce(p_spd, 0) = 'NaN' or coalesce(p_hdg, 0) = 'NaN' then
    raise exception 'bad_geo' using errcode = 'P0001'; end if;
  select * into v_t from public.osh_trip where order_id = p_oid for update;
  if found and v_t.st = 'go' and v_t.at > now() - interval '2 seconds' then return jsonb_build_object('st', 'go'); end if;
  if found and v_t.st = 'go' and v_t.started_at < now() - interval '6 hours' then
    perform public.osh_trip_stop(p_oid, false); return jsonb_build_object('st', 'off'); end if;
  v_new := v_t.order_id is null or v_t.st <> 'go';
  insert into public.osh_trip as t (order_id, st, lat, lng, acc, hdg, spd, at, started_at)
  values (p_oid, 'go', round(p_lat::numeric, 5), round(p_lng::numeric, 5), least(p_acc, 100000), p_hdg, least(greatest(p_spd, 0), 90), now(), now())
  on conflict (order_id) do update set st = 'go', lat = excluded.lat, lng = excluded.lng, acc = excluded.acc, hdg = excluded.hdg, spd = excluded.spd,
    at = now(), started_at = case when t.st = 'go' then t.started_at else now() end;
  if v_new and (v_t.pushed_at is null or v_t.pushed_at < now() - interval '15 minutes') then
    update public.osh_trip set pushed_at = now() where order_id = p_oid;
    perform public.osh_push_send(v_o.client_uid, 'trip', null, p_oid);
  end if;
  return jsonb_build_object('st', 'go');
end $$;

create or replace function public.osh_trip_stop(p_oid text, p_here boolean default false) returns void language plpgsql security definer set search_path to '' as $$
declare v_o public.osh_orders; v_was text;
begin
  select * into v_o from public.osh_orders where id = p_oid and chef_uid = auth.uid();
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select st into v_was from public.osh_trip where order_id = p_oid for update;
  update public.osh_trip set st = case when p_here and public.osh_trip_open(v_o.doc) then 'here' else 'off' end,
    lat = null, lng = null, acc = null, hdg = null, spd = null, at = now() where order_id = p_oid;
  if p_here and v_was = 'go' and public.osh_trip_open(v_o.doc) then perform public.osh_push_send(v_o.client_uid, 'here', null, p_oid); end if;
end $$;

-- the client's door on the map; kept next to the address, so it lives and dies with it
create or replace function public.osh_pin_set(p_oid text, p_lat double precision, p_lng double precision) returns void language plpgsql security definer set search_path to '' as $$
declare v_o public.osh_orders;
begin
  if public.osh_role() is null then raise exception 'forbidden' using errcode = 'P0001'; end if;
  select * into v_o from public.osh_orders where id = p_oid and client_uid = auth.uid();
  if not found or (v_o.doc->>'st')::int not in (0, 1, 2, 10) then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if p_lat is null or p_lng is null or not (p_lat between 36.6 and 41.1) or not (p_lng between 67.3 and 75.2) then
    raise exception 'bad_pin' using errcode = 'P0001'; end if;
  insert into public.osh_addr as a (id, client_uid, doc) values (p_oid, auth.uid(), jsonb_build_object('lat', round(p_lat::numeric, 5), 'lng', round(p_lng::numeric, 5)))
  on conflict (id) do update set doc = a.doc || excluded.doc where a.client_uid = auth.uid();
end $$;

-- everything the map needs, only for accepted orders of the caller: the client gets the chef's point, the chef gets the client's door. Nobody else, not even an administrator.
create or replace function public.osh_trips() returns jsonb language sql stable security definer set search_path to '' as $$
  select coalesce(jsonb_object_agg(o.id, jsonb_strip_nulls(jsonb_build_object(
      'st', case when t.st = 'go' and t.at < now() - interval '15 minutes' then 'off' else coalesce(t.st, 'off') end,
      'age', case when t.st in ('go', 'here') then extract(epoch from now() - t.at)::int end,
      'pin', case when a.doc ? 'lat' then jsonb_build_array(a.doc->'lat', a.doc->'lng') end)
    || case when o.client_uid = auth.uid() and t.st = 'go' and t.at >= now() - interval '15 minutes'
         then jsonb_build_object('lat', t.lat, 'lng', t.lng, 'acc', t.acc, 'hdg', t.hdg, 'spd', t.spd) else '{}'::jsonb end)), '{}'::jsonb)
  from public.osh_orders o left join public.osh_trip t on t.order_id = o.id left join public.osh_addr a on a.id = o.id
  where auth.uid() is not null and public.osh_role() is not null and (o.client_uid = auth.uid() or o.chef_uid = auth.uid()) and public.osh_trip_open(o.doc)
$$;

-- finished, declined or cancelled: the point is gone at once
create or replace function public.osh_t_orders_trip() returns trigger language plpgsql security definer set search_path to '' as $$
begin
  if (new.doc->>'st')::int not in (1, 2) then delete from public.osh_trip where order_id = new.id; end if;
  return new;
end $$;
create trigger osh_orders_trip after update on public.osh_orders for each row execute function public.osh_t_orders_trip();

revoke all on function public.osh_trip_open(jsonb), public.osh_trip_clean(), public.osh_t_orders_trip(),
  public.osh_trip_put(text, double precision, double precision, real, real, real), public.osh_trip_stop(text, boolean),
  public.osh_pin_set(text, double precision, double precision), public.osh_trips() from public, anon, authenticated;
grant execute on function public.osh_trip_put(text, double precision, double precision, real, real, real), public.osh_trip_stop(text, boolean),
  public.osh_pin_set(text, double precision, double precision), public.osh_trips() to authenticated;

-- every 5 minutes, where the server has a scheduler
do $$ begin
  if exists(select 1 from pg_available_extensions where name = 'pg_cron') then
    execute 'create extension if not exists pg_cron';
    execute $q$select cron.schedule('osh_trip_clean', '*/5 * * * *', 'select public.osh_trip_clean()')$q$;
  end if;
end $$;
