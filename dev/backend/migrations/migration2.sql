-- ===== gate orders / chat behind payment =====
-- 1) new orders start as 10 (awaiting payment) when payments are on; 0 (to the chef) when off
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
      'cname', v_a.doc->>'name', 'cname2', v_c.doc->>'name', 'st', v_st,
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint,
      'days', v_days, 'ppl', v_ppl, 'hrs', v_hrs, 'date', v_d1, 'time', d->>'time',
      'di', left(coalesce(d->>'di', ''), 60), 'addr', left(coalesce(d->>'addr', ''), 160),
      'note', left(coalesce(d->>'note', ''), 300), 'dishes', v_dishes,
      'gr', v_gr, 'work', v_work, 'groc', v_groc);
  return new;
end $function$;

-- 2) transitions: only the owner may cancel an unpaid order (10 -> 8); nothing else touches st 10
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

-- 3) chat is closed until the order is paid (st 10 = awaiting payment)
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

-- 4) the chef cannot see (or react to) an order that is not paid yet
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
-- 5) the chat messages policy keeps working; hide chat of unpaid orders from reads as well
create or replace function public.osh_can_order(p_oid text) returns boolean
language sql stable security definer set search_path = '' as
$function$
  select public.osh_is_admin() or exists(
    select 1 from public.osh_orders o
     where o.id = p_oid and (o.client_uid = auth.uid() or o.chef_uid = auth.uid())
       and (o.doc->>'st')::int <> 10)
$function$;
