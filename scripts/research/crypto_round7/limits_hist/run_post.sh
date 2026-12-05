#!/bin/sh
# pass 2 (control 2: 200 random non-level limits per plan), then the tables and the demo account
cd "$(dirname "$0")/../../../.." || exit 1
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/ctrl.py swing 1 1.0
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/ctrl.py intraday 24 0.1
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/analyze.py 1 24
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/demo.py 1 24
