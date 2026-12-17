#!/bin/bash
# f.sh slug name url [timeout]
B=./work/national
mkdir -p $B/smartcities/more/raw/$1
python3 -I $B/smartcities_scripts/more/fetch.py "$3" $B/smartcities/more/raw/$1/$2 ${4:-60}
rc=$?
case "$2" in *.pdf) [ -s $B/smartcities/more/raw/$1/$2 ] && pdftotext -layout $B/smartcities/more/raw/$1/$2 2>/dev/null;; esac
exit $rc
