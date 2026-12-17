#!/bin/zsh
B=./work/national
python3 -I $B/smartcities_scripts/more/fetch.py "$1" $B/smartcities/more/raw/$2 ${3:-60}
