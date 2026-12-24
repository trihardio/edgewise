cd "$(dirname "$0")"
P=../../../../.venv/bin/python
sh run1.sh | cut -c1-300
$P cal1.py > data/cal1.log
$P list1.py > data/list1.log
$P cal2.py 2023 > data/cal2.log
