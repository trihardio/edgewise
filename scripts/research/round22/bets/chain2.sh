#!/bin/zsh
# chain2.sh A.py:arg:out B.py::out ... runs lab scripts one after another in one queue place
cd "${0:A:h}"; for x in "$@"; do IFS=: read -r f a o <<< "$x"; ../../../../.venv/bin/python -W ignore -u $f $a > $o.txt.part 2>&1; mv $o.txt.part $o.txt; done
