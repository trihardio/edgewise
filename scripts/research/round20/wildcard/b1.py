"""Boros: is the fixed funding rate that traders pay above what funding turns out to be? Daily implied rate per market against the float realised to maturity."""
import json
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data/boros"; M = [json.loads(l) for l in open(D / "markets.jsonl")]; rows = []; F = {}; YR = 31536000
for f in (D / "f").glob("*.tsv"): F[f.stem] = pd.read_csv(f, sep="\t", header=None, names=["t", "a"]).drop_duplicates("t").set_index("t").a.sort_index()
for m in M:
    p = D / "o" / f"{m['marketId']}.json"; k = f"{m['platform']['name']}-{m['metadata']['underlyingSymbol']}"; mat = m["imData"]["maturity"]
    if not p.exists() or k not in F or len(F[k]) < 200: continue
    o = pd.DataFrame(json.load(open(p))["results"])
    if o.empty: continue
    o = o[(o.v.cumsum() > 0) & (o.ts < mat)].set_index("ts").sort_index(); fl = F[k]; cum = fl.cumsum() * 28800 / YR; at = lambda t: cum.asof(t - 28800) if t - 28800 >= fl.index[0] else 0.   # float paid up to moment t
    for t, r in o.iterrows():   # the daily bar stamped t closes at t + 1 day
        c = t + 86400; n = o.index[o.index > t]
        if c > mat - 3 * 86400: continue
        done = mat <= fl.index[-1] + 28800; end = mat if done else fl.index[-1] + 28800; past = fl[(fl.index < c - 28800 + 1) & (fl.index >= c - 7 * 86400)].mean(); p1 = fl[(fl.index <= c - 28800) & (fl.index >= c - 86400)].mean()
        x = dict(id=m["marketId"], k=k, day=pd.to_datetime(t, unit="s"), left=(mat - c) / YR, imp=r.c, past=past, p1=p1, v=r.v, done=done, real=(at(end) - at(c)) * YR / (end - c) if end > c + 86400 else np.nan)
        if len(n): e = n[0] + 86400; x["pay"] = at(min(e, mat)) - at(c); x["d1"] = (o.c[n[0]] - r.c) * max(mat - e, 0) / YR + x["pay"] - r.c * (min(e, mat) - c) / YR   # one day of being LONG the rate, per $1 of coin
        rows.append(x)
x = pd.DataFrame(rows); x.to_parquet(D.parent / "boros_day.parquet"); e = x[x.done].copy(); e["prem"] = e.imp - e.real; print(len(x), "days,", x.id.nunique(), "markets,", e.id.nunique(), "matured,", x.day.min().date(), x.day.max().date())
g = e.groupby(["k", "id"]).prem.mean().groupby("k").agg(["mean", "count"]).round(3); print("implied minus realised to maturity", {a: (float(b["mean"]), int(b["count"])) for a, b in g.iterrows()})
mo = e.groupby([e.day.dt.to_period("M"), "k"]).prem.mean().groupby(level=0).mean(); print("by month %", {str(a): round(float(100 * b), 1) for a, b in mo.items()}, "t by month", round(mo.mean() / mo.std() * len(mo) ** .5, 2))
x["sig"] = x.imp - x.past; x["b"] = pd.cut(x.sig, [-99, -.06, -.02, 0, .02, .06, 99]); q = x.groupby("b", observed=True); print((100 * q[["imp", "past", "real"]].mean()).round(1).assign(d1_bp=(1e4 * q.d1.mean()).round(2), t=(q.d1.mean() / q.d1.std() * q.d1.count() ** .5).round(1), n=q.size()).to_string())
x["scale"] = x.left * .0005 + .002 * x.left   # crossing cost: 5 bp taker fee and 20 bp half spread in rate terms
for nm, s in (("short always", -np.ones(len(x))), ("toward last week's funding", np.sign(-x.sig)), ("toward yesterday's funding", np.sign(x.p1 - x.imp)), ("away from last week's", np.sign(x.sig)), ("momentum of the rate", np.sign(x.imp - x.groupby("id").imp.shift(5)))):
    r = (s * x.d1).groupby(x.day).mean().dropna(); print(f"{nm:28s} {1e4*r.mean():+.2f} bp a day on notional, before costs, sh {r.mean()/r.std()*365**.5:+.2f}, half 1 {1e4*r[:len(r)//2].mean():+.2f} half 2 {1e4*r[len(r)//2:].mean():+.2f}")
