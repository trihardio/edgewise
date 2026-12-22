"""The verdict: charge each market what a $50 order really pays today in a market of its size (from pm_depth.py), instead of the last taker's price."""
import itertools, numpy as np, pandas as pd, pm_roll as R
d = pd.read_csv("data/pm_depth.csv"); d["c"] = d["50"] - d.no
def pay(z, tight=None):
    out = pd.Series(np.nan, z.index)
    for lo, hi in ((0, 5e3), (5e3, 5e4), (5e4, 1e12)):
        q = d[(d.vol >= lo) & (d.vol < hi)].c.dropna(); q = q[q <= tight] if tight else q; s = (z.cum >= lo) & (z.cum < hi); out[s] = 1 - z["last"][s] + max(q.mean(), .01)
    return out
def show(z, p, nm):
    z = z.assign(base=p); q = R.roi(z); g = q.groupby(z.ev).mean(); y = q.groupby([z.y, z.ev]).mean().groupby(level=0).mean(); print(f"{nm:46s} ev {len(g):4d} a bet {g.mean() * 100:6.2f}% t {g.mean() / g.std() * len(g) ** .5:5.2f} |", " ".join(f"{a}:{b * 100:.1f}" for a, b in y.items() if a > 2023))
if __name__ == "__main__":
    for b in ("5-50", "20-50"):
        z = R.cell(b, "any", "all", 200); show(z, z.base, f"{b} last taker's price"); show(z, pay(z), f"{b} real book for $50"); show(z, pay(z, .015), f"{b} only if the book is within 1.5c")
        for lo, hi in ((200, 5e3), (5e3, 5e4), (5e4, 1e12)): q = z[(z.cum >= lo) & (z.cum < hi)]; show(q, pay(q), f"   traded ${lo:.0f}-{hi:.0f}, real book")
    print("books within 1.5c of last:", (d.c <= .015).groupby(pd.cut(d.vol, [0, 5e3, 5e4, 1e12])).mean().round(2).to_dict())
    M = {c: R.cell(*c) for c in itertools.product(R.BAND, R.HZ, R.KIND, R.MC)}; M = {c: z.assign(base=pay(z)) for c, z in M.items()}; parts = []
    for y in (2025, 2026):
        cut = pd.Timestamp(f"{y}-01-01").timestamp(); sc = {c: R.score(z, cut) for c, z in M.items()}; c = max(sc, key=sc.get); z = M[c]; parts.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)]); print(y, c, round(sc[c], 2))
    s, u = R.account(pd.concat(parts)); R.rep(s, "rolling pick, real book", u).rename("ret").rename_axis("date").round(6).to_csv("data/pm_roll_realbook.csv")
