#!/bin/zsh
# one process per state so memory is released between states
S=${0:A:h:h}
cd $S
for st in 1 2 11 12 13 14 15 37 4 7 17 31 38 34 30 35 32 16 6 3 5 19 20 10 36 28 18 21 24 22 8 33 29 23 27 9; do
  python3 -E -P national_scripts/build_gp.py state villages_raw national/geo $st > national/tmp/log_$st.txt 2>&1 || echo "FAILED $st" >> national/tmp/failed.txt
  tail -1 national/tmp/log_$st.txt | cut -c1-200
done
python3 -E -P national_scripts/build_gp.py mgnrega villages_raw national/geo
