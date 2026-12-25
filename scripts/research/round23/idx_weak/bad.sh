#!/bin/sh
cd "$(dirname "$0")/../../../.." || exit 1
P=.venv/bin/python; L=scripts/research/round23/idx_weak
$P $L/badflags.py > $L/out_badflags.txt 2>&1
for k in badall badsue badey; do $L/all_books.sh badflags.parquet $k 12 $k; done
