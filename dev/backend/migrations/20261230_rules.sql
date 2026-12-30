-- Owner's rule: nobody writes to anybody before the payment. The chat opens when the booking is confirmed (st 2)
-- or when the server has recorded an online payment (paid = 1).
create or replace function public.osh_t_msgs_guard() returns trigger
language plpgsql security definer set search_path = '' as $f$
declare v_st int; v_paid boolean;
begin
  if public.osh_sys() then return new; end if;
  select (o.doc->>'st')::int, coalesce(o.doc->>'paid', '0') = '1' into v_st, v_paid from public.osh_orders o where o.id = new.oid;
  if v_st is null or v_st not in (0, 1, 2) then raise exception 'chat_closed' using errcode = 'P0001'; end if;
  if v_st < 2 and not v_paid then raise exception 'chat_unpaid' using errcode = 'P0001'; end if;
  return new;
end $f$;

-- The last administrator cannot be deleted: otherwise nobody can run the service.
create or replace function public.osh_t_accounts_last_admin() returns trigger
language plpgsql security definer set search_path = '' as $f$
begin
  if old.adm and not old.ban then
    perform pg_advisory_xact_lock(hashtext('osh_last_admin'));
    if not exists(select 1 from public.osh_accounts a where a.adm and not a.ban and a.id <> old.id) then
      raise exception 'last_admin' using errcode = 'P0001'; end if;
  end if;
  return old;
end $f$;
revoke execute on function public.osh_t_accounts_last_admin() from public, anon, authenticated;
drop trigger if exists osh_accounts_last_admin on public.osh_accounts;
create trigger osh_accounts_last_admin before delete on public.osh_accounts for each row execute function public.osh_t_accounts_last_admin();
