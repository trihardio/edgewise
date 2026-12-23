"""The ETF flow book without choosing: the average vote of five plain definitions of 'more money than usual', on BTC, ETH and SOL. Then by trend state, extremes only, as a size dial on plain trend, with placebo by moving the flows in time."""
import sys, numpy as np, pandas as pd
from lib import D, st, yr, log, ex_best
from flowlib import flows, bars, votes, hold, sim4, pc, C
F = flows(); f = F.btc; o, fu = bars(); idx = o.index[o.index >= "2024-03-20"]; oo, ff = o.loc[idx], fu.loc[idx]; V = votes(f); v = V.mean(axis=1).where(V.notna().all(axis=1)); lc = np.log(o); d0 = o[o.index.hour == 0]; tr = pd.concat({a: sum((d0[a] > d0[a].rolling(n).mean()) * 1. for n in (50, 100, 150)) / 3 for a in C}, axis=1).reindex(o.index, method="ffill").loc[idx]
E3 = lambda s, h=8, life=24, k=(1 / 3, 1 / 3, 1 / 3): pd.concat({a: hold(s, idx, h, life) * z for a, z in zip(C, k)}, axis=1)  # noqa: E731
rows = []
def show(n, w, cost=.0007, q=True):
    x = sim4(w, oo, ff, cost); s = st(x); rows.append(dict(name=n, **s, note=yr(x)))
    if q: print(f"{n:38s}", s, yr(x), "| 2x cost", st(sim4(w, oo, ff, 2 * cost))["cagr"], "| ex best", ex_best(x), "| gross %.2f turn/day %.2f" % (w.abs().sum(axis=1).mean(), w.diff().abs().sum(axis=1).groupby(w.index.normalize()).sum().mean()))
    return x
B = show("vote, BTC ETH SOL, 08:00", E3(v)); show("vote, 04:00", E3(v, 4)); show("vote, 12:00", E3(v, 12)); show("vote, held to next figure (72h)", E3(v, 8, 72)); show("vote BTC only", E3(v, k=(1, 0, 0))); show("vote ETH only", E3(v, k=(0, 1, 0))); show("vote long only", E3(v.clip(lower=0))); show("vote short only", E3(v.clip(upper=0)))
show("unanimous only", E3(v.where(v.abs() == 1, 0))); show("vote sign", E3(np.sign(v))); z = pc(f, 120); show("top and bottom fifth", E3(np.sign(z).where(z.abs() > .3, 0).where(z.notna()))); show("rank size", E3(2 * z)); show("two-day vote", E3(v.rolling(2).mean()))
sol = np.sign(F.sol.where(F.sol != 0)); vs = pd.concat([v, sol], axis=1).mean(axis=1).where(v.notna()); show("vote plus SOL fund flow", E3(vs)); e1 = np.sign(pc(F.eth, 120)); show("ETH fund flow alone", E3(e1))
w = E3(v); up = tr > .5; show("only with the trend", w.where((w > 0) & up | (w < 0) & ~up, 0)); show("only against the trend", w.where(~((w > 0) & up | (w < 0) & ~up), 0)); L_ = pd.Series(1., v.index); hd = pd.concat({a: pd.Series(1 / 3, idx) for a in C}, axis=1); show("hold all three", hd); show("trend", tr / 3)
long_ = E3(v, 8, 72); show("trend, sized by the vote", tr / 3 * (.5 + 1.5 * long_ * 1.).clip(0, 1)); show("trend, out when vote negative", (tr / 3).where(long_ >= 0, 0)); show("trend plus vote book (half each)", (tr / 3 + w) / 2); log("etf flow book", rows)
x = B; print("days", len(x), "active", int((x != 0).sum()), "win rate of days", round(float((x[x != 0] > 0).mean()), 3), "average up/down day %.2f%% / %.2f%%" % (x[x > 0].mean() * 100, x[x < 0].mean() * 100), "t", round(float(x.mean() / x.std() * len(x) ** .5), 2), "from December", round(float((1 + x["2026-12":]).prod() - 1) * 100, 1)); print("months up", round(float(((1 + x).resample("ME").prod() > 1).mean()), 2), "halves", st(x[:len(x) // 2]), st(x[len(x) // 2:]))
rng = np.random.default_rng(3); N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; q = []
for i in range(N): g = votes(pd.Series(np.roll(f.to_numpy(), int(rng.integers(30, len(f) - 30))), f.index)); q.append(st(sim4(E3(g.mean(axis=1).where(g.notna().all(axis=1))), oo, ff))["sh"])
q = np.array(q, float); print("placebo: flows moved in time", N, "mean %.2f 95th %.2f as good as ours %.3f" % (q.mean(), np.quantile(q, .95), (q >= st(B)["sh"]).mean())); B.to_frame("ret").to_parquet(D / "etf_vote.parquet")
