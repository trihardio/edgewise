#!/bin/sh
cd "$(dirname "$0")/../../../.."; A=scripts/research/round20/alpha_miner
while read k t lo; do .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore $A/bagnull.py $k $t $lo; done <<L
all 1_150 0
new 11new_150 0
all 12_150 3000
new 2new_150 0
L
