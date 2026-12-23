"""Why would a quarter's first sessions pay? Foreign net buying by session of the quarter, and the same calendar test on other countries' indexes (idx_links' world.parquet, read only)."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["value", "fbuy", "fsell", "close", "C"]); d = m["C"].index; nb = ((m["fbuy"] - m["fsell"]) * m["close"]).sum(axis=1); v = m["value"].sum(axis=1); q = pd.Series(d.to_period("Q"), d); n = q.groupby(q).cumcount() + 1; left = q.groupby(q).transform("size") - n
z = lambda a: 100 * nb[a].sum() / v[a].sum(); print("foreign net buying, %% of all value: sessions 1-5 %.2f, 6-15 %.2f, 16-45 %.2f, last 10 %.2f, all %.2f" % (z(n <= 5), z((n > 5) & (n <= 15)), z((n > 15) & (n <= 45)), z(left < 10), z(n > 0)))
g = lambda a: (nb[a].groupby(q[a]).sum() / v[a].groupby(q[a]).sum() * 100); x = (g(n <= 15) - g(n > 15)).dropna(); print("gap by quarter t %.1f" % (x.mean() / x.std() * len(x) ** .5)); to = (v[n <= 15].groupby(q[n <= 15]).mean() / v[n > 15].groupby(q[n > 15]).mean()); print("turnover first 15 against rest", to.median().round(2))
w = pd.read_parquet(panel.H.parent / "idx_links/data/world.parquet"); print(w.shape, list(w.columns)[:8], str(w.index[0])[:10])
import glob
t = lambda s: s.mean() / s.std() * len(s) ** .5; T = []
for k in ("^KLSE", "^STI", "^HSI", "EEM", "EWM", "EWZ", "VNM", "THD", "EIDO", "FXI", "SPY", "^AXJO", "EWY", "EPI", "EPHE", "TUR"):
    if k not in w and not (isinstance(w.columns, pd.MultiIndex) and k in w.columns.get_level_values(-1)): continue
    c = (w[k] if k in w else w.xs(k, axis=1, level=-1).iloc[:, 0]).astype(float).dropna(); r = c.pct_change(); qq = pd.Series(c.index.to_period("Q"), c.index); nn = qq.groupby(qq).cumcount() + 1; g = (r[nn <= 15].groupby(qq[nn <= 15]).mean() - r[nn > 15].groupby(qq[nn > 15]).mean()).dropna() * 1500
    T.append((k, len(g), round(g[g.index.year < 2010].mean(), 2), round(g[(g.index.year >= 2010) & (g.index.year < 2020)].mean(), 2), round(g[g.index.year >= 2020].mean(), 2), round(t(g[g.index.year >= 2010]), 1)))
print(pd.DataFrame(T, columns=["index", "quarters", "gap <2010", "gap 2010s", "gap 2020s", "t since 2010"]).to_string(index=False))
