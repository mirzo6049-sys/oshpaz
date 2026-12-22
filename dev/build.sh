#!/bin/sh
# Builds everything: src/ -> single-file app -> hosted site -> repo root (what Cloudflare serves).
set -e
cd "$(dirname "$0")"
python3 tools/build_src.py build/private-chef2.html
cp build/private-chef2.html /mnt/user-data/outputs/private-chef2.html 2>/dev/null || true
python3 tools/build_web.py build/private-chef2.html "${WEB_OUT:-/home/claude/web}"
# only generated files are copied; sw.js, config.js, _headers, robots.txt etc. are edited in the repo root itself
for f in index.html splash.jpg kurutob.jpg dish-kurutob.jpg; do cp "${WEB_OUT:-/home/claude/web}/$f" ../$f; done
# keep the test server copy in sync with the repo
for f in sw.js _headers robots.txt config.js; do cp ../$f "${WEB_OUT:-/home/claude/web}/$f"; done
# landing page: /about is src/about.html with the same fonts as the app (tools/tilda_collage.py makes only the old Tilda block)
python3 tools/build_about.py
node tools/legal_pages.mjs
echo "done: generated files copied to repo root"
