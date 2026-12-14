#!/bin/bash
# Local test workflow for the data-story page. No installs needed.
# v2 copy (B1, 14 Dec): V1/design/test + T5 run_chrome patch (WxH runs, :nojs, hidden-text probe)
# + I3 POST_EVAL hook. See website/NOTES.md "Tests" for the exact commands.
#
#   bash check.sh [SITE_DIR] [ENTRY_HTML] [OUT_DIR]
#     SITE_DIR    default: W/site/dist
#     ENTRY_HTML  default: index.html (path relative to SITE_DIR)
#     OUT_DIR     default: W/design/test/shots   (use your own subdir when agents run in parallel)
#
# Env passed to run_chrome.mjs: RUNS, VH, DPR, MAX_TILES, FOCUS, FULL, DUMP_DOM, SETTLE_MS, CLICKS, POST_EVAL
#   RUNS entries: WIDTH[xHEIGHT]:theme[:rm][:nostore][:nojs], theme = light|dark|none-light|none-dark
# Other env: NO_CSP=1 (serve without the artifact-like CSP), STATIC_ONLY=1, NO_STATIC=1
# Exit status: 0 all clean, 1 something FAILED (see output). Warnings never fail.

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
W="$(cd "$HERE/../.." && pwd)"
SITE="$(cd "${1:-$W/site/dist}" && pwd)" || { echo "no such site dir: ${1:-$W/site/dist}"; exit 2; }
ENTRY="${2:-index.html}"
OUT="${3:-$HERE/shots}"
mkdir -p "$OUT" && OUT="$(cd "$OUT" && pwd)"
NODE="${NODE:-$(command -v node || echo /opt/homebrew/bin/node)}"
PY="${PY:-python3}"
SCRATCH="${SCRATCH:-${TMPDIR:-/tmp}/cw-check}"   # any writable temp dir (was a session scratchpad)
export PROF_ROOT="${PROF_ROOT:-$SCRATCH/chrome-prof}"
WORK="$(mkdir -p "$SCRATCH/check-work" && mktemp -d "$SCRATCH/check-work/XXXXXX")"
mkdir -p "$OUT" "$PROF_ROOT"

[ -f "$SITE/$ENTRY" ] || { echo "no such file: $SITE/$ENTRY"; exit 2; }
status=0
SERVER_PID=""
cleanup() {
  [ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null && wait "$SERVER_PID" 2>/dev/null
  rm -rf "$WORK"
}
trap cleanup EXIT
trap 'exit 130' INT TERM

echo "== check: $SITE/$ENTRY"
echo "== out:   $OUT"

if [ -z "${NO_STATIC:-}" ]; then
  echo "-- static checks (syntax, hosts, forbidden calls)"
  "$PY" -I "$HERE/static_check.py" "$SITE" "$ENTRY" "$WORK/js" "$NODE" || status=1
fi
[ -n "${STATIC_ONLY:-}" ] && { echo "== result: $([ $status = 0 ] && echo PASS || echo FAIL)"; exit $status; }

echo "-- serving $SITE on 127.0.0.1"
"$PY" -I "$HERE/serve.py" "$SITE" 0 > "$WORK/serve.out" 2> "$WORK/serve.err" &
SERVER_PID=$!
PORT=""
for _ in $(seq 1 50); do
  PORT="$(awk '/^PORT/{print $2}' "$WORK/serve.out" 2>/dev/null)"
  [ -n "$PORT" ] && break
  sleep 0.1
done
[ -n "$PORT" ] || { echo "server did not start"; cat "$WORK/serve.err"; exit 2; }
URL="http://127.0.0.1:$PORT/$ENTRY"
echo "   $URL  (CSP $([ -n "${NO_CSP:-}" ] && echo off || echo on))"

echo "-- headless Chrome runs (console, network, layout, screenshots)"
"$NODE" "$HERE/run_chrome.mjs" "$URL" "$OUT"
rc=$?
[ $rc -ne 0 ] && status=1

echo "== result: $([ $status = 0 ] && echo PASS || echo FAIL)   shots + report.json in $OUT"
exit $status
