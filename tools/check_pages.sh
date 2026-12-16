#!/bin/bash
# Render key pages in headless Chrome; fail if any page is near-empty or reports a JavaScript error.
set -u
PORT=8791
CHROME=$(command -v google-chrome || command -v chromium || echo "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
sleep 2; BAD=0
for r in "" "in/29" "in/33" "states" "find" "sources" "how" "c/mumbai" "t/TN/5eb5845076a3b61f40ba0868" "karnataka" "lgd/d/528" "lgd/b/5940" "lgd/g/42727"; do
  OUT=$("$CHROME" --headless=new --disable-gpu --no-sandbox --virtual-time-budget=9000 --dump-dom "http://127.0.0.1:$PORT/#/$r" 2>/dev/null)
  if [ ${#OUT} -lt 5000 ] || echo "$OUT" | grep -qE 'data-jserr="[^"]+'; then echo "page error: #/$r"; BAD=1; else echo "ok: #/$r"; fi
done
kill $SRV
exit $BAD
