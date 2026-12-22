"""Random names with the same gate, slots and exits; market exposure; real account growth; half-loss odds."""
import numpy as np, pandas as pd, mysim as m
up = m.uni & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250) & (m.r5 < .2); g = (m.breadth > .4)[:, None]
real = m.str_.copy(); five = dict(slots=5, pyr=1)
for nm, kw in (("ten", {}), ("five", five)):
    for pool, e in (("uptrend near high, gate on", up & g), ("any tradable, gate on", m.uni & g)):
        R = []
        for i in range(60): m.str_ = np.random.default_rng(i).random(real.shape); R.append([*m.stat(m.run(sel=e, **kw)).values()])
        R = np.array(R, float); print(nm, pool, "5/50/95% cagr, sharpe", *[np.round(np.percentile(R[:, i], [5, 50, 95]), 2).tolist() for i in (0, 1)], flush=True)
m.str_ = real
x = pd.read_csv(m.ME.parent / "idx52w/data/jkse.csv", index_col=0, parse_dates=True).close.reindex(m.days, method="ffill").pct_change()
def boot(r, n=4000, L=20, yrs=5):
    v = r.to_numpy(); h = np.random.default_rng(1); st = h.integers(0, len(v) - L, (n, 243 * yrs // L)); q = np.cumprod(1 + v[(st[..., None] + np.arange(L)).reshape(n, -1)], 1); q = np.hstack([np.ones((n, 1)), q]); return round(100 * ((q / np.maximum.accumulate(q, 1)).min(1) < .5).mean(), 1)
b = x["2011":"2026-12-21"]; print("IHSG", *m.stat(b).values())
for f in ("best_40", "single_rule", "five_pyramid"):
    s = pd.read_csv(m.ME / f"returns_rebuilt_{f}.csv", index_col=0, parse_dates=True).ret; k = b.reindex(s.index).fillna(0); be = np.polyfit(k, s, 1); lb = np.polyfit(k.rolling(3).mean().fillna(0), s, 1); mo = lambda z: (1 + z).groupby(z.index.to_period("M")).prod() - 1; bm = np.polyfit(mo(k), mo(s), 1)
    lab = {"best_40": "leaders_rolling", "single_rule": "leaders_single_rule", "five_pyramid": "leaders_five_pyramid"}[f]; L = pd.read_csv(m.ME.parent / f"idx52w/returns_{lab}.csv", index_col=0, parse_dates=True).ret
    print(f, "beta day", round(be[0], 2), "month", round(bm[0], 2), "alpha a year %", round(1200 * bm[1], 1), "| corr with lab", round(s.corr(L), 3), "| half-loss in five years", boot(s), "%", "| up to 2020", m.stat(s[:"2020"]), "| 2021 on", m.stat(s["2021":]))
for q in (1e8, 1e9, 5e9, 2e10): print(f"account Rp {q:.0e}", *[(m.stat(m.run(eq0=q, **kw))["cagr"], m.stat(m.run(eq0=q, **kw))["dd"]) for kw in ({}, five)])
print("account really grows from Rp 100m in 2011", *[m.stat(m.run(grow=True, **kw)) for kw in ({}, five)])
for d in ("2026-12-01", "2026-12-14"): print("from", d, *[round(100 * ((1 + m.run(**kw)[d:"2026-12-21"]).prod() - 1), 1) for kw in ({}, five)], "IHSG", round(100 * ((1 + b[d:]).prod() - 1), 1))
