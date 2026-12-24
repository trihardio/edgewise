# full rebuild on the complete set of files: the Report Vote Book
set -e
P=.venv/bin/python; H=scripts/research/round21/idx_reports
run() { f=$1; shift; echo "### $f $*"; $P -B $H/$f.py "$@"; }
run build; run missing; run facts_map 5,20,60 > $H/data/map_all.txt; run design 2026; run design2 2026; run chain; run model; run design3; run design4; run final; run design4 luck 10
$P scripts/research/round21/same.py $H/returns_report_vote_book.csv
