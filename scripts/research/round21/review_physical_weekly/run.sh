#!/bin/sh
# run.sh script.py : runs through the queue, output kept in <script>.log
cd "."
D=scripts/research/round21/review_physical_weekly
PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python $D/$1.py > $D/$1.log 2>&1
