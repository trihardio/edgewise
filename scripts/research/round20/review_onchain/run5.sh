cd "./scripts/research/round20/review_onchain"
../../../../.venv/bin/python -W ignore broad.py 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/broad.txt
