#!/bin/zsh
# usage: f.sh slug name url [timeout]
B=./work/national
python3 -I $B/smartcities_scripts/more/fetch.py "$3" $B/smartcities/more/raw/$1/$2 ${4:-60}
