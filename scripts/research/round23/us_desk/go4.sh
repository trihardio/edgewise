#!/bin/sh
D=scripts/research/round23/us_desk; P=.venv/bin/python
$P $D/cand4.py > $D/data/cand4.txt 2>&1
$P -u $D/ticks.py sh new 60000 > $D/data/ticks_sh_new.log 2>&1
$P -u $D/ticks.py sh old 60000 > $D/data/ticks_sh_old.log 2>&1
