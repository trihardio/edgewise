#!/bin/sh
# every independent bag; already saved ones are skipped
cd "$(dirname "$0")/../../../.."; A=scripts/research/round20/alpha_miner
while read k t lo; do [ -f "$A/data/bag_${k}_${t}_${lo}.npy" ] || .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore $A/bag.py $k $t $lo; done <<L
new 11new_150 0
all 12_150 0
new 11new_150 3000
all 12_150 3000
new 11new_150 6000
all 12_150 6000
new 11new_150 9000
all 12_150 9000
new 2new_150 0
all 1_150 3000
new 2new_150 3000
all 1_150 6000
all 1_150 9000
new 31new_150 0
new 31new_150 3000
new 31new_150 6000
new 31new_150 9000
new 32new_150 0
new 32new_150 3000
new 32new_150 6000
new 32new_150 9000
L
