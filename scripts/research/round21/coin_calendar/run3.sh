cd "$(dirname "$0")"
Q=../../../../.venv/bin/python
sh run1.sh | cut -c1-300 > data/parse.log
$Q cal1.py > data/cal1.log
$Q list1.py > data/list1.log
$Q up_chk.py > data/up_chk.log
$Q list2.py > data/list2.log
$Q cal2.py 2022 > data/cal2.log
$Q cal3.py > data/cal3.log
