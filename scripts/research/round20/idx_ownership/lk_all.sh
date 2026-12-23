#!/bin/sh
# parse every ownership filing, then the event study and the book, in one place of the queue
cd "$(dirname "$0")/../../../.." && export PYTHONPATH=src && P=.venv/bin/python && R=scripts/research/round20/idx_ownership
for s in lk_parse lk2 lk3 lk4 c1b; do $P $R/$s.py > $R/out/$s.txt 2>&1; echo "$s $? $(date +%H:%M)"; done
