#!/bin/bash
UA='whos-answerable-civic/0.1 (transparency research)'
B=${TMPDIR:-/tmp}/chkb_$$
while read u; do [ -z "$u" ] && continue
 rm -f $B
 r=$(curl -s -L -o $B -w '%{http_code}|%{content_type}|%{size_download}|%{url_effective}' -m 45 --max-filesize 40000000 -A "$UA" "$u")
 t=$( [ -s $B ] && python3 -I -c "import re,sys;d=open('$B','rb').read();m=re.search(rb'<title[^>]*>(.*?)</title>',d,re.S|re.I);print(m.group(1).decode('utf8','replace').strip()[:70] if m else d[:8])" 2>/dev/null)
 echo "$r | $u | $t"; sleep 1.1
done
