cd "./scripts/research/round20/review_onchain"
P=../../../../.venv/bin/python
$P -W ignore gap_etf.py 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/gap_etf.txt
