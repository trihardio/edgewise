"""Correlation of the world sleeves with the Crypto Flow Book, the IDX 52w v10 book and IHSG, and what a mix would have done."""
import numpy as np, pandas as pd
import lib as L
w = pd.read_csv(L.HERE / "out/sleeve_daily.csv", index_col=0, parse_dates=True)[:"2026-11-27"]
p = pd.read_csv(L.HERE.parent / "portfolio/daily.csv", index_col=0, parse_dates=True); p.index = p.index.tz_localize(None).normalize()
print("Flow Book by year % (sealed file says 33.9 / 33.4 / 18.0):", {int(k): round(100 * v, 1) for k, v in p.flow["2024":].groupby(p["2024":].index.year).sum().items()})
j = pd.read_parquet(L.HERE / "cache/sealed_AdjClose.parquet")["^JKSE"].dropna().pct_change()
o = pd.DataFrame({"flow": p.flow, "v10": p.v10, "IHSG": j})
rows = {}
for freq in ("daily", "weekly", "monthly"):
    a, b = w, o
    if freq != "daily":
        f = {"weekly": "W-FRI", "monthly": "ME"}[freq]; a, b = w.resample(f).sum(), o.resample(f).sum(min_count=1)
    rows[freq] = {f"{s}~{c}": round(a[s].corr(b[c]), 2) for s in ("F1", "LS") for c in o}
t = pd.DataFrame(rows).T; t.to_csv(L.HERE / "out/corr.csv"); print(t.to_string())
fl = p.flow["2024":]
f1 = w.F1.reindex(fl.index).fillna(0); ls = w.LS.reindex(fl.index).fillna(0)
def s365(y): e = (1 + y).cumprod(); return f"sharpe {y.mean() / y.std() * 365 ** .5:.2f}, {y.mean() * 36500:.1f}%/yr, dd {100 * (1 - e / e.cummax()).max():.1f}%"
for nm, y in (("Flow Book 2024-26", fl), ("Flow Book + F1 at 10%", fl + f1), ("Flow Book + long-short trend", fl + ls)):
    print(nm, s365(y))
