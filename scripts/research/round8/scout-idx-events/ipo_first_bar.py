"""Scout round 8: IPO / listing-date counts from the first Yahoo daily bar of each cached IDX stock (data/cache/IDX-*_1d_*.csv).

Prints counts only for listings dated 2018-01-01 or later (earlier years are the holdout window and are not printed), the
5 known-IPO date comparison, how many symbols already stopped trading (survivorship), and how many sessions a listing
has before the 250-bar mark the 52-week strategies need. Writes the listing table (>= 2018) to the results folder.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "data/cache"
OUT = ROOT / "data/results/research/round8/scout-idx-events"
KNOWN = {"GOTO": "2022-04-11", "BUKA": "2021-08-06", "AMMN": "2023-07-07", "BREN": "2023-10-09", "CUAN": "2023-03-08"}  # to be verified


def best_file(sym: str) -> pd.DataFrame | None:
    best = None
    for p in CACHE.glob(f"IDX-{sym}_1d_*.csv"):
        df = pd.read_csv(p, usecols=["time"])
        if best is None or len(df) > len(best):
            best = df
    return best


def main() -> None:
    syms = sorted({re.match(r"IDX-(.+?)_1d_", p.name).group(1) for p in CACHE.glob("IDX-*_1d_*.csv")})
    rows = []
    for s in syms:
        df = best_file(s)
        if df is None or df.empty:
            continue
        t = pd.to_datetime(df["time"], utc=True).dt.tz_localize(None)
        rows.append({"sym": s, "first": t.min().normalize(), "last": t.max().normalize(), "bars": len(t)})
    d = pd.DataFrame(rows)
    print("symbols with a 1d cache file:", len(d), "| latest last bar:", d["last"].max().date())
    stale = d[d["last"] < pd.Timestamp("2026-11-01")]
    print("symbols whose last bar is before 2026-11-01 (stopped / delisted / stale):", len(stale))
    new = d[d["first"] >= pd.Timestamp("2018-01-01")].copy()
    new["yr"] = new["first"].dt.year
    print("listings by first-bar year (>=2018):", new.groupby("yr").size().to_dict())
    print("of those, with < 250 bars now:", int((new["bars"] < 250).sum()), "| reached 250 bars:", int((new["bars"] >= 250).sum()))
    for k, v in KNOWN.items():
        r = d[d.sym == k]
        print(k, "known", v, "| yahoo first bar", None if r.empty else str(r["first"].iloc[0].date()))
    print("pre-2018 first bars not printed (holdout window); symbols with first bar at/after 2009-01-06 but before 2018:",
          int(((d["first"] > pd.Timestamp("2009-01-05")) & (d["first"] < pd.Timestamp("2018-01-01"))).sum()))
    new.drop(columns="yr").to_csv(OUT / "yahoo_first_bar_listings_2018plus.csv", index=False)


if __name__ == "__main__":
    main()
