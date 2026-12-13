#!/bin/bash
# f.sh slug name url [timeout]
B=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national
mkdir -p $B/smartcities/more/raw/$1
python3 -I $B/smartcities_scripts/more/fetch.py "$3" $B/smartcities/more/raw/$1/$2 ${4:-60}
rc=$?
case "$2" in *.pdf) [ -s $B/smartcities/more/raw/$1/$2 ] && pdftotext -layout $B/smartcities/more/raw/$1/$2 2>/dev/null;; esac
exit $rc
