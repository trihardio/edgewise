#!/bin/sh
# all_books.sh <flags parquet> <kind> <twins> <tag>: every book one after another in one place of the queue
cd "$(dirname "$0")/../../../.." || exit 1
for b in rescue events trend leaders10 leaders5 neural10 neural3 vote opener; do .venv/bin/python scripts/research/round23/idx_weak/books.py $b "$1" "$2" "$3" 2>&1; done > scripts/research/round23/idx_weak/out_books_$4.txt
