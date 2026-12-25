#!/bin/sh
cd "$(dirname "$0")/../../../.." || exit 1
P=.venv/bin/python; L=scripts/research/round23/idx_weak
{ $P $L/eyflag.py; for b in rescue events trend leaders10 leaders5 neural10 neural3 vote opener; do $P $L/books2.py $b 40; done; $P $L/pooled2.py; } > $L/out_ey.txt 2>&1
