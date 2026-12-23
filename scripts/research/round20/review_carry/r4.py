"""1. My trades against the lab's, 2025. 2. How full OKX's loan pool was when the lab's trades opened (lendingRate / rate, visible since 14 April 2026)."""
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import rv

O, D = rv.O, rv.D
L0, L1 = rv.lend_table(False), rv.lend_table(True)
U80 = sorted(set(L0) & set(rv.F))
A = rv.build(L0, U80, true_rate=False, fresh=8)
T = []
rv.run(A, 1, 5, 5, 0., .005, trades=T)
m = rv.frame(T, A)
m = m[[x.year == 2025 for x in m.a]].copy()
m["pnl"] = m.net * m.n0
lab = pd.read_parquet(D + "rev_trades_final.parquet")
lab["d"] = lab.a.dt.date
l = lab[lab.a.dt.year == 2025].copy()
l["pnl"] = l.net * 100 * l.w
key = set(zip(l.coin, l.d))
near = [any((c, a + pd.Timedelta(days=k)) in key for k in (-1, 0, 1)) for c, a in zip(m.coin, m.a)]
print("2025 trades: mine", len(m), "sum of weight x net %.1f" % m.pnl.sum(), "| lab", len(l), "%.1f" % l.pnl.sum(), "| mine also in lab", sum(near))
z = m[~np.array(near)].sort_values("pnl", ascending=False)
print("mine, not in lab:", len(z), "%.1f" % z.pnl.sum()); print(z.head(12)[["coin", "a", "b", "n0", "fund", "bor", "gap", "net"]].round(2).to_string(index=False))
mk = set(zip(m.coin, m.a)); ln = l[[not any((c, a + pd.Timedelta(days=k)) in mk for k in (-1, 0, 1)) for c, a in zip(l.coin, l.d)]]
print("lab, not in mine:", len(ln), "%.1f" % ln.pnl.sum(), "; mean weight mine %.2f lab %.2f" % (m.n0.mean(), l.w.mean()))

# the pool
def util(c, t):
    x = L1.get(c)
    if x is None: return np.nan
    x = x[(x.index >= t - pd.Timedelta(hours=2)) & (x.index <= t + pd.Timedelta(hours=1)) & x.rate.notna()]
    return float((x.lend / x.rate).iloc[-1]) if len(x) else np.nan
s = lab[lab.a >= "2026-04-14"].copy()
s["util"] = [util(c, t) for c, t in zip(s.coin, s.a)]
s["pnl"] = s.net * s.w * 100
s["band"] = pd.cut(s.util, [0, .8, .9, .97, .9999, 1.01]).astype(str)
print("lab trades opened since 14 April 2026:", len(s), "| by share of the pool lent out at the hour of entry")
print(s.groupby("band").agg(n=("net", "size"), net=("net", lambda x: round(x.mean() * 100, 2)), account_pct=("pnl", lambda x: round(x.sum(), 2))).to_string())
print(s.sort_values("pnl", ascending=False).head(8)[["coin", "a", "b", "net", "w", "util"]].round(3).to_string(index=False))
# the whole market: how often is the pool empty when the signal fires, and is the curve a utilisation curve?
B = rv.build(L1, sorted(set(L1) & set(rv.F)), true_rate=True)
e = rv.signal(B, 1) - B["known"] / 365
i = rv.IDX >= pd.Timestamp("2026-04-16", tz="UTC")
for lo, hi in ((.002, .003), (.003, .005), (.005, .01), (.01, 1)):
    q = (e >= lo) & (e < hi) & i[:, None] & (B["Pq"] > 5e6) & (B["Sq"] > 1e6) & np.isfinite(B["util"])
    print(f"days with an edge of {lo:.1%} to {hi:.1%} a day: {int(q.sum())}, pool at least 97% lent {np.mean(B['util'][q] >= .97):.0%}, median lent {np.median(B['util'][q]):.2f}")
x = pd.concat([v for v in L1.values()]); x = x[(x.index >= "2026-05-01") & x.rate.notna()]; u = x.lend / x.rate
print("borrow rate by share lent:", {str(k): round(float(v), 3) for k, v in x.rate.groupby(pd.cut(u, [0, .1, .2, .4, .6, .8, .9, .97, 1.01])).median().items()})
