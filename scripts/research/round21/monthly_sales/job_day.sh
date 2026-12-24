cd "$(dirname "$0")"
P=../../../../.venv/bin/python
$P stamps.py > data/stamps.txt; $P build.py > data/build.txt; $P ev.py > data/ev.txt
$P main.py both day > data/main_day.txt 2>&1
$P chain.py both_day both_month > data/chain_day.txt 2>&1
$P evalb.py both_day_old27 both_day_refit both_day_blend both_day_all > data/evalb_day.txt 2>&1
