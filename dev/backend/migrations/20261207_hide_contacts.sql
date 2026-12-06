-- Contacts never reach other users:
--  1) the chef's contact phone is no longer copied into the public chef profile (osh_chefs.doc.phone)
--  2) ids of NEW accounts no longer contain a phone number or a Gmail name (they come from the random auth uid)
--  3) the one existing chef is moved to an opaque id (no orders/messages/photos existed yet)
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
  -- no phone in the public profile: the contact phone stays in the owner's private account row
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
end $$;
