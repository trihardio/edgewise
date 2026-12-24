#!/bin/sh
# Everything in order. Downloads first (f_china.py takes about 90 minutes, one small request at a time), then about 15 minutes of work. Run through scripts/heavy.py.
cd "$(dirname "$0")" || exit 1
P=../../../../.venv/bin/python
sh f_cot.sh && $P f_funds.py && $P f_china.py
for x in look1 sig combo funds west2 chain china cn_test cn_chain west3 "final west" "final world" "final luck 1 25" "final luck 3 40 nocurve" funds_only votes picks corr buylist cn2 repair cutoff nocurve cn_west; do
  set -- $x; s=$1; shift; echo "== $x"; $P "$s.py" "$@" || exit 1
done
$P ../same.py returns_west_mix.csv returns_china_picks.csv returns_west_mix_no_curve.csv
