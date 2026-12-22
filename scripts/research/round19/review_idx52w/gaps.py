"""What explains my lower numbers: ATR smoothing, limit rule, path luck. Then dead names, big winners, missing one signal in ten."""
import numpy as np, pandas as pd, mysim as m
def go(nm, **k):
    tr = []; s = m.run(trades=tr, **k); print(nm, *(float(x) for x in m.stat(s).values()), len(tr), *m.years(s).values(), flush=True); return s, pd.DataFrame(tr, columns="i o n r pnl w".split())
five = dict(slots=5, pyr=1); s0, T0 = go("mine"); s5, T5 = go("five", **five)

B = m.A14, m.A22; m.A14, m.A22 = m.mean(m.tr, 14), m.mean(m.tr, 22); go("simple-average ATR"); go("  five", **five); m.A14, m.A22 = B
for c in (2., 3.): go(f"  Wilder, cost x{c:.0f}", cost=c); go(f"  five, cost x{c:.0f}", cost=c, **five)
go("  Wilder, VWAP fills", fill="vwap"); go("  five", fill="vwap", **five)
ent = m.uni & (m.prk >= .9) & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250) & (m.r5 < .2) & (m.breadth > .4)[:, None]
for nm, kw in (("ten", {}), ("five", five)):
    R = []
    for i in range(60):
        g = np.random.default_rng(i); R.append([*m.stat(m.run(sel=ent & (g.random(ent.shape) > .1), **kw)).values()])
    R = np.array(R, float); print(nm, "miss one signal in ten, 60 runs: 5/50/95% cagr, sharpe, dd", *[np.round(np.percentile(R[:, i], [5, 50, 95]), 2).tolist() for i in range(3)], flush=True)
last = m.alive[-1] & (m.T[-60:].any(0)); dead = ~last; print("names dead or not trading at the end", int(dead[m.uni.any(0)].sum()), "of", int(m.uni.any(0).sum()))
x = np.repeat(dead[None], m.nd, 0); a, _ = go("without the dead names", excl=x); b, Td = go("with, from Wilder"); go("five without the dead", excl=x, **five)
for nm, kw in (("ten", {}), ("five", five)):
    _, T = go(nm, **kw); w = (T.pnl).groupby(T.n).sum(); T["y"] = T.i.dt.year; T["c"] = T.r * T.w
    print("  trades", len(T), "mean", round(100 * T.r.mean(), 2), "median", round(100 * T.r.median(), 2), "win", round((T.r > 0).mean(), 2), "mean without best 5%", round(100 * T.r[T.r < T.r.quantile(.95)].mean(), 2))
    top = T.groupby("n").c.sum().nlargest(10); print("  top names by contribution", top.round(2).to_dict()); go("  without them", excl=np.repeat(np.isin(m.names, list(top.index))[None], m.nd, 0), **kw)
