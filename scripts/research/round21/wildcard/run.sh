#!/bin/zsh
# run.sh a.py b.py : run lab scripts one after another, output to <name>.txt; also whatever todo.txt lists by then (one queue slot, more work)
cd "${0:A:h}"; for f in "$@" $(cat todo.txt 2>/dev/null); do ../../../../.venv/bin/python -W ignore $f > ${f%.py}.txt.part 2>&1; mv ${f%.py}.txt.part ${f%.py}.txt; done; : > todo.txt; echo ran $*
