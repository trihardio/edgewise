#!/bin/sh
# Two copies of the reviewers' IDX code (copy-on-write, no extra disk), each with its own raw price cache, so nothing in rounds 14 to 21 is written to.
# old: raw prices as rounds 19 to 21 had them. new: the same plus the 117 repaired names. repair.py writes the new cache.
set -e
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"; R="$ROOT/scripts/research"; H="$R/round22/idx_dead"
for v in old new; do
  M="$H/data/mirror/$v"; S="$M/scripts/research"
  mkdir -p "$S/round14/w1_idx_bear" "$S/round18/idx_new" "$S/round19" "$S/round20" "$S/round21" "$M/data/cache/brief"
  cp -Rc "$R/round14/w1_idx_bear/cache" "$S/round14/w1_idx_bear/"
  cp -Rc "$R/round18/idx_new/cache" "$S/round18/idx_new/"
  cp -c "$ROOT/data/cache/brief/idx_official.parquet" "$M/data/cache/brief/"
  cp -c "$ROOT"/data/cache/IDX-COMPOSITE_1d_1c2efdffc4e3.csv "$ROOT"/data/cache/IDX-COMPOSITE_1d_ec0b9e03d7fa.csv "$M/data/cache/"
  for d in review_idx52w review_ml_idx review_rescue_stocks review_events idx52w ml_idx rescue_stocks events; do cp -Rc "$R/round19/$d" "$S/round19/"; done
  mkdir -p "$S/round19/ml_crypto/data"; [ -d "$R/round19/ml_crypto/data/pylib" ] && cp -Rc "$R/round19/ml_crypto/data/pylib" "$S/round19/ml_crypto/data/"
  for d in review_idx_improve review_idx_ownership; do cp -Rc "$R/round20/$d" "$S/round20/"; done
  cp -Rc "$R/round21/vetoes" "$S/round21/"
done
du -sh "$H/data/mirror"
