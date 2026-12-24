#!/bin/sh
P=.venv/bin/python; L=scripts/research/round22/idx_dead; H="$P scripts/heavy.py"; export PYTHONPATH=src
$H $P $L/r_neural.py old > $L/data/neural_old.log 2>&1
while ! grep -q ALLDONE $L/data/redo_new.log; do sleep 5; done
$H $P $L/r_neural.py new > $L/data/neural_new.log 2>&1; $H $P $L/r_vote.py new > $L/data/vote_new.log 2>&1
$H $P $L/r_vote.py old lab > /dev/null 2>&1
for v in old new; do for b in leaders10 leaders5 neural10 neural3 vote trend rescue opener events; do $H $P $L/nine.py $v $b > $L/data/nine_${v}_$b.log 2>&1; done; done
