#!/bin/sh
# Part 1 and 3, run through scripts/heavy.py. $1 = which part
cd "$(dirname "$0")" || exit 1
PY=../../../../.venv/bin/python
case $1 in
mexc) $PY p1_grid.py old old_cap50 old_cap33 old_cap25 mexc > data/p1_a.txt 2>&1 ;;
gm) $PY p1_grid.py gate gm gm_cap60 gm_cap50 gm_cap40 gm_cap33 gm_cap25 gm_binfree old_binfree gm_gap5 old_gap5 gm_cap33_gap5 > data/p1_b.txt 2>&1
    $PY p1_fail.py old old_cap33 mexc gm gm_cap50 gm_cap33 gm_cap25 gm_binfree > data/p1_fail.txt 2>&1 ;;
bin) $PY p1_grid.py old_binfree20 old_binfree25 old_binfree40 old_binfree_gap5 old_2x old_binfree_2x old_late old_binfree_late old_cap33_2x > data/p1_c.txt 2>&1
    $PY p1_fail.py old_binfree old_binfree25 > data/p1_fail2.txt 2>&1; $PY p1_luck.py > data/p1_luck.txt 2>&1 ;;
spread) $PY p1_spread.py spread5 spread5_2x spread5_late spread5_cap33 spread_old mixed mixed_cap33 mixed_2x > data/p1_spread.txt 2>&1 ;;
kucoin) $PY p1_grid.py all > data/p1_d.txt 2>&1 ;;
wide) $PY p3_wide.py > data/p3_wide.txt 2>&1 ;;
esac
