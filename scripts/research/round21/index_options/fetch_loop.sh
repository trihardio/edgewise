#!/bin/sh
# usage: fetch_loop.sh <name> <symbols> <days per request> <first> <last> <requests per turn> <frequency>; short parts, so the shared queue moves on between them
cd "$(dirname "$0")/../../../.."; L=scripts/research/round21/index_options/data/$1.log
for i in $(seq 1 60); do .venv/bin/python scripts/heavy.py .venv/bin/python -u scripts/research/round21/index_options/fetch_dolt.py "$@" >> $L 2>&1; grep -q "all done" $L && break; done; tail -2 $L
