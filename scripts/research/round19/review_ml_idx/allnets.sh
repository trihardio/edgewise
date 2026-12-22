cd "$(dirname "$0")"; PY=../../../../.venv/bin/python
$PY nets.py a 0 0; $PY nets.py b 100 2 s; $PY nets.py c 200 0 s; $PY nets.py d 300 4 s; $PY nets.py e 400 1 s
