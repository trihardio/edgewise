#!/bin/sh
D=scripts/research/round23/us_desk; P=.venv/bin/python
$P $D/cand3.py > $D/data/cand3.txt 2>&1
$P -u $D/ticks.py fd old 60000 > $D/data/ticks_fd_old.log 2>&1
$P -u $D/fetch.py old 300000 sess > $D/data/fetch_olds.log 2>&1
