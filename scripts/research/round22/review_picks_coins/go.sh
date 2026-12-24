R=scripts/research/round22/review_picks_coins
for f in "$@"; do echo "== $f"; .venv/bin/python -W ignore $R/$f 2>&1 | tee $R/data/$f.log; done
case "$*" in *base.py*) for f in attack.py shape.py; do echo "== $f"; .venv/bin/python -W ignore $R/$f 2>&1 | tee $R/data/$f.log; done;; esac
