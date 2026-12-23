#!/bin/sh
# r.sh script.py [args]: run through the queue from the repo root, keep the log in data/<script>.log
cd "$(dirname "$0")/../../../.." && s=$1; shift; .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round20/idx_regime/$s "$@" > "scripts/research/round20/idx_regime/data/${s%.py}.log" 2>&1
