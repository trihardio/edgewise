#!/bin/sh
# run a script of this lab through the heavy queue: ./q.sh name.py args
cd "$(dirname "$0")/../../../.." && PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4 .venv/bin/python scripts/heavy.py .venv/bin/python -u "scripts/research/round22/idx_books_2/$@" 2>&1 | grep -v "^Round 22 lead\|^ndx_stocks_in_play:\|^All labs:\|^paper_gap, \|^heavy:"
