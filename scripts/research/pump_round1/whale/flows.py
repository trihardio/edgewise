"""Stage 2 (mechanics, no returns): whale, retail, open-interest and funding readings at each event's decision bars.

For an event at bar t0 (open time) and a wait offset w = 0..12, the decision is at the close of bar t0 + w, time
C = t0 + (w + 1) h. Readings follow lib.asof (row stamped T used only from T + 5 min; NaN with no row in the 30 min
before). Ratios <= 0 are treated as missing.
  W  = sum_toptrader_long_short_ratio  (top traders' long/short POSITION ratio, the whale read)
  A  = count_long_short_ratio           (all accounts' long/short ratio, the retail read)
  OI = sum_open_interest                (open interest in coins, so a price move alone does not change it)
  dX{L} = X(C) / X(C - L h) - 1, L in {4, 24}
  lead (w = 0 only, for P2): lX{L} = X(t0) / X(t0 - L h) - 1, L in {12, 24}, ending at the event bar's OPEN
  fund = 100 x sum of real funding settlements stamped in [C - 8 h, C)   (= the DSL's funding(1/3))
Writes OUT/flows.parquet and prints data-quality counts.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

H = 3600 * 10**9
COLS = {"W": "sum_toptrader_long_short_ratio", "A": "count_long_short_ratio", "OI": "sum_open_interest"}
WMAX = 12


def main() -> None:
    E = pd.read_parquet(lib.OUT / "events.parquet").reset_index(names="eid")
    out, dq = [], []
    for s, g in E.groupby("sym"):
        m = lib.metrics(s)
        fr = lib.funding(s)
        t0 = g["t"].dt.as_unit("ns").astype("int64").to_numpy()
        if m is not None:
            for c in COLS.values():
                m.loc[m[c] <= 0, c] = np.nan
            dq.append({"sym": s, "rows": len(m), **{f"nan_{k}": int(m[c].isna().sum()) for k, c in COLS.items()},
                       "days": int(m.index.normalize().nunique())})
        for w in range(WMAX + 1):
            C = t0 + (w + 1) * H
            rec = pd.DataFrame({"eid": g["eid"].to_numpy(), "w": w})
            for k, c in COLS.items():
                if m is None:
                    for L in (4, 24):
                        rec[f"d{k}{L}"] = np.nan
                    continue
                now = lib.asof(m, c, C)
                for L in (4, 24):
                    rec[f"d{k}{L}"] = now / lib.asof(m, c, C - L * H) - 1
                if w == 0:
                    o = lib.asof(m, c, t0)
                    for L in (12, 24):
                        rec[f"l{k}{L}"] = o / lib.asof(m, c, t0 - L * H) - 1
            if fr is not None and len(fr):
                ft = fr.index.as_unit("ns").asi8
                cum = np.r_[0.0, np.cumsum(fr.to_numpy())]
                hi = np.searchsorted(ft, C, side="left")
                lo = np.searchsorted(ft, C - 8 * H, side="left")
                rec["fund"] = np.where(C - 8 * H >= ft[0], 100 * (cum[hi] - cum[lo]), np.nan)
            else:
                rec["fund"] = np.nan
            out.append(rec)
    F = pd.concat(out, ignore_index=True)
    F.to_parquet(lib.OUT / "flows.parquet")
    D = pd.DataFrame(dq)
    D.to_csv(lib.OUT / "metrics_quality.csv", index=False)
    j = F[F.w == 0].merge(E[["eid", "kind", "set"]], on="eid")
    cov = j.assign(ok=j["dW24"].notna() & j["dA24"].notna() & j["dOI24"].notna()).groupby(["kind", "set"])["ok"]
    print("coverage of 24h readings at w=0 (share, n):")
    print(pd.concat([cov.mean().round(3), cov.size()], axis=1).to_string())
    print("metrics rows", int(D["rows"].sum()), "NaN-or-zero W/A/OI", int(D["nan_W"].sum()), int(D["nan_A"].sum()),
          int(D["nan_OI"].sum()), "coins", len(D))


if __name__ == "__main__":
    main()
