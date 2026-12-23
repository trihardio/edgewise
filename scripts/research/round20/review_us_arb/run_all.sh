#!/bin/sh
# From the project root: .venv/bin/python scripts/heavy.py sh scripts/research/round20/review_us_arb/run_all.sh
cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P book.py > data/book.txt 2>&1
$P gap.py > data/gap.txt 2>&1
for a in "1 1 past" "2 1 past" "1 2 past"; do $P chain.py $a > "data/chain_$(echo $a | tr ' ' _).txt" 2>&1; done
for a in basic winter blind real luck; do $P stress.py $a > data/stress_$a.txt 2>&1; done
$P final.py > data/final.txt 2>&1
$P now.py > data/now.txt 2>&1
