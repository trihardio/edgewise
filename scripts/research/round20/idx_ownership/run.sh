#!/bin/sh
# run.sh name: queue one script of this lab, output to out/name.txt
cd "$(dirname "$0")/../../../.." && PYTHONPATH=src .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round20/idx_ownership/$1.py > scripts/research/round20/idx_ownership/out/$1.txt 2>&1
