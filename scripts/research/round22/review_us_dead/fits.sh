#!/bin/sh
# refits for one table and fact set: fits.sh <old|new> <full|drop>, run from the project root through scripts/heavy.py
for h in 10 21 42; do .venv/bin/python scripts/research/round22/review_us_dead/fit.py "$1" "$2" $h 3 > "scripts/research/round22/review_us_dead/data/fit_$1_$2_$h.txt" 2>&1; done
