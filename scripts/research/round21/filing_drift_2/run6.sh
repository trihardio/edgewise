cd "./scripts/research/round21/filing_drift_2"; P="../../../../.venv/bin/python -W ignore"
if [ "$1" = stress ]; then
$P final.py grid qo s3-2xcost seeds3=1 cost=2; $P final.py grid qo s3-3xcost seeds3=1 cost=3; $P final.py grid qo s3-open2 seeds3=1 oc=2; $P final.py grid qo s3-sameday-close seeds3=1 noopen=1; $P final.py grid qo s3-late1 seeds3=1 late=1; $P final.py grid base s3-nextopen seeds3=1 atopen=1
$P final.py grid qo s3-dv250k seeds3=1 dv=250000; $P final.py grid qo s3-dv1m seeds3=1 dv=1000000; $P final.py grid qo s3-px5 seeds3=1 px=5; $P checks.py hedge qo:3seeds base:3seeds; exit; fi
$P rows.py && $P prtable.py && $P same_filings.py && $P final.py grid two && $P final.py grid two 2xcost cost=2 && $P final.py grid two1 && $P checks.py luck two && $P checks.py hedge two
