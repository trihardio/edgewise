P=.venv/bin/python; H=scripts/research/round21/idx_reports
$P -B $H/build.py && $P -B $H/facts_map.py 5,20,60 > $H/data/map_all.txt && $P -B $H/design.py 2026 > /dev/null && $P -B $H/design2.py 2026 > /dev/null && $P -B $H/chain.py && $P -B $H/model.py && $P -B $H/overlay.py
