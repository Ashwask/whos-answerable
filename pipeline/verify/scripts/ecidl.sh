#!/bin/bash
# usage: ecidl.sh <file page url> <outprefix> ; downloads all attached files via ECI old site disclaimer flow
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
P="$1"; O="$2"; CJ="$O.cj"
curl -s -L -A "$UA" -c $CJ -b $CJ -o $O.s1 "${P}?do=download"
C=$(grep -oE "https://old.eci.gov.in/files/file/[^'\"]*confirm=1[^'\"]*" $O.s1 | head -1 | sed 's/&amp;/\&/g')
[ -z "$C" ] && { echo "no confirm"; exit 1; }
sleep 2
curl -s -L -A "$UA" -c $CJ -b $CJ -D $O.h2 -o $O.s2 "$C"
if grep -qi 'content-disposition' $O.h2; then mv $O.s2 $O.f0; file $O.f0; exit 0; fi
python3 -I -c "
import re,html,sys;t=open(sys.argv[1]).read()
for m in re.finditer(r\"href='([^']*r=\d+[^']*)'\",t): print(html.unescape(m.group(1)))" $O.s2 | sort -u > $O.links
cat $O.links; sleep 6; n=0
while read L; do curl -s -L -A "$UA" -c $CJ -b $CJ -D $O.h$n -o $O.f$n "$L"; grep -i disposition $O.h$n; file $O.f$n; n=$((n+1)); sleep 3; done < $O.links
