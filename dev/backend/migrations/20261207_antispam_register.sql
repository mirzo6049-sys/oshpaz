-- Anti-spam for sign-ups (2026-12-07)
-- 1) one account per real Gmail inbox: a.b.c+x@gmail.com and abc@googlemail.com are the same person
-- 2) at most 120 new accounts per hour for the whole service (stops bot floods; real launch traffic is far lower)
-- SMS codes (osh_send_sms), orders, chat messages, dish photos and push devices already have their own limits.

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
grant execute on function public.osh_register(text, jsonb) to authenticated;
