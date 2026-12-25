#!/bin/sh
# all downloads of the old months in a row, after LSE's daily reset at 08:00 local; small jobs, so they give their place in the queue back
D=scripts/research/round23/us_desk; P=.venv/bin/python
while [ "$(date +%H)" = "07" ]; do sleep 5; done; sleep 5
$P $D/peek_ticks.py > $D/data/peek_ticks.txt 2>&1
$P -u $D/ticks.py open old 500000 > $D/data/ticks_open_old.log 2>&1 &
$P -u $D/fetch.py old 700000 > $D/data/fetch_old2.log 2>&1
wait
$P -u $D/fetch.py old 450000 sess > $D/data/fetch_olds.log 2>&1 &
$P -u $D/ticks.py eve old 400000 > $D/data/ticks_eve_old.log 2>&1
wait
