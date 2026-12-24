cd "$(dirname "$0")"; P=../../../../.venv/bin/python
$P min1.py > data/min1.log 2>&1; $P early.py > data/early.log 2>&1; $P orb.py > data/orb.log 2>&1; $P spread.py > data/spread.log 2>&1
