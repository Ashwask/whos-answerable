#!/bin/bash
B=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national
O=$B/smartcities/more/raw/$1/$2
python3 -I $B/smartcities_scripts/more/fetch.py "$3" $O ${4:-60}
r=$?
if [ $r = 0 ] && head -c 4 $O | grep -q '%PDF'; then pdftotext -layout $O ${O%.*}.txt 2>/dev/null; echo "PDF->txt $(wc -l < ${O%.*}.txt) lines"; fi
exit $r
