#!/bin/sh
# run.sh a.py b.py ...: runs lab scripts through the queue, output in data/<name>.txt
cd "$(dirname "$0")" && R=../../../.. && for f in "$@"; do $R/.venv/bin/python $R/scripts/heavy.py $R/.venv/bin/python "$f" > "data/${f%.py}.txt" 2>&1; done
