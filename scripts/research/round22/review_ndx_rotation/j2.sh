cd "$(dirname "$0")/../../../.."; R=scripts/research/round22/review_ndx_rotation
.venv/bin/python $R/panel.py > $R/data/panel.txt 2>&1 && .venv/bin/python $R/engine.py > $R/data/selfcheck.txt 2>&1 && .venv/bin/python $R/main.py > $R/data/main.txt 2>&1
