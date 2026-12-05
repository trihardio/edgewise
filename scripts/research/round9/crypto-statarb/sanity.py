"""Bar sanity before the backtest (design panel only): per year, among perps in the daily top 40 by 30-day quote volume,
count missing days, partial days (< 24 traded hours), days whose first traded hour is not 00:00 (open taken later),
flat days (open == close), zero / non-positive prices, and perp-days without any funding record.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/sanity.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

P = lib.Panel()
p = lib.build_panel()
qv30 = pd.DataFrame(P.QV).rolling(30, min_periods=1).sum().to_numpy()
rank = (-qv30).argsort(axis=1).argsort(axis=1)
top = (rank < 40) & (qv30 > 0)
hours = p["hours"].to_numpy(float)
h0 = p["h0"].to_numpy(float)
rows = {}
for y in sorted(set(P.days.year)):
    m = (P.days.year == y)[:, None] & top
    # a top-40 perp-day; "missing" = no traded hour at all that day although the perp traded before and after
    alive = (np.arange(P.N)[:, None] <= P.last[None, :])
    rows[int(y)] = {"perp_days": int(m.sum()),
                    "missing": int((m & alive & np.isnan(P.C)).sum()),
                    "partial_lt24h": int((m & (hours < 24)).sum()),
                    "open_not_00h": int((m & (h0 == 0)).sum()),
                    "flat_o_eq_c": int((m & (P.O == P.C)).sum()),
                    "nonpos_price": int((m & ((P.O <= 0) | (P.C <= 0))).sum()),
                    "no_funding_record": int((m & ~np.isnan(P.C) & np.isnan(P.F)).sum())}
nofund = [s for s, h in zip(P.syms, P.has_fund) if not h and top[:, P.col[s]].any()]
out = {"by_year": rows, "top40_perps_without_any_funding_file": nofund}
(lib.OUT / "sanity.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
