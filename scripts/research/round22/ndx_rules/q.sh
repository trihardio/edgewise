#!/bin/sh
# queue helper: ./q.sh name script args... -> data/name.txt
cd "$(dirname "$0")/../../../.." && n=$1 && shift && .venv/bin/python scripts/heavy.py sh -c "cd scripts/research/round22/ndx_rules && ../../../../.venv/bin/python -W ignore $*" 2>&1 | grep -v '^All\|^Round\|^ndx_\|^IDX\|^US labs\|^paper\|^heavy' > scripts/research/round22/ndx_rules/data/$n.txt
