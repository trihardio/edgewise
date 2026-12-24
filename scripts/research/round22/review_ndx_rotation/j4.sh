cd "$(dirname "$0")/../../../.."; R=scripts/research/round22/review_ndx_rotation; export PYTHONDONTWRITEBYTECODE=1
.venv/bin/python $R/labdrop.py > $R/data/labdrop.txt 2>&1
.venv/bin/python $R/ftd2.py > /dev/null 2>$R/data/ftd2_err.txt
.venv/bin/python $R/panel.py > $R/data/panel.txt 2>&1 && .venv/bin/python $R/main.py > $R/data/main.txt 2>&1 && .venv/bin/python $R/compare.py > $R/data/compare.txt 2>&1
.venv/bin/python $R/tests.py a > $R/data/tests_a.txt 2>&1
.venv/bin/python $R/tests.py b > $R/data/tests_b.txt 2>&1
.venv/bin/python $R/tests.py c 7 40 > $R/data/tests_c.txt 2>&1
