"""Scout: coverage of data/cache/binance_vision/metrics/<SYM>/<day>.parquet and hourly/metrics_BTCUSDT.parquet (read-only).
Writes data/results/research/crypto_round11/scout/metrics_survey.json and prints the answer.
Fill = value present (not NaN) and not zero; counted per column per calendar year over all cached rows.
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
M = ROOT / "data" / "cache" / "binance_vision" / "metrics"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "scout"

per_sym = {}
rows_y = defaultdict(lambda: defaultdict(int))     # year -> col -> filled rows
nan_y = defaultdict(lambda: defaultdict(int))
tot_y = defaultdict(int)
rows_per_file = []
for d in sorted(M.iterdir()):
    if not d.is_dir():
        continue
    files = sorted(d.glob("*.parquet"))
    days = [f.stem for f in files]
    per_sym[d.name] = {"n_days": len(days), "first": days[0], "last": days[-1]}
    for f in files:
        x = pd.read_parquet(f)
        rows_per_file.append(len(x))
        y = x.index.year.to_numpy()
        for yr in np.unique(y):
            sub = x[y == yr]
            tot_y[int(yr)] += len(sub)
            for c in sub.columns:
                v = sub[c]
                nan_y[int(yr)][c] += int(v.isna().sum())
                rows_y[int(yr)][c] += int(((v != 0) & v.notna()).sum())

n_days = np.array([v["n_days"] for v in per_sym.values()])
res = {
    "n_symbols": len(per_sym),
    "n_files": int(n_days.sum()),
    "days_per_symbol": {"min": int(n_days.min()), "median": float(np.median(n_days)), "max": int(n_days.max())},
    "earliest_day": min(v["first"] for v in per_sym.values()),
    "latest_day": max(v["last"] for v in per_sym.values()),
    "rows_per_file_unique": sorted(set(rows_per_file))[:8],
    "first_year_counts": {},
    "fill_by_year": {},
    "per_symbol": per_sym,
}
fy = defaultdict(int)
ly = defaultdict(int)
for v in per_sym.values():
    fy[v["first"][:4]] += 1
    ly[v["last"][:4]] += 1
res["first_year_counts"], res["last_year_counts"] = dict(fy), dict(ly)
for yr in sorted(tot_y):
    res["fill_by_year"][yr] = {"rows": tot_y[yr], **{c: round(100 * rows_y[yr][c] / tot_y[yr], 1) for c in rows_y[yr]},
                               **{f"{c}_nan": round(100 * nan_y[yr][c] / tot_y[yr], 1) for c in nan_y[yr]}}
# BTC full series
h = pd.read_parquet(ROOT / "data" / "cache" / "binance_vision" / "hourly" / "metrics_BTCUSDT.parquet")
res["hourly_btc"] = {"rows": len(h), "first": str(h.index.min()), "last": str(h.index.max()), "cols": list(h.columns),
                     "fill_nonzero_by_year": {int(yr): {c: round(100 * float(((g[c] != 0) & g[c].notna()).mean()), 1) for c in g.columns}
                                              for yr, g in h.groupby(h.index.year)}}
(OUT / "metrics_survey.json").write_text(json.dumps(res, indent=1))
print({k: v for k, v in res.items() if k not in ("per_symbol", "fill_by_year", "hourly_btc")})
for yr, v in res["fill_by_year"].items():
    print(yr, v)
print("hourly_btc", res["hourly_btc"])
