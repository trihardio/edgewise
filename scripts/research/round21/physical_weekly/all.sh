# every step in order; run through scripts/heavy.py from the repo root
cd "$(dirname "$0")"; P=../../../../.venv/bin/python; rm -f trials.csv; mkdir -p logs
for s in crops crops2 roll book "others" oil "grow hatch" "grow prog" spreads curve book2 starts farm fert farm_book check2 firstprint; do set -- $s; $P $1.py $2 > logs/$1$2.log 2>&1; done
