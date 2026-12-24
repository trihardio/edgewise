cd "./scripts/research/round21/filing_drift_2"; P=../../../../.venv/bin/python
if [ "$1" = seeds ]; then for v in base qo qc; do $P -W ignore early.py score $v full3; $P -W ignore final.py grid $v 3seeds seeds3=1; done; exit; fi
$P -W ignore rows.py && $P -W ignore prtable.py && $P -W ignore same_filings.py && $P -W ignore books.py pr two two1
