"""Hourly matrix panel (float32, one parquet a field, columns = exchange:symbol). Default: bars before the seal only.

  python build.py            -> cache/d_<field>.parquet, 2020-01..2023-12 (design)
  python build.py sealed     -> cache/s_<field>.parquet, 2023-10..2026-11 (warm-up from 2023-10); only after FREEZE.md exists
`fund` = funding a long pays while holding the bar that starts at t: stamps in (t, t+1h] (a stamp at the entry time is not paid).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "round16/p2_crypto"))
import lib  # noqa: E402

SEAL = pd.Timestamp("2024-01-01", tz="UTC")
FIELDS = ["open", "high", "low", "close", "quote_volume", "taker"]


def build(tag, a, b):
    u = lib.universe()
    u = u[u.use_series & ~u.not_a_coin & (u.exclude_suggested != True)]  # noqa: E712
    u = u[pd.to_datetime(u.first_traded_bar, utc=True) < b]
    u = u[pd.to_datetime(u.last_traded_bar, utc=True) >= a]
    idx = pd.date_range(a, b, freq="h", inclusive="left")
    keys, out = [], {k: [] for k in FIELDS + ["fund"]}
    for r in u.itertuples():
        p = lib.P2D / r.exchange / "1h" / f"{r.symbol}.parquet"
        if not p.exists():
            continue
        d = pd.read_parquet(p, columns=FIELDS, filters=[("time", ">=", a), ("time", "<", b)])
        d = d[(d.index >= pd.Timestamp(r.first_traded_bar)) & (d.index <= pd.Timestamp(r.last_traded_bar))]
        if len(d) < 24 * 45:
            continue
        d = d[~d.index.duplicated()].reindex(idx)
        keys.append(f"{r.exchange}:{r.symbol}")
        for k in FIELDS:
            out[k].append(d[k].to_numpy(np.float32))
        f = lib.funding(r.exchange, r.symbol)
        if f is None:
            f = lib.fallback_funding(a, b)
        f = f[(f.index >= a) & (f.index <= b)]
        t = pd.DatetimeIndex(f.index).round("min")
        g = pd.Series(f.to_numpy(float)).groupby((t - pd.Timedelta(minutes=1)).floor("h")).sum()
        out["fund"].append(g.reindex(idx).to_numpy(np.float32))
    for k, v in out.items():
        pd.DataFrame(np.column_stack(v), index=idx, columns=keys).to_parquet(HERE / f"cache/{tag}_{k}.parquet")
    print(tag, len(keys), "series", len(idx), "hours; dead inside:", int((np.isnan(np.column_stack([x[-1:] for x in out["close"]]))).sum()))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sealed":
        assert (HERE / "FREEZE.md").exists(), "write FREEZE.md first"
        build("s", pd.Timestamp("2023-10-01", tz="UTC"), lib.PANEL_END)
    else:
        build("d", pd.Timestamp("2020-01-01", tz="UTC"), SEAL)
