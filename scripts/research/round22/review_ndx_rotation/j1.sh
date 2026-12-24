cd "$(dirname "$0")/../../../.."; R=scripts/research/round22/review_ndx_rotation
.venv/bin/python $R/inv.py > $R/data/inv.txt 2>&1
.venv/bin/python $R/members.py > $R/data/members.txt 2>&1
.venv/bin/python $R/fetch.py > $R/data/fetch.txt 2>&1
