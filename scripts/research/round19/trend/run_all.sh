#!/bin/bash
# Rebuilds the lab in order (about an hour). Run from anywhere.
cd "$(dirname "$0")"; mkdir -p data; PY=../../../../.venv/bin/python; export PYTHONPATH=../../../../src; go(){ $PY ../heavy.py $PY "$@"; }
cc -O3 -shared -fPIC -o data/eng.so eng.c
go build_spot.py; go fetch_dec.py; go fetch_cb.py; go build_cb.py; go build4h.py
go sweep.py spot L; go sweep.py perp S; go sweep.py perp L; go ath_sweep.py perp; go ath_sweep.py spot; go rot.py; go core.py; go srot.py; go rot4h.py
KIND=spot go rot_check.py; for k in spotx perp; do KIND=$k go rot_luck.py 100; done; KIND=cb go rot_luck.py
KIND=spotx go combo.py; go final.py; go off.py; go ath_check.py; go last.py
