#!/bin/sh
# run.sh <script.py> [args]: through the queue, output to data/<script>.txt
cd "$(dirname "$0")/../../../.." && n=$(basename "$1" .py) && s=$1 && shift && .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/fda_small/$s "$@" > scripts/research/round23/fda_small/data/$n.txt 2>&1
