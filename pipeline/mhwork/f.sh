#!/bin/zsh
B=./work/national
R=$B/smartcities/more/raw/$2
mkdir -p $(dirname $R)
python3 -I $B/smartcities_scripts/more/fetch.py "$1" "$R" ${3:-60}
rc=$?
if [[ $rc == 0 && "$R" == *.pdf && "$(head -c4 $R)" == "%PDF" ]]; then pdftotext -layout "$R" "${R%.pdf}.txt"; fi
exit $rc
