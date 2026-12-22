-- Contact phone from any country (E.164 without "+"). Sign-in by phone code stays +992 only: osh_auth_guard and osh_send_sms are unchanged.
create or replace function public.osh_t_accounts() returns trigger
language plpgsql security definer set search_path to '' as $function$
declare v_doc jsonb;
begin
  v_doc := coalesce((select jsonb_object_agg(k, v) from jsonb_each(new.doc) e(k, v)
                      where k in ('name', 'tel', 'email', 'favs')), '{}'::jsonb);
  if length(btrim(coalesce(v_doc->>'name', ''))) not between 1 and 60 then
    raise exception 'bad_name' using errcode = 'P0001'; end if;
  if coalesce(v_doc->>'tel', '') !~ '^(992[0-9]{9}|(?!992)[1-9][0-9]{7,14})$' then
    raise exception 'bad_tel' using errcode = 'P0001'; end if;
  if coalesce(v_doc->>'email', '') <> '' and length(v_doc->>'email') > 120 then
    raise exception 'bad_email' using errcode = 'P0001'; end if;
  if length(v_doc::text) > 20000 then raise exception 'too_large' using errcode = 'P0001'; end if;
  v_doc := jsonb_set(v_doc, '{name}', to_jsonb(btrim(v_doc->>'name')));
  new.doc := v_doc || jsonb_build_object('phone', new.id, 'role', new.role, 'ban', new.ban, 'adm', new.adm);
  return new;
end $function$;
