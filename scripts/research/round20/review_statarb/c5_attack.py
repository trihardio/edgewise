"""Crash Net: attacks on the chain. Own picks (rebuilt) and the lab's picks under worse fills, plus event counts, luck and market exposure."""
import itertools, numpy as np, pandas as pd
from c3_sim import *
yr = idx.year.to_numpy(); k = yr > 2020; ix2 = idx[k]
LAB = {2021: ("7/10/14/20", 12, 100, 1, 0), 2022: ("5", 12, 100, 1, 0), 2023: ("5/10", 1, 100, 1, 0), 2024: ("5/10", 12, 40, 1, 0), 2025: ("5/10", 1, 40, 1, 0), 2026: ("5/10", 12, 40, 1, 1)}
OWN = {2021: ("7/10/14/20", 4, 20, 1, 0), 2022: ("5/10", 1, 20, 1, 0), **{y: ("5/7/10/14", 1, 20, 1, 0) for y in range(2023, 2027)}}
def chain(e, P, **kw):
    r = np.zeros(ND)
    for y, p in P.items(): r[yr == y] = sim(e, *p, **kw)[yr == y]
    return r[k]
def show(n, r): s = stats(r); print(f"{n:34s} {s['cagr']:5.1f}% SR {s['sh']:.2f} dd {s['dd']:4.1f} | ", " ".join(f"{y}:{v:.0f}" for y, v in years(r, ix2).items()))
e = load(); base = {}
for nm, P in (("lab picks", LAB), ("own picks", OWN)):
    base[nm] = chain(e, P); show(nm, base[nm]); show(nm + " 2x cost", chain(e, P, mult=2))
    for s in (.005, .01, .02): show(f"{nm} market-exit slip {s:.1%}", chain(e, P, slip_x=s))
    show(nm + " no bybit", chain(e[e.ex == "binance"], P))
for f, lab in (("ev_0.01_0.parquet", "through 1%"), ("ev_0.02_0.parquet", "through 2%"), ("ev_0.001_1.parquet", "priced a bar late")):
    x = load(f)
    for nm, P in (("lab picks", LAB), ("own picks", OWN)): show(f"{nm} {lab}", chain(x, P))
# all-version average: no choice at all
M = np.load(OUT / "V_ev_0.001_0.npy"); show("mean of all 384", M.mean(0)[k])
# events
for nm, P in (("lab picks", LAB), ("own picks", OWN)):
    r = base[nm]; T = []
    for y, p in P.items():
        q, t = sim(e, *p, trades=True); t = t[pd.to_datetime(t.ts, unit="s").dt.year == y]; T.append(t)
    t = pd.concat(T); t["p"] = t.ret * t.w; d = t.groupby(t.ts // 86400).agg(n=("sym", "nunique"), p=("p", "sum")); b = d[d.n >= 10]
    u = np.sort(t.ts.unique()); cl = dict(zip(u, np.cumsum(np.append(0, np.diff(u) > 86400)))); c = t.groupby(t.ts.map(cl)).p.sum(); big = t.groupby(t.ts.map(cl)).sym.nunique(); cb = c[big >= 10]
    s = pd.Series(r, ix2); sr = s.sort_values(ascending=False)
    print(nm, "trades", len(t), "win", round((t.ret > 0).mean(), 3), "mean", round(t.ret.mean() * 1e4), "bp | days", len(d), "days>=10 coins", len(b), "share of profit", round(b.p.sum() / d.p.sum(), 2), "won", round((b.p > 0).mean(), 2), "| 24h clusters>=10 coins", len(cb), "won", round((cb > 0).mean(), 2), "t", round(cb.mean() / cb.std() * len(cb) ** .5, 2), cb.groupby(pd.to_datetime(pd.Series(u).groupby(pd.Series(u).map(cl)).min().reindex(cb.index), unit="s").dt.year.to_numpy()).agg(["size", "sum"]).round(3).T.to_dict())
    for n in (5, 10, 20): print("  without best", n, "days", round(stats(s.drop(sr.index[:n]))["cagr"], 1), end="")
    m = s.groupby(s.index.to_period("M")).apply(lambda g: np.prod(1 + g) - 1); print("\n  monthly Sharpe", round(m.mean() / m.std() * 12 ** .5, 2), "months >0", round((m > 0).mean(), 2), "without 2021", round(stats(s[s.index.year != 2021])["cagr"], 1), "2022 on w/o 2024", round(stats(s[~s.index.year.isin([2021, 2024])])["cagr"], 1), "last 24 months", round(stats(s[s.index >= "2024-12-01"])["cagr"], 1))
    pd.DataFrame({"date": ix2.date, "ret": np.round(r, 8)}).to_csv(OUT / f"crash_{nm.split()[0]}.csv", index=False)
