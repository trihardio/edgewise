cd "./scripts/research/round20/review_onchain"
P=../../../../.venv/bin/python
$P -W ignore gap.py 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/gap.txt
$P -W ignore diag_etf.py a 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/etf_a.txt
$P -W ignore timing.py > data/timing.txt 2>&1
$P -W ignore pit.py > data/pit.txt 2>&1
$P -W ignore diag_etf.py b 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/etf_b.txt
$P -W ignore diag_etf.py luck 30 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/etf_luck.txt
$P -W ignore diag_drain.py shuffle 20 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/drain_luck.txt
