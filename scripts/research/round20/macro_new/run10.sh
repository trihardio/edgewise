cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P phys.py > out/phys.txt 2>&1; echo phys $?; $P phys2.py > out/phys2.txt 2>&1; echo phys2 $?
$P t_esr.py > out/t_esr10.txt 2>&1; K=2 $P t_esr.py > out/t_esr.2x.txt 2>&1; $P mix3.py > out/mix3.txt 2>&1; echo mix3 $?
