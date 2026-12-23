#!/bin/sh
# Rebuild the two survivors from the saved fund panel: sh run_all.sh (from the project root, through scripts/heavy.py)
P=".venv/bin/python -W ignore scripts/research/round20/us_arb"
$P/rebal.py 1 0 && $P/rebal.py 2 0 && $P/rebal.py 1 1 && $P/winter.py && $P/winter2.py && $P/winter3.py
