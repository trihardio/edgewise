#!/bin/sh
# other seeds for the luck of a refit: fits_seeds.sh <old|new> <full|drop> <first seed>
for h in 10 21 42; do .venv/bin/python scripts/research/round22/review_us_dead/fit.py "$1" "$2" $h 3 $3 > "scripts/research/round22/review_us_dead/data/fit_$1_$2_$h_$3.txt" 2>&1; done
