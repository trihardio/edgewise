cd "./scripts/research/round21/filing_drift_2"; P=../../../../.venv/bin/python
rm -f data/ev_*.npz data/sc_*.npz
$P early.py times && $P check_times.py && $P early.py build base qc qo pc po && for v in base qc qo pc po; do $P early.py score $v full && $P books.py $v:full; done
