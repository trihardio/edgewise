#!/bin/sh
# run.sh script.py [args] -> data/<script>.log, through the queue
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; n=$(basename "$1" .py)${2:+_$2}; d=scripts/research/round23/review_flow_backup
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore "$d/$@" > "$d/data/$n.log" 2>&1; echo "exit $?" >> "$d/data/$n.log"
