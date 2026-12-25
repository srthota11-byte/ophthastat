#!/usr/bin/env bash
# The one protected run on a temporary machine, with a copy of its access log kept elsewhere.
#
#   scripts/protected_run.sh <new folder on lasting storage> [--synthetic]
#
# Run it only after the owner's written approval; the gate refuses otherwise. The folder must not
# exist yet: creating it reserves the run, so a second machine that is given the same name stops here.
# docs/PROTECTED_EXECUTION_READINESS.md, sections 13 and 15. Copies hold no patient-level data.
set -u
[ $# -ge 1 ] || { echo "usage: $0 <new folder> [--synthetic]" >&2; exit 2; }
place=$1
shift
read -ra command <<< "${OPHTHASTAT:-uv run --locked ophthastat}"
name=protected
[ "${1:-}" = "--synthetic" ] && name=synthetic
log=governance/${name}_access_log.jsonl

"${command[@]}" confirm preflight "$@" || { echo "Not started: a check fails." >&2; exit 1; }
mkdir "$place" || { echo "Not started: $place exists, so a run may have been started elsewhere." >&2; exit 1; }
{ date -u +%FT%TZ; uname -n; git rev-parse HEAD; } > "$place/started.txt"

keep_log() { [ -f "$log" ] && cp "$log" "$place/log.tmp" && mv "$place/log.tmp" "$place/access_log.jsonl"; }
while true; do keep_log; sleep 0.5; done &
copier=$!
"${command[@]}" confirm run "$@"
code=$?
kill "$copier"
wait "$copier" 2> /dev/null
keep_log
if [ -d results/confirmatory ]; then cp -r results/confirmatory "$place/confirmatory"; fi
{ date -u +%FT%TZ; echo "exit code $code"; } > "$place/finished.txt"
exit "$code"
