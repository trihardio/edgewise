cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P t_esr3.py > out/t_esr3.txt 2>&1; $P phys.py > out/phys.txt 2>&1; echo done $?
