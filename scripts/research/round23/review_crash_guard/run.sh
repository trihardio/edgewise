#!/bin/sh
# usage: sh run.sh name   (runs name.py through the queue, output to data/name.txt)
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" && for n in "$@"; do PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/review_crash_guard/$n.py > scripts/research/round23/review_crash_guard/data/$n.txt 2>&1; done
