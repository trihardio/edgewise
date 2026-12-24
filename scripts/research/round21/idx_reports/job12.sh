# full rebuild on the complete set of files: the Weekly Report Rank, on every start day (after job11.sh and state.py)
P=.venv/bin/python; H=scripts/research/round21/idx_reports
$P -B $H/final3.py && $P -B $H/trials.py
$P scripts/research/round21/same.py $H/returns_weekly_report_rank.csv
