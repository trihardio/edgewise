cd "./scripts/research/round21/filing_drift_2"; P=../../../../.venv/bin/python
[ "$1" = first ] && $P final.py grid base atopen atopen=1
$P rows.py && $P prtable.py && $P books.py pr:full && $P final.py grid pr && $P final.py grid pr 2xcost cost=2 && $P final.py grid pr open2 oc=2
