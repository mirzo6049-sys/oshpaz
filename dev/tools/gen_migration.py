#!/usr/bin/env python3
"""catalog.json + marketplace.body.sql -> dated migration with the seed inlined (one source for app defaults and the database)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '..')
cat = json.load(open(os.path.join(D, 'src/assets/catalog.json'), encoding='utf8'))
q = lambda o: "'" + json.dumps(o, ensure_ascii=False).replace("'", "''") + "'::jsonb"
rows = ["insert into public.osh_cats(id, doc) values"]
rows.append(',\n'.join("  ('%s', %s)" % (c['id'], q(dict(c, on=1, fee=None))) for c in cat['cats']) + "\non conflict (id) do nothing;")
rows.append("insert into public.osh_svcs(id, cat, doc) values")
rows.append(',\n'.join("  ('%s', '%s', %s)" % (s['id'], s['cat'], q(dict(s, on=1))) for s in cat['svcs']) + "\non conflict (id) do nothing;")
body = open(os.path.join(D, 'backend/marketplace.body.sql'), encoding='utf8').read()
assert body.count('--@SEED@') == 1
out = os.path.join(D, 'backend/migrations/20261222_marketplace.sql')
open(out, 'w', encoding='utf8').write(body.replace('--@SEED@', '\n'.join(rows)))
print('written', out)
