cd "$(dirname "$0")"
P=../../../../.venv/bin/python
$P main.py both month > data/main_month.txt 2>&1
$P chain.py both_month > data/chain_month.txt 2>&1
$P evalb.py both_month_old27 both_month_refit both_month_blend both_month_all > data/evalb.txt 2>&1
