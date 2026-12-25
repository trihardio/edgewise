"""The closing auction on the days Filing Drift really sells: picks of us1.py matched by ticker with auc.py's minute bars."""
import pathlib, numpy as np, pandas as pd
MY = pathlib.Path(__file__).resolve().parent; z = np.load(MY.parents[1] / "round19/us_factory/data/meta.npz"); days, YS = z["days"], z["YS"].astype(str); p = np.load(MY / "data/us_picks.npz"); y = pd.read_parquet(MY / "data/auc.parquet"); y["tk"] = y.ticker.str.replace(".", "-"); y["d"] = y.d.values.astype("datetime64[D]"); y = y[y.pc.notna()].drop_duplicates(["tk", "d"]).set_index(["tk", "d"]); T = len(days)
def look(m, H):
    o = []
    for i, j, hc in zip(p["i"][m], p["j"][m], p["hc"][m]):
        if j >= len(YS) or not YS[j]: continue
        for t in (range(i + 1, min(i + 43, T)) if H is None else [i + H]):
            if t < T and (YS[j], days[t]) in y.index: r = y.loc[(YS[j], days[t])]; o.append((days[t], r.a, r.b, r.usd, 100 * (hc - .0005), YS[j]))
    return pd.DataFrame(o, columns=["d", "a", "b", "usd", "hs", "tk"])
for nm, m in (("small, over .98", (p["sc"] > .98) & (p["mc"] < 3e8)), ("all picks over .97", p["sc"] > .97)):
    for H in (21, None):
        q = look(m, H); q = q[q.a.abs() <= 8]
        if not len(q): print(nm, H, "none"); continue
        g = q.groupby("tk").a.mean(); print(f"{nm}, {'the day of the sale (21 sessions)' if H else 'every day of the first 42 sessions'}: n {len(q)}, companies {q.tk.nunique()}, {q.d.min()} to {q.d.max()}: auction over the last trade {q.a.mean():+.3f}% (t by company {g.mean() / g.std() * len(g) ** .5:+.1f}), over the last quarter hour {q.b.mean():+.3f}%, half-spread charged {q.hs.mean():.2f}%, auction worth ${q.usd.median():,.0f}, 10% under ${q.usd.quantile(.1):,.0f}; auctions under ten times a $5,000 order {np.mean(q.usd < 5e4):.0%}, of a $535 order {np.mean(q.usd < 5350):.0%}")
