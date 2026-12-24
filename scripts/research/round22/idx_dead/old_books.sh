#!/bin/sh
P=.venv/bin/python; L=scripts/research/round22/idx_dead; H="$P scripts/heavy.py"; export PYTHONPATH=src
$H $P $L/stops.py > $L/data/stops.log 2>&1; $H $P $L/r_neural.py old > $L/data/neural_old.log 2>&1; $H $P $L/r_vote.py old lab > $L/data/vote_oldlab.log 2>&1; $H $P $L/r_vote.py old > $L/data/vote_old.log 2>&1
