#!/bin/sh
# sh go.sh run.py base   : one job through the queue, log beside the script
cd "$(dirname "$0")" && PYTHONPATH=../../../../src ../../../../.venv/bin/python "$@" > "$(echo "$*" | tr -d '.' | tr ' ' '_').log" 2>&1; echo "$* exit $?"
