#!/bin/sh
# run.sh x.py [args]: through the queue, output in data/x.txt
cd "$(git rev-parse --show-toplevel)" || exit 1
n=$(basename "$1" .py); f=scripts/research/round23/review_fda_small/$1; shift
PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python "$f" "$@" > "scripts/research/round23/review_fda_small/data/$n.txt" 2>&1
