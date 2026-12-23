cd "./scripts/research/round20/review_onchain"
../../../../.venv/bin/python -W ignore luck2.py $1 $2 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > data/luck2_$1.txt
