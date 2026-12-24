P=.venv/bin/python; H=scripts/research/round21/idx_reports
$P -B $H/build.py && $P -B $H/missing.py && $P -B $H/state.py && $P -B $H/final2.py; $P scripts/research/round21/same.py $H/returns_weekly_report_rank.csv; $P -B $H/trials.py
