#!/bin/sh
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; d=scripts/research/round22/review_coin_books_2
for f in lean_all_exchanges_all_coins lean_two_accounts_in_one_all_coins crowd_fade_rebuilt; do echo "== $f"; .venv/bin/python scripts/research/round22/same.py $d/returns_$f.csv | head -7; done > $d/data/same.log 2>&1; echo "exit $?" >> $d/data/same.log
