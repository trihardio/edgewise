"""Attacks on the NO result."""
import numpy as np, pandas as pd
r = pd.read_parquet("data/pm_no.parquet"); fee = lambda p, k=.05: k * p * (1 - p)
def go(z, pay, nm, k=.05):
    z = z.assign(pay=pay).sort_values("ts"); z = z[(z.pay > .02) & (z.pay < .985)].groupby("id").head(1); z["r"] = (1 - z.win - z.pay - fee(z.pay, k)) / (z.pay + fee(z.pay, k)); g = z.groupby("ev").r.mean(); y = z.groupby(["y", "ev"]).r.mean().groupby("y").mean()
    m = z.assign(m=pd.to_datetime(z.ts, unit="s").dt.strftime("%Y%m")).groupby("m").r.mean()
    print(f"{nm:44s} mk {len(z):4d} ev {len(g):4d} pay {z.pay.mean():.3f} hit {1 - z.win.mean():.3f} roi {g.mean() * 100:5.1f}% t {g.mean() / g.std() * len(g) ** .5:5.2f} | by month t {m.mean() / m.std() * len(m) ** .5:5.2f} won {(m > 0).mean():.0%} |", " ".join(f"{a}:{b * 100:.1f}" for a, b in y.items()))
b = r[(r["last"] >= .05) & (r["last"] < .5) & (r.H >= 2) & (r.k7 >= 3)]; F = b.no_px.notna()
for mc in (200, 1000, 5000, 25000):
    q = b[b.cum >= mc]; f = q.no_px.notna(); print(f"--- ${mc}+ traded before; filled {f.mean():.0%}")
    go(q[f], 1 - q[f].no_px, "real taker fill"); go(q[~f], 1 - q[~f]["last"] + .01, "never filled: last trade + 1c"); go(q, (1 - q.no_px).fillna(1 - q["last"] + .03), "all: real fill, else last + 3c")
    go(q, 1 - q.p0 + .01, "all: stored price + 1c, at once"); go(q, 1 - q.p0 + .02, "all: stored price + 2c, at once")
q = b[b.cum >= 1000]; pay = (1 - q.no_px).fillna(1 - q["last"] + .03)
print("--- splits, $1000+"); 
for nm, s in (("Yes/No questions", q.name0 == "Yes"), ("other names", q.name0 != "Yes"), ("multi-way", q.neg), ("stand-alone", ~q.neg), ("H 2-10d", q.H < 10), ("H 10-30d", (q.H >= 10) & (q.H < 30)), ("H 30+d", q.H >= 30), ("big >300k", q.vol > 3e5), ("small", q.vol <= 3e5), ("stored within 5c of last", (q.p0 - q["last"]).abs() < .05), ("stored far from last", (q.p0 - q["last"]).abs() >= .05)): go(q[s], pay[s], nm)
print("median taker size $", round(q.no_usd[q.vol <= 3e5].median()), "quarter", round(q.no_usd[q.vol <= 3e5].quantile(.25)))
