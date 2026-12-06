-- ===== OSHPAZ payments: tables =====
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

-- ===== helpers =====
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

-- ===== create a payment attempt (called by the edge function, service role only) =====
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

-- ===== apply a verified provider result (service role only; idempotent) =====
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

-- ===== refund bookkeeping when a paid order is cancelled / declined =====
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

-- ===== admin API =====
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

-- ===== function privileges =====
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
  public.osh_admin_set_pay(text, jsonb, numeric), public.osh_admin_refund_manual(uuid, text) to authenticated, service_role;
