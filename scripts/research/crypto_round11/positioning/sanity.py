"""Bar sanity of the two new sources, by year: empty or zero 5-minute values (Binance metrics), days below the 144-row
floor, values unchanged from the previous day (flat), real gaps (404), Bybit empty or zero rows and buy+sell checks.
Design years only by default (< 2024-07-01); `holdout.py` calls `run(end)` for the later years after the freeze.
Writes sanity_<tag>.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

COLS = ("oi", "oiv", "tta", "ttp", "ls", "tk")


def run(lo: pd.Timestamp, hi: pd.Timestamp, tag: str) -> dict:
    out: dict = {"window": [str(lo.date()), str(hi.date())], "binance": {}, "bybit": {}, "binance_404": {}}
    parts = []
    for f in sorted((lib.MY / "binance_daily").glob("*.parquet")):
        x = pd.read_parquet(f)
        x["d"] = pd.to_datetime(x["day"], utc=True)
        x = x[(x["d"] >= lo) & (x["d"] < hi)].sort_values("d")
        if x.empty:
            continue
        x["sym"] = f.stem
        x["oi_flat"] = x["oi_last"].eq(x["oi_last"].shift(1)) & (x["d"].diff() == pd.Timedelta("1D"))
        x["tta_flat"] = x["tta_last"].eq(x["tta_last"].shift(1)) & (x["d"].diff() == pd.Timedelta("1D"))
        parts.append(x)
    b = pd.concat(parts)
    for y, g in b.groupby(b["d"].dt.year):
        rec = {"coin_days": int(len(g)), "coins": int(g["sym"].nunique()), "rows": int(g["rows"].sum()),
               "days_short_of_288_rows": int((g["rows"] < 288).sum())}
        for c in COLS:
            rec[f"{c}_empty_or_zero_share"] = round(1 - g[f"{c}_n"].sum() / max(g["rows"].sum(), 1), 4)
            rec[f"{c}_days_below_144"] = int((g[f"{c}_n"] < lib.MIN_ROWS).sum())
        rec["oi_last_flat_days"] = int(g["oi_flat"].sum())
        rec["tta_last_flat_days"] = int(g["tta_flat"].sum())
        out["binance"][int(y)] = rec
    miss = lib.MY / "missing.jsonl"
    if miss.exists():
        m = pd.DataFrame([json.loads(s) for s in open(miss)])
        m["d"] = pd.to_datetime(m["day"], utc=True)
        m = m[(m["d"] >= lo) & (m["d"] < hi)]
        out["binance_404"] = {int(y): {"coin_days": int(len(g)), "coins": int(g["sym"].nunique()),
                                       "before_2021-12-01_archive_start": int((g["d"] < pd.Timestamp("2021-12-01", tz="UTC")).sum())}
                              for y, g in m.groupby(m["d"].dt.year)}
    parts = []
    for f in sorted((lib.MY / "bybit").glob("*.parquet")):
        x = pd.read_parquet(f)
        x = x[(x.index >= lo) & (x.index < hi)]
        if x.empty:
            continue
        x = x.assign(sym=f.stem, oi_flat=x["oi"].eq(x["oi"].shift(1)) if "oi" in x else False)
        parts.append(x)
    y = pd.concat(parts)
    for yr, g in y.groupby(y.index.year):
        rec = {"rows": int(len(g)), "coins": int(g["sym"].nunique()),
               "oi_empty_or_zero": int((~(g["oi"] > 0)).sum()) if "oi" in g else None,
               "ratio_empty": int(g["buy"].isna().sum()) if "buy" in g else None,
               "buy_plus_sell_off_by_1pct": int(((g["buy"] + g["sell"] - 1).abs() > 0.01).sum()) if "buy" in g else None,
               "oi_flat_days": int(g["oi_flat"].sum()),
               "timestamps_not_midnight": int((g.index != g.index.floor("D")).sum())}
        out["bybit"][int(yr)] = rec
    f = lib.MY / "bybit_failed.jsonl"
    out["bybit_failed_symbols"] = sum(1 for _ in open(f)) if f.exists() else 0
    (lib.OUT / f"sanity_{tag}.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    o = run(pd.Timestamp("2020-01-01", tz="UTC"), lib.CUT, "design")
    for k in ("binance", "bybit", "binance_404"):
        print(k, json.dumps(o[k])[:900])
