#!/bin/sh
# run_all.sh idx | other | short : the lab's jobs in order; run from the project root through scripts/heavy.py
D=scripts/research/round22/rule_files; export PYTHONPATH=src; P=.venv/bin/python
if [ "$1" = idx ]; then
  $P $D/idx_base.py > $D/base_idx.log 2>&1
  $P $D/idx_grid.py $(ls strategies/idx-*.yaml | xargs -n1 basename | sed 's/.yaml//' | grep -v intraday) > $D/grid.log 2>&1
  $P $D/chain.py idx > $D/chain_idx.log 2>&1
  $P $D/idx2.py > $D/idx2.log 2>&1
  $P $D/parity.py > $D/parity.log 2>&1
fi
if [ "$1" = other ]; then
  $P $D/coin.py > $D/coin.log 2>&1; $P $D/chain.py crypto > $D/chain_crypto.log 2>&1
  $P $D/ndx.py > $D/ndx.log 2>&1; $P $D/chain.py nasdaq > $D/chain_nasdaq.log 2>&1
fi
