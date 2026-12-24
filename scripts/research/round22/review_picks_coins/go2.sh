R=scripts/research/round22/review_picks_coins
.venv/bin/python -W ignore $R/last.py 2>&1 | tee $R/data/last.py.log
for h in 1 8 12 16 20; do
  export HOUR=$h FWD=fwd_$h.npz
  .venv/bin/python -W ignore $R/fwd.py > $R/data/fwd_$h.log 2>&1
  .venv/bin/python -W ignore $R/last.py hour $h 2>&1 | tee -a $R/data/hours.log
  rm -f $R/data/$FWD
done
