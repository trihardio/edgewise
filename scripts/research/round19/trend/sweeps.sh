#!/bin/bash
cd "$(dirname "$0")"; PY=../../../../.venv/bin/python; export PYTHONPATH=../../../../src
go(){ $PY ../heavy.py $PY sweep.py $1 $2 > data/sw_$1_$2.log 2>&1; }
go spot L; go perp S; go perp L
