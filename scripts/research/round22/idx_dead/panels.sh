#!/bin/sh
# Rebuild the reviewers' tables in one mirror from its raw cache: sh panels.sh old|new
set -e
P="$PWD/.venv/bin/python"; M="$PWD/scripts/research/round22/idx_dead/data/mirror/$1/scripts/research"; export PYTHONDONTWRITEBYTECODE=1
for x in "round19/review_idx52w/panel.py" "round19/review_ml_idx/panel.py" "round19/review_ml_idx/feats.py" "round19/review_rescue_stocks/panel.py splice" "round20/review_idx_improve/panel.py"; do set -- $x; echo "== $x"; (cd "$(dirname "$M/$1")" && PYTHONPATH="$OLDPWD/src" "$P" "$M/$1" $2 2>&1 | tail -4 | cut -c1-600); done
