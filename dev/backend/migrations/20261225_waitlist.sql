-- Waiting list: a client asks to be told when a specialist appears. Additive.
create table public.osh_wait(
  id text primary key, uid uuid not null references auth.users(id) on delete cascade,
  doc jsonb not null, created_at timestamptz not null default now());
create unique index osh_wait_one on public.osh_wait(uid, (doc->>'cat'));
alter table public.osh_wait enable row level security;
revoke all on public.osh_wait from anon, authenticated;
grant select, insert, delete on public.osh_wait to authenticated;
create policy osh_wait_sel on public.osh_wait for select to authenticated using (uid = (select auth.uid()) or (select public.osh_is_admin()));
create policy osh_wait_ins on public.osh_wait for insert to authenticated with check (uid = (select auth.uid()));
create policy osh_wait_del on public.osh_wait for delete to authenticated using (uid = (select auth.uid()) or (select public.osh_is_admin()));

-- everything except the category and the service is filled in by the server
create or replace function public.osh_t_wait_ins() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v public.osh_accounts; c text := new.doc->>'cat'; s text := coalesce(new.doc->>'svc', '');
begin
  select * into v from public.osh_accounts where uid = auth.uid() and not ban;
  if not found then raise exception 'forbidden' using errcode = 'P0001'; end if;
  if not exists(select 1 from public.osh_cats where id = c) then raise exception 'bad_wait' using errcode = 'P0001'; end if;
  if s <> '' and not exists(select 1 from public.osh_svcs where id = s and cat = c) then s := ''; end if;
  if new.id !~ '^w[A-Za-z0-9]{6,38}$' then raise exception 'bad_wait' using errcode = 'P0001'; end if;
  new.uid := v.uid; new.created_at := now();
  new.doc := jsonb_build_object('id', new.id, 'cid', v.id, 'cat', c, 'svc', s, 'ts', (extract(epoch from now()) * 1000)::bigint);
  return new;
end $f$;
create trigger osh_wait_bi before insert on public.osh_wait for each row execute function public.osh_t_wait_ins();

-- how many verified specialists each category has: numbers only, visible before sign-in
create or replace function public.osh_counts() returns jsonb
language sql stable security definer set search_path = '' as $f$
  select coalesce(jsonb_object_agg(k, n), '{}'::jsonb) from (
    select coalesce(nullif(doc->>'cat', ''), 'chef') k, count(*) n from public.osh_chefs
     where coalesce(doc->>'ver', '') = 'true' and coalesce(doc->>'ban', '') not in ('true', '1') group by 1) t $f$;

-- a specialist has been verified: tell everyone who is waiting for this category, once
create or replace function public.osh_t_chefs_wait() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare r record;
begin
  if coalesce(new.doc->>'ver', '') = 'true' and coalesce(old.doc->>'ver', '') <> 'true' then
    for r in select id, uid from public.osh_wait
              where doc->>'cat' = coalesce(nullif(new.doc->>'cat', ''), 'chef') and coalesce(doc->>'sent', '') = '' order by created_at limit 300 loop
      begin perform public.osh_push_send(r.uid, 'avail', null, null); exception when others then null; end;
      update public.osh_wait set doc = doc || '{"sent":1}'::jsonb where id = r.id;
    end loop;
  end if;
  return new;
end $f$;
create trigger osh_chefs_wait after update on public.osh_chefs for each row execute function public.osh_t_chefs_wait();

revoke execute on function public.osh_t_wait_ins(), public.osh_t_chefs_wait() from public, anon, authenticated;
revoke execute on function public.osh_counts() from public;
grant execute on function public.osh_counts() to anon, authenticated;
alter publication supabase_realtime add table public.osh_wait;
