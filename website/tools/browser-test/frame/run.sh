#!/bin/bash
# T3 cross-site iframe motion test (v2 copy, B1). usage: bash run.sh DIST_DIR [OUT.json]
#   ONLY=frame-1440-lenis,frame-390,...  to run a subset (top-1440 frame-1440-lenis frame-1440-native
#   frame-390 frame-1440-rm frame-1440-opaque).
# Site: 127.0.0.1:47811 with the artifact-like CSP (../serve.py); parent page: localhost:47812 (cross-site,
# so Chrome runs the frame out of process, as claude.ai does). Pass a COPY of dist (never a folder with
# node_modules). On the real site (no __probe hook) each run records load errors, the html class and the
# first probe only: expect 0 errors, and for frame-1440-opaque: htmlClass "no-js" after the watchdog.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
DIST="$(cd "${1:?usage: run.sh DIST_DIR [OUT.json]}" && pwd)"
OUT="${2:-${OUT:-$HERE/results.json}}"
NODE="${NODE:-$(command -v node || echo /opt/homebrew/bin/node)}"
python3 -I "$HERE/../serve.py" "$DIST" 47811 >/dev/null 2>&1 & A=$!
python3 -m http.server 47812 --bind 127.0.0.1 --directory "$HERE" >/dev/null 2>&1 & B=$!
trap 'kill $A $B 2>/dev/null' EXIT; sleep 1
"$NODE" "$HERE/frame_test.mjs" 47811 47812 "$OUT" && echo "results: $OUT"
