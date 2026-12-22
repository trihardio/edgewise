import numpy as np, pandas as pd, sys
r = pd.read_parquet("data/pm_no.parquet"); fee = lambda p, k=.05: k * p * (1 - p)
def cell(z, side, nm, first=True, quiet=False):
    z = z[z[f"{side}_px"].notna()].sort_values("ts"); z = z.groupby("id").head(1) if first else z; p = (1 - z.no_px) if side == "no" else z.yes_px; hit = (1 - z.win) if side == "no" else z.win; z = z[(p > .02) & (p < .985)]; p, hit = p[z.index], hit[z.index]
    z = z.assign(r=(hit - p - fee(p)) / (p + fee(p)), pay=p, hit=hit); g = z.groupby("ev").r.mean()
    if len(g) < 40: return None
    y = z.groupby(["y", "ev"]).r.mean().groupby("y").agg(["mean", "size"]); t = g.mean() / g.std() * len(g) ** .5
    if not quiet: print(f"{nm:26s} mk {len(z):4d} ev {len(g):4d} pay {z.pay.mean():.3f} hit {z.hit.mean():.3f} roi {g.mean() * 100:6.1f}% t {t:5.2f} held {((z.tout - z.ts) / 86400).median():.0f}d |", " ".join(f"{k}:{a * 100:.0f}({int(n)})" for k, (a, n) in y.iterrows()))
    return z
if __name__ == "__main__":
    for mc in (200, 5000):
        q = r[(r.cum >= mc) & (r.k7 >= 3) & (r.H >= 2)]
        for side in ("no", "yes"):
            for lo, hi in ((.02, .05), (.05, .1), (.1, .2), (.2, .35), (.35, .5), (.5, .65)): cell(q[(q["last"] >= lo) & (q["last"] < hi)], side, f"${mc}+ buy {side} YES {lo}-{hi}")
