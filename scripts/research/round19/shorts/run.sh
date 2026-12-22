#!/bin/bash
# usage: ./run.sh script.py [args]
cd "$(dirname "$0")" && PYTHONPATH=../../../../src exec ../../../../.venv/bin/python ../heavy.py ../../../../.venv/bin/python "$@"
