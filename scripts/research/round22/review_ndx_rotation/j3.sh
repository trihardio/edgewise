cd "$(dirname "$0")/../../../.."; R=scripts/research/round22/review_ndx_rotation
.venv/bin/python $R/panel.py > $R/data/panel.txt 2>&1 && .venv/bin/python $R/main.py > $R/data/main.txt 2>&1
.venv/bin/python $R/compare.py > $R/data/compare.txt 2>&1
.venv/bin/python $R/tests.py a > $R/data/tests_a.txt 2>&1
.venv/bin/python $R/tests.py b > $R/data/tests_b.txt 2>&1
