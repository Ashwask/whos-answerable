#!/bin/zsh
# usage: f.sh slug name url [timeout]
B=/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national
python3 -I $B/smartcities_scripts/more/fetch.py "$3" $B/smartcities/more/raw/$1/$2 ${4:-60}
