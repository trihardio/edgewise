cd "$(dirname "$0")"
P=../../../../.venv/bin/python
$P stress.py day all > data/stress_day_all.txt 2>&1
$P stress.py month old27 > data/stress_month_old.txt 2>&1
