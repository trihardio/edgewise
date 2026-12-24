#!/bin/sh
# r.sh <script.py> [args]: run through the queue, keep the output in data/<script>.txt, show its first 3.6 KB
H="$(cd "$(dirname "$0")" && pwd)"; s=$1; o="$H/data/$(basename $s .py).txt"; cd "$H/../../../.." && .venv/bin/python scripts/heavy.py .venv/bin/python "scripts/research/round22/ndx_earnings/$@" 2>&1 | grep -v -E "^(Round 22|ndx_st|All labs|paper_gap|IDX labs|heavy)" > "$o"; cut -c1-300 "$o" | head -c 3500
