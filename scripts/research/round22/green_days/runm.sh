#!/bin/sh
# the three monthly weight files, one job
cd "$(dirname "$0")/../../../.." && .venv/bin/python scripts/heavy.py sh -c 'for k in calm mid rich; do .venv/bin/python scripts/research/round22/green_days/e14_month.py $k; done > scripts/research/round22/green_days/data/e14.txt 2>&1'
