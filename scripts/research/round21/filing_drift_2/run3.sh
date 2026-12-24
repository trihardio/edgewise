cd "./scripts/research/round21/filing_drift_2"; P=../../../../.venv/bin/python
for v in base qc qo; do $P final.py grid $v; done
$P final.py grid qo 2xcost cost=2
$P final.py grid qo open2 oc=2
$P final.py grid qo dv250k dv=250000
$P final.py grid qo dv1m dv=1000000
$P final.py grid qo px5 px=5
$P final.py grid base 2xcost cost=2
