#!/bin/sh
# r.sh a1 [args] -> runs a1.py through the queue, output in out/a1.txt
n=$1; shift
cd "$(dirname "$0")/../../../.." && .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore "scripts/research/round21/idx_fast_strength/$n.py" "$@" > "scripts/research/round21/idx_fast_strength/out/$n.txt" 2>&1
