cd "./scripts/research/round20/review_onchain"
P=../../../../.venv/bin/python
$P -W ignore etf.py 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/etf.txt
$P -W ignore drain.py 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/drain.txt
$P -W ignore revise.py > data/revise.txt 2>&1
$P -W ignore timing.py > data/timing.txt 2>&1
$P -W ignore diag_drain.py a 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/diag_a.txt
$P -W ignore diag_drain.py b 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/diag_b.txt
