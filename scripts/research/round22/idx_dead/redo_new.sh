#!/bin/sh
# Rebuild everything that depends on the repaired prices
P=.venv/bin/python; L=scripts/research/round22/idx_dead; F='^Round 22 lead|^ndx_stocks|^All labs|^paper_gap|^heavy'; H="$P scripts/heavy.py"; export PYTHONPATH=src
$H $P $L/add2.py; $H $P $L/check.py | head -3; $H $P $L/repair.py; $H sh $L/panels.sh new > $L/data/panels_new.log 2>&1; $H $P $L/table.py > $L/data/table.log 2>&1; $H $P $L/rescue_sig.py > $L/data/rescue_sig.log 2>&1
for q in 0.9 0.85 0.95; do $H $P $L/leaders_grid.py new $q none | tail -1; done; $H sh $L/leaders.sh > $L/data/leaders.log 2>&1; $H $P $L/r_trend.py new > $L/data/trend_new.log 2>&1
for a in "p 1000 0 scaled" "q 2000 1 scaled" "r 3000 2 scaled" "s 4000 3 scaled" "u 5000 4 scaled"; do $H sh $L/nets.sh new "$a"; done
echo ALLDONE
