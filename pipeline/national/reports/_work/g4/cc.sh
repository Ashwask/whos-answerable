#!/bin/bash
# usage: cc.sh < urls ; sequential per call, 1.1s sleep
while read -r u; do [ -z "$u" ] && continue
 out=$(curl -sL -m 40 -A "whos-answerable-civic/0.1 (transparency research)" -r 0-200000 -o /tmp/cc_$$ -w "%{http_code}|%{content_type}|%{url_effective}" "$u") || out="ERR|$?|"
 t=$(head -c 4 /tmp/cc_$$ 2>/dev/null); if [ "$t" = "%PDF" ]; then ti=PDF; else ti=$(python3 -I -c "import re,sys;b=open('/tmp/cc_$$','rb').read();m=re.search(rb'<title[^>]*>(.*?)</title>',b,re.S|re.I);print(m.group(1).decode('utf8','replace').strip()[:70] if m else '')" 2>/dev/null); fi
 echo "$out|$ti :: $u"; sleep 1.1
done
rm -f /tmp/cc_$$
