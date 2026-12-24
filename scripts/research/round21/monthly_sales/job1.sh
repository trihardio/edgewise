cd "$(dirname "$0")"; P=../../../../.venv/bin/python
$P stamps.py > data/stamps.txt; $P build.py; $P ev.py > data/ev.txt; $P peers.py > data/peers.txt; $P ens.py month > data/ens_month.txt; $P luck.py 40 > data/luck.txt; echo job1 done
