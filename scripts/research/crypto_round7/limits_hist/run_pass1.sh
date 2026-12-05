#!/bin/sh
# pass 1 for both kinds (swing: every day; intraday: every 24th hour per coin)
cd "$(dirname "$0")/../../../.." || exit 1
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/gen.py swing 1
.venv/bin/python -I scripts/research/crypto_round7/limits_hist/gen.py intraday 24
