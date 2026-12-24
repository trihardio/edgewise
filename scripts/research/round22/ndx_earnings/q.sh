#!/bin/sh
# q.sh a.py b.py ...: several short scripts in one place of the queue, output of each in data/<script>.txt
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/../../../.."; for s in "$@"; do .venv/bin/python -W ignore "scripts/research/round22/ndx_earnings/$s" > "$H/data/${s%.py}.txt" 2>&1; done
