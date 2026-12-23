cd "$(dirname "$0")"; P="../../../../.venv/bin/python -W ignore"
$P phys2.py > out/phys2.txt 2>&1; echo phys2 $?
sed -i '' 's/meat="cold_storage"/meat="cold_storage cattle_on_feed", lme="lme_stocks"/' mix3.py
K=2 $P t_lme.py > out/t_lme.2x.txt 2>&1; K=2 $P t_cof.py > out/t_cof.2x.txt 2>&1; $P mix3.py > out/mix3.txt 2>&1; echo mix3 $?
