cd "$(dirname "$0")"; P="../../../../../.venv/bin/python -W ignore"; ../../../../.venv/bin/python c7_shape.py; cd lab_shape; export FLOOR=1
$P s1.py 2 8000 1 150 new > /dev/null; $P s1.py 11 12000 1 150 new > /dev/null; $P s1.py 1 12000 1 150 > /dev/null
for lo in 0 3000; do $P bag.py new 2new_150 $lo | grep mean; done; for lo in 0 3000 6000 9000; do $P bag.py new 11new_150 $lo | grep mean; done
for lo in 0 3000 6000 9000; do $P bag.py all 1_150 $lo | grep mean; done
