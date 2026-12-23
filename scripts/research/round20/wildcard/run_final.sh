#!/bin/sh
# Final run of the two calendar fades, after the *_dl.sh files have fetched the notices.
cd "$(dirname "$0")"; P=../../../../.venv/bin/python
$P up3.py > data/up3.log 2>&1; $P campfade.py new > data/campfade.log 2>&1; $P fades.py > data/fades.log 2>&1; $P next_events.py > data/next.log 2>&1
