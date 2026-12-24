#!/bin/sh
# run.sh <script without .py> [args]: through the queue, output in data/<script>.txt without the queue's notices
cd "$(dirname "$0")/../../../.." && n=$1 && shift && .venv/bin/python scripts/heavy.py sh -c ".venv/bin/python scripts/research/round22/green_days/$n.py $* > scripts/research/round22/green_days/data/$n.txt 2>&1"  >/dev/null 2>&1
head -c 3700 scripts/research/round22/green_days/data/$n.txt
