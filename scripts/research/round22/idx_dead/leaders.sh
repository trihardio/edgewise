#!/bin/sh
# Leaders: picks on both tables, then the picked versions with write-downs
P=.venv/bin/python; L=scripts/research/round22/idx_dead; $P $L/r_leaders.py pick
for v in old new; do for w in ${W:-0.5 0.9 1.0 2x}; do for q in 0.85 0.9 0.95; do $P $L/leaders_grid.py $v $q $w picked | tail -1; done; done; done
$P $L/r_leaders.py wd
