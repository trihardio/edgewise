cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P t_esr3.py > out/t_esr3.txt 2>&1; echo $?; $P phys.py > out/phys.txt 2>&1; echo phys $?; $P phys2.py > out/phys2.txt 2>&1; echo phys2 $?
$P t_esr2.py > out/t_esr2.txt 2>&1; echo $?
