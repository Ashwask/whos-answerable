#!/bin/bash
# usage: get.sh URL OUTNAME  -> saves to ministers2_work/dl/OUTNAME, prints text (html stripped / pdftotext) to stdout (first 400 lines unless N set)
W=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/ministers2_work
URL="$1"; OUT="$W/dl/$2"; N=${N:-400}
HOST=$(echo "$URL" | awk -F/ '{print $3}')
LOCK="$W/hostlock/$HOST"
# 1 req/sec/host: wait until lockfile mtime older than 1.2s
while [ -f "$LOCK" ]; do
  age=$(python3 -c "import os,time;print(time.time()-os.path.getmtime('$LOCK'))")
  python3 -c "import sys;sys.exit(0 if $age>1.2 else 1)" && break
  sleep 0.5
done
touch "$LOCK"
code=$(curl -sS -L --max-time 60 -A "whos-answerable-civic/0.1 (transparency research)" -o "$OUT" -w '%{http_code} %{content_type} %{url_effective}' "$URL")
echo "HTTP $code" >&2
if file "$OUT" | grep -q PDF; then pdftotext -layout "$OUT" - 2>/dev/null | head -n $N
else python3 -I $W/tools/txt.py "$OUT" | head -n $N; fi
