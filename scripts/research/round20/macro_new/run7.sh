cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
K=2 $P t_esr.py > out/t_esr.2x.txt 2>&1; K=2 $P t_cold.py > out/t_cold.2x.txt 2>&1; K=2 $P t_gasstk.py > out/t_gasstk.2x.txt 2>&1
$P mix3.py > out/mix3.txt 2>&1
