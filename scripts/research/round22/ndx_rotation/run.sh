#!/bin/sh
# run.sh a.py b.py ...: from the lab folder, through the shared queue
cd "$(dirname "$0")/../../../.."; for f in "$@"; do .venv/bin/python scripts/heavy.py .venv/bin/python "scripts/research/round22/ndx_rotation/$f" 2>&1 || exit 1; done
