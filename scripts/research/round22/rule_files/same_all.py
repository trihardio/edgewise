"""Closest book of rounds 19 to 21 for every rule file: correlation of daily and weekly returns, and each file's own numbers on the days both have."""
import sys
from pathlib import Path

import pandas as pd

H = Path(__file__).resolve().parent; RES = H.parents[1]; sys.path.insert(0, str(RES / "round20")); import same as r20  # noqa: E402

books = {}
for p in [p for r in ("round19", "round20", "round21") for p in sorted((RES / r).glob("*/returns_*.csv"))]:
    if not any(s in str(p) for s in r20.SKIP):
        try: books[str(p.relative_to(RES))] = r20.load(p)
        except Exception: pass  # noqa: BLE001, E701
tmp = H / "data/_s.csv"; S = lambda x: (round(100 * float((1 + x).prod() ** (252 / max(len(x), 1)) - 1), 1), round(float(x.mean() / x.std() * 252 ** .5), 2) if x.std() else 0)
def go(name, s):  # noqa: E302
    s = s.dropna(); s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize(); s = s.groupby(level=0).sum(); s.rename("ret").rename_axis("date").to_csv(tmp); t = r20.compare(r20.load(tmp), books).head(1)
    if not len(t): print(name, "nothing to compare"); return
    b = t.iloc[0]; k = [c for c in t.columns if c not in ("daily", "weekly")][0]; q = books[b[k]] if b[k] in books else None; o = ""
    if q is not None: q = q.copy(); q.index = pd.DatetimeIndex(q.index).normalize(); a, c = s.align(q, join="inner"); o = f"same days {a.index[0]:%Y-%m} on: file {S(a)}, book {S(c)}"
    print(name.ljust(40), str(b[k])[:70].ljust(70), "daily", round(float(b.daily), 2), "weekly", round(float(b.weekly), 2), o, flush=True)
for f in ("idx", "coin", "ndx", "delist", "listing", "ict", "v7"):
    d = pd.read_parquet(H / f"data/base_{f}.parquet")
    for c in d: go(f"{f} {c}", d[c]) if f in ("idx", "coin", "ndx", "ict") or c == "file" else None
for p in sys.argv[1:]: go(Path(p).stem, pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0])
