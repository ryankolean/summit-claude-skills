#!/bin/sh
# One command for the weekly run: alert emails or the weekly read -> reviews -> scores -> tracker -> countdown.
# Usage: sh run.sh alerts.json        (alerts.json = the week's Google review alert emails)
#        sh run.sh read.json --full   (read.json = the weekly full-text read of the public Google
#                                      reviews, done in Claude's own cloud browser; see ingest_full.py)
# Run the alerts first and the read second; the tracker matches the same review from both.
# Client settings come from client.json beside this script.
set -e
cd "$(dirname "$0")"
[ -f client.json ] || { echo "No client.json here. Make a kit with new_client.py first."; exit 1; }
IN="$1"; WORK=work; mkdir -p "$WORK"
if [ "$2" = "--full" ]; then python3 ingest_full.py "$IN" --out "$WORK/reviews.json"; else python3 ingest_alerts.py "$IN" --out "$WORK/reviews.json"; fi
python3 scorer.py "$WORK/reviews.json" --profile client.json --out "$WORK/out"
python3 tracker.py add "$WORK/out/results.json"
python3 tracker.py quickdrafts
python3 tracker.py status
