"""The quarter-start test on other countries' indexes and funds, from idx_links' downloaded files (read only). Gap = first 15 sessions against an average 15 of the rest, %."""
import numpy as np, pandas as pd, panel
t = lambda s: s.mean() / s.std() * len(s) ** .5; T = []
for f in sorted((panel.H.parent / "idx_links/data/world").glob("*.parquet")):
    k = f.stem
    if k not in ("EIDO", "EEM", "EWM", "EWZ", "VNM", "THD", "FXI", "SPY", "QQQ", "_HSI", "_STI", "_KLSE", "000300.SS", "TLK", "MCHI", "EWY", "_JKSE", "_AXJO", "_N225", "_NSEI", "_SET.BK", "D05.SI", "1155.KL"): continue
    d = pd.read_parquet(f); d = d.set_index("date") if "date" in d else d; c = d.get("adj", d["close"]).astype(float).dropna(); r = c.pct_change().clip(-.3, .3); q = pd.Series(c.index.to_period("Q"), c.index); n = q.groupby(q).cumcount() + 1
    a = r[n <= 15].groupby(q[n <= 15]).sum() * 100; g = (a - r[n > 15].groupby(q[n > 15]).mean() * 1500).dropna(); s = lambda lo, hi: g[(g.index.year >= lo) & (g.index.year < hi)].mean()
    T.append((k, c.index[0].year, round(s(1990, 2010), 1), round(s(2010, 2020), 1), round(s(2020, 2027), 1), round(t(g[g.index.year >= 2010]), 1), round(a[a.index.year >= 2010].mean(), 1)))
print(pd.DataFrame(T, columns=["what", "from", "<2010", "2010s", "2020s", "t2010on", "first15"]).to_string(index=False))
