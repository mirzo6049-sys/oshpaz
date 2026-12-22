-- Sign-in with any mailbox, not only Gmail (foreign guests). Still one account per inbox; throw-away mail services are refused.
create or replace function public.osh_mail_ok(p text) returns boolean language sql immutable set search_path to '' as $$
  select length(p) <= 120 and lower(p) ~ '^[^@[:space:]<>"'',;:()]+@([a-z0-9-]+\.)+[a-z0-9-]{2,}$'
    and split_part(lower(p), '@', 2) !~ '(^|\.)(mailinator|yopmail|guerrillamail|guerrillamailblock|sharklasers|grr|10minutemail|temp-mail|tempmail|tempmailo|minutemail|trashmail|getnada|maildrop|dispostable|throwawaymail|moakt|mohmal|fakeinbox|mintemail|emailondeck|mail7|1secmail|tempail|burnermail|inboxkitten)\.[a-z.]+$'
$$;

create or replace function public.osh_norm_gmail(p text) returns text language sql immutable set search_path to '' as $$
  select case when p is null or position('@' in p) = 0 then null
    when split_part(lower(p), '@', 2) in ('gmail.com', 'googlemail.com')
      then replace(split_part(split_part(lower(p), '@', 1), '+', 1), '.', '') || '@gmail.com'
    else split_part(split_part(lower(p), '@', 1), '+', 1) || '@' || split_part(lower(p), '@', 2) end
$$;

create or replace function public.osh_my_id() returns text language plpgsql stable security definer set search_path to '' as $$
declare v_phone text; v_mail text; v_ex text; v_new text;
begin
  if auth.uid() is null then return null; end if;
  select a.id into v_ex from public.osh_accounts a where a.uid = auth.uid();
  v_new := 'u_' || substr(replace(auth.uid()::text, '-', ''), 1, 20);
  select regexp_replace(u.phone, '^\+', '') into v_phone
    from auth.users u where u.id = auth.uid() and u.phone_confirmed_at is not null;
  if v_phone ~ '^992[0-9]{9}$' then return coalesce(v_ex, v_new); end if;
  select lower(u.email) into v_mail
    from auth.users u where u.id = auth.uid() and u.email_confirmed_at is not null;
  if v_mail is null or not public.osh_mail_ok(v_mail) then return null; end if;
  return coalesce(v_ex, v_new);
end $$;

create or replace function public.osh_auth_guard() returns trigger language plpgsql security definer set search_path to '' as $$
begin
  new.encrypted_password := '';
  if coalesce(new.email, '') <> '' and not public.osh_mail_ok(new.email) then
    raise exception 'bad_mail' using errcode = 'P0001'; end if;
  if coalesce(new.phone, '') <> '' and new.phone !~ '^\+?992[0-9]{9}$' then
    raise exception 'only_tj_phone' using errcode = 'P0001'; end if;
  return new;
end $$;

revoke all on function public.osh_mail_ok(text), public.osh_norm_gmail(text), public.osh_auth_guard() from public, anon, authenticated;
