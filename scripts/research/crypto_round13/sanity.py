"""Round 13 W4 bar sanity (BRIEF_COMMON method 2) on the 1m perp bars and funding, plus the event-timing check:
quote volume in the release minute against the same New York minute on non-event weekdays (volume only, no returns).

  .venv/bin/python -I scripts/research/crypto_round13/sanity.py
Writes data/results/research/crypto_round13/sanity.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import CACHE, OUT, SHARED, SYMS  # noqa: E402

NY = "America/New_York"


def bars_sanity(sym: str) -> dict:
    df = pd.read_parquet(CACHE / "perp_1m" / f"{sym}.parquet")
    out = {}
    full = pd.date_range(df.index[0], df.index[-1], freq="1min")
    miss = full.difference(df.index)
    for y, g in df.groupby(df.index.year):
        r = g["close"].pct_change().abs()
        out[int(y)] = {
            "bars": int(len(g)), "missing_min": int((miss.year == y).sum()),
            "zero_vol_pct": round(float((g["volume"] <= 0).mean() * 100), 3),
            "flat_hl_pct": round(float((g["high"] == g["low"]).mean() * 100), 3),
            "o_eq_c_pct": round(float((g["open"] == g["close"]).mean() * 100), 3),
            "bad_price": int(((g[["open", "high", "low", "close"]] <= 0) | g[["open", "high", "low", "close"]].isna()).any(axis=1).sum()),
            "hl_violations": int(((g["high"] < g[["open", "close"]].max(axis=1)) | (g["low"] > g[["open", "close"]].min(axis=1))).sum()),
            "moves_gt_3pct": int((r > 0.03).sum()), "dup_stamps": int(g.index.duplicated().sum())}
    zero = df[df["volume"] <= 0]
    out["zero_volume_runs"] = [str(t) for t in zero.index[:: max(1, len(zero) // 10)][:10]]
    return out


def funding_sanity(sym: str) -> dict:
    f = pd.read_parquet(SHARED / "funding" / f"{sym}.parquet")["rate"]
    f2 = pd.read_parquet(CACHE / "funding" / f"{sym}.parquet")["rate"]
    f = pd.concat([f, f2[f2.index > f.index.max()]]).sort_index()
    gaps = f.index.to_series().diff().dt.total_seconds().div(3600)
    return {"n": int(len(f)), "first": str(f.index[0]), "last": str(f.index[-1]),
            "gaps_over_9h": int((gaps > 9).sum()), "abs_ge_3bp_pct": round(float((f.abs() >= 0.0003).mean() * 100), 2),
            "abs_ge_5bp_pct": round(float((f.abs() >= 0.0005).mean() * 100), 2),
            "by_year_ge_3bp": {int(y): int(n) for y, n in (f.abs() >= 0.0003).groupby(f.index.year).sum().items()}}


def timing(sym: str) -> dict:
    """Release-minute quote volume / median of the same NY minute on non-event weekdays within +-30 days."""
    ev = pd.read_csv(OUT / "events.csv")
    ev["t_utc"] = pd.to_datetime(ev["t_utc"], utc=True)
    df = pd.read_parquet(CACHE / "perp_1m" / f"{sym}.parquet", columns=["quote_volume"])
    qv = df["quote_volume"]
    ev_days = set(pd.to_datetime(ev["date"]).dt.date)
    rows = []
    for r in ev.itertuples():
        loc = r.t_utc.tz_convert(NY)
        if r.t_utc not in qv.index:
            continue
        ref = []
        for k in range(-30, 31):
            d = loc + pd.Timedelta(days=k)
            if k == 0 or d.weekday() >= 5 or d.date() in ev_days:
                continue
            t = pd.Timestamp(f"{d.date()} {loc:%H:%M}").tz_localize(NY).tz_convert("UTC")
            if t in qv.index:
                ref.append(qv[t])
        if ref:
            rows.append({"kind": r.kind, "date": r.date, "ratio": float(qv[r.t_utc] / max(np.median(ref), 1.0))})
    t = pd.DataFrame(rows)
    low = t[t["ratio"] < 2].sort_values("ratio")
    return {"events": int(len(t)), "median_ratio_by_kind": t.groupby("kind")["ratio"].median().round(1).to_dict(),
            "share_ratio_ge2_by_kind": t.groupby("kind")["ratio"].apply(lambda x: round(float((x >= 2).mean()), 3)).to_dict(),
            "below_2": low.head(25).to_dict("records")}


if __name__ == "__main__":
    res = {s: {"bars": bars_sanity(s), "funding": funding_sanity(s)} for s in SYMS}
    if (OUT / "events.csv").exists():
        for s in SYMS:
            res[s]["timing"] = timing(s)
    (OUT / "sanity.json").write_text(json.dumps(res, indent=1, default=str))
    for s in SYMS:
        b = res[s]["bars"]
        print(s, {y: (v["missing_min"], v["zero_vol_pct"], v["flat_hl_pct"], v["bad_price"], v["hl_violations"], v["moves_gt_3pct"])
                  for y, v in b.items() if isinstance(y, int)})
        print(s, "funding", {k: v for k, v in res[s]["funding"].items() if k != "by_year_ge_3bp"})
        if "timing" in res[s]:
            tm = res[s]["timing"]
            print(s, "timing", tm["events"], tm["median_ratio_by_kind"], tm["share_ratio_ge2_by_kind"], "n<2:", len(tm["below_2"]))
