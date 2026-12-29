-- Prices before sign-in: for each service how many verified specialists offer it and the lowest price. Numbers only, no people.
create or replace function public.osh_prices() returns jsonb
language sql stable security definer set search_path = '' as $f$
  select coalesce(jsonb_object_agg(sid, jsonb_build_object('n', n, 'min', mn)), '{}'::jsonb) from (
    select sid, count(*) n, min(p) mn from (
      select v.sid, case when coalesce(nullif(c.doc->>'cat', ''), 'chef') = 'chef' then nullif(c.doc->>'rate', '') else nullif(c.doc->'prices'->>v.sid, '') end::numeric p
        from public.osh_chefs c cross join lateral jsonb_array_elements_text(case when jsonb_typeof(c.doc->'svcs') = 'array' then c.doc->'svcs' else '[]'::jsonb end) v(sid)
       where coalesce(c.doc->>'ver', '') = 'true' and coalesce(c.doc->>'ban', '') not in ('true', '1')) q
     where p > 0 group by sid) t $f$;
revoke execute on function public.osh_prices() from public;
grant execute on function public.osh_prices() to anon, authenticated;
