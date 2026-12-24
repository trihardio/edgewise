#!/bin/sh
# Refit the reviewer's yearly neural nets in one mirror, the same five seed sets in each: nets.sh old|new "tag seed offset scaled" ...
P="$PWD/.venv/bin/python"; M="$PWD/scripts/research/round22/idx_dead/data/mirror/$1/scripts/research/round19/review_ml_idx"; shift; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src"
for a in "$@"; do set -- $a; rm -f "$M/data/pred_$1.npy"; "$P" "$M/nets.py" $a 2>&1 | tail -1 | cut -c1-300; done
