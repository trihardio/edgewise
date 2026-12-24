P=.venv/bin/python; H=scripts/research/round21/idx_reports
$P -B $H/build.py && $P -B $H/facts_map.py 5,20,60 2022-12-31 && $P -B $H/design.py 2022 && $P -B $H/div_events.py
