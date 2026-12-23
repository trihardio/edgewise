#!/bin/sh
# r.sh e2  -> runs e2.py through the queue, output in out/e2.txt
cd "$(dirname "$0")/../../../.." && .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore "scripts/research/round20/idx_improve/$1.py" > "scripts/research/round20/idx_improve/out/$1.txt" 2>&1
