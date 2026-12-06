#!/bin/sh
# Builds everything: src/ -> single-file app -> hosted site -> repo root (what Cloudflare serves).
set -e
cd "$(dirname "$0")"
python3 tools/build_src.py build/private-chef2.html
cp build/private-chef2.html /mnt/user-data/outputs/private-chef2.html 2>/dev/null || true
python3 tools/build_web.py build/private-chef2.html "${WEB_OUT:-/home/claude/web}"
cp -a "${WEB_OUT:-/home/claude/web}"/. ..
echo "done: site files copied to repo root"
