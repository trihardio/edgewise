#!/bin/sh
# run a script of this folder through the queue, output in data/<name>.txt
cd "$(git rev-parse --show-toplevel)" && L=scripts/research/round22/review_ndx_earnings && .venv/bin/python scripts/heavy.py .venv/bin/python $L/$1.py $2 $3 > $L/data/$1$2.txt 2>&1
