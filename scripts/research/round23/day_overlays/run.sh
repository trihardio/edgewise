#!/bin/sh
# run.sh <script> [args]: one job through the queue, output to data/<script>.log
cd "$(dirname "$0")/../../../.." && d=scripts/research/round23/day_overlays && s=$1 && shift && .venv/bin/python scripts/heavy.py .venv/bin/python $d/$s.py "$@" 2>&1 | grep -v -E "^ROUND 23|^heavy:" > $d/data/$s.log
