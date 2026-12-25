#!/bin/sh
# From the project root, through scripts/heavy.py. Needs round 19's macro, round 22's picks_commodities and portfolio folders.
P=.venv/bin/python; L=scripts/research/round23/commodities_2
for s in f_cn0 f_cn0b f_us t_roll lead why fresh luck tc pair micro micro2 robust luck2 shares shares2 shares3 pair2 china_open pair3 last; do $P $L/$s.py > $L/$s.log 2>&1 || echo "$s failed"; done
