cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P t_esr3.py > out/t_esr3.txt 2>&1; echo esr3 $?; $P phys.py > out/phys.txt 2>&1; echo phys $?; $P phys2.py > out/phys2.txt 2>&1; echo phys2 $?
$P t_esr2.py > out/t_esr2.txt 2>&1; echo esr2 $?
cd ../../../..; for f in physical_book export_crops; do .venv/bin/python scripts/research/round20/same.py scripts/research/round20/macro_new/returns_$f.csv; done > scripts/research/round20/macro_new/out/same.txt 2>&1
