"""Bar and funding sanity on the coins that enter the weekly top-50 universe (design rows only).

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/sanity.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xs  # noqa: E402

D = xs.Data()
reb = D.mondays(xs.FIRST_REB, xs.CUT)
p = pd.read_parquet(xs.r9.OUT / "panel_design.parquet")
hours = p["hours"][D.syms].to_numpy(float)
ever = set()
week_rows = []
for t in reb:
    u = xs.universe(D, int(t), 50)
    ever |= set(u.tolist())
    for c in u:                                      # the week that follows the rebalance
        week_rows.append((int(t), int(c)))
out = {"rebalances": int(len(reb)), "first": str(D.days[reb[0]].date()), "last": str(D.days[reb[-1]].date()),
       "coins_ever_top50": len(ever), "coins_ever_top30": len({int(c) for t in reb for c in xs.universe(D, int(t), 30)})}
yr = {}
for t, c in week_rows:
    y = int(D.days[t].year)
    s = yr.setdefault(y, {"coin_days": 0, "missing_day": 0, "partial_day": 0, "flat_day": 0, "no_funding_record": 0,
                          "no_funding_file": 0})
    for d in range(t, min(t + 7, D.N)):
        s["coin_days"] += 1
        if not np.isfinite(D.O[d, c]):
            s["missing_day"] += 1
            continue
        s["partial_day"] += int(hours[d, c] < 24)
        s["flat_day"] += int(D.O[d, c] == D.C[d, c])
        s["no_funding_record"] += int(not np.isfinite(D.F[d, c]))
    s["no_funding_file"] += int(np.isnan(D.F[:, c]).all())
out["by_year_top50_weeks"] = yr
# funding interval mix among signal records: settlements per day, top-50 coin-days
k = np.array([D.FK[t - 7:t, c].sum() for t, c in week_rows])
out["signal_settlements_7d"] = {"zero": int((k == 0).sum()), "lt7": int((k < 7).sum()), "median": float(np.median(k)),
                                "max": float(k.max())}
out["top50_names_sample"] = sorted(D.syms[c] for c in ever)
xs.dump(out, "sanity.json")
print({k: v for k, v in out.items() if k != "top50_names_sample"})
print(len(out["top50_names_sample"]), " ".join(n[:-4] for n in out["top50_names_sample"])[:1500])
