-- НЕ ПРИМЕНЕНО: ждёт согласия владельца
-- удостоверение личности не упирается в лимит файлов: 10 прочих документов + 2 файла удостоверения (в хранилище по-прежнему до 12)
create or replace function public.osh_t_docs() returns trigger language plpgsql security definer set search_path to '' as $function$
declare v_a public.osh_accounts; d jsonb := new.doc;
begin
  if tg_op = 'INSERT' then
    select * into v_a from public.osh_accounts where uid = auth.uid() and not ban;
    if not found or v_a.role <> 'chef' then raise exception 'forbidden' using errcode = 'P0001'; end if;
    if (select count(*) from public.osh_docs o where o.uid = v_a.uid and (o.doc->>'k' = 'id') = (coalesce(d->>'k', '') = 'id'))
       >= (case when coalesce(d->>'k', '') = 'id' then 2 else 10 end) then raise exception 'rate_limit' using errcode = 'P0001'; end if;
    if coalesce(d->>'path', '') !~ ('^' || v_a.id || '/[a-f0-9-]{36}[.](jpg|png|webp|pdf)$') then raise exception 'bad_file' using errcode = 'P0001'; end if;
    new.cid := v_a.id; new.uid := v_a.uid;
    new.doc := jsonb_build_object('id', new.id, 'cid', v_a.id, 'path', d->>'path', 'name', public.osh_txt(d->>'name', 120),
      'k', case when d->>'k' in ('id', 'cert') then d->>'k' else 'other' end, 'st', 0, 'note', '',
      'ts', (extract(epoch from clock_timestamp()) * 1000)::bigint);
  else
    if not public.osh_is_admin() then raise exception 'forbidden' using errcode = 'P0001'; end if;
    new.id := old.id; new.cid := old.cid; new.uid := old.uid;
    new.doc := old.doc || jsonb_build_object('st', public.osh_num(d->>'st', 0, 2, 0)::int, 'note', public.osh_txt(d->>'note', 200));
    insert into public.osh_audit(actor, action, target, meta)
    values ((select a.id from public.osh_accounts a where a.uid = auth.uid()), 'doc_review', old.cid,
            jsonb_build_object('doc', old.id, 'st', new.doc->'st'));
  end if;
  return new;
end $function$;

-- французский в списке языков (триггер пускает только вошедшего админа, на время обновления отключён)
alter table public.osh_cats disable trigger osh_cats_biu;
update public.osh_cats set doc = jsonb_set(doc, '{langs}', (doc->'langs') || '[{"id":"fr","ru":"Французский","tg":"Фаронсавӣ","en":"French"}]'::jsonb)
 where id = 'trans' and not (doc->'langs') @> '[{"id":"fr"}]';
alter table public.osh_cats enable trigger osh_cats_biu;
