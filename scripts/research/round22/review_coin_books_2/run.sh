#!/bin/sh
# run.sh script.py [args] -> data/<script>.log, through the queue
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; n=$(basename "$1" .py); d=scripts/research/round22/review_coin_books_2
.venv/bin/python scripts/heavy.py .venv/bin/python "$d/$@" > "$d/data/$n.log" 2>&1; echo "exit $?" >> "$d/data/$n.log"
