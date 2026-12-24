"""Limit-on-open version. By 09:28 the 09:27 price picks M candidates a side; each gets a limit-on-open order at the price where the model still expects more than g bps, so the auction price itself decides which orders fill.
Money a name: 1/(2M) (never above 1x gross, idle when few fill). SPY fills the smaller side (2 bps). -> data/loo.parquet (daily returns of every version), returns_loo_*.csv"""
import numpy as np, pandas as pd
import book4 as B
from book2 import D, sr, line
H = D.parent; a = B.a  # pu, gu: scores with the real gap; mix: ranks with the 09:27 gap
a["ex"] = (a.gu + a.pu - a.groupby("d").pu.transform("mean")) / 2 * a.atr * 1e4
def book(u, M, g, side=.0005, full=False):
    s, l = B.legs(u, "mix", M); days = pd.Index(np.sort(u.d.unique())); s, l = s[s.ex < -g], l[l.ex > g]; r = lambda v: v.groupby("d").oc.sum().reindex(days).fillna(0); c = lambda v: v.groupby("d").size().reindex(days).fillna(0); cs, cl = c(s), c(l)
    z = (-r(s) + r(l) - 2 * side * (cs + cl) - .0002 * (cs - cl).abs()) / (2 * M); return (z, (cs + cl) / (2 * M), s, l) if full else z
if __name__ == "__main__":
    nq = a[a.nq]; UU = {"Nasdaq $50m+": nq, "all US $50m+": a, "all US $100m+": a[a.adv >= 1e8], "Nasdaq $100m+": nq[nq.adv >= 1e8]}; V = [(M, g) for M in (5, 7, 10, 15, 20) for g in (-1e9, 0, 10, 20, 30, 40)]; keep = {}
    for nm, u in UU.items():
        T = pd.DataFrame({f"M{M}|g{max(g, -1):.0f}": book(u, M, g) for M, g in V}); T2 = pd.DataFrame({f"M{M}|g{max(g, -1):.0f}": book(u, M, g, .001) for M, g in V}); keep |= {f"{nm}|{c}": T[c] for c in T}
        print("\n==", nm, "net Sharpe by version (rows M, columns g)"); S = T.apply(sr); S.index = pd.MultiIndex.from_tuples([tuple(c.split("|")) for c in S.index]); print(S.unstack()[[f"g{max(g, -1):.0f}" for g in (-1e9, 0, 10, 20, 30, 40)]].reindex([f"M{m}" for m in (5, 7, 10, 15, 20)]).round(2).to_string())
        pk = {y: T[T.index.year < y].apply(sr).idxmax() for y in range(2015, 2027)}; f = lambda t: pd.concat([t.loc[t.index.year == y, b] for y, b in pk.items()]).rename("ret"); z = f(T); print("picks", list(pk.values())); line(z, "ROLLING CHAIN net"); by = z.groupby(z.index.year).sum().idxmax(); line(z[z.index.year != by], f"  without {by}"); line(f(T2), "  2x costs"); line(T[T.index.year >= 2015].mean(axis=1), "  mean of all versions")
        for M, g in ((10, 10), (10, 20), (20, 20)): z1, use, s, l = book(u, M, g, full=True); x = np.r_[-s.oc.values, l.oc.values] - .001; line(z1, f"M{M} g{g}"); print("     money used", round(use.mean(), 2), "fills a side", round(len(s) / use.size, 1), round(len(l) / use.size, 1), "win a name", round((x > 0).mean(), 3), "avg", round(x.mean() * 1e4, 1), "bps, short", round(-s.oc.mean() * 1e4, 1), "long", round(l.oc.mean() * 1e4, 1))
        z.rename_axis("date").to_csv(H / f"returns_loo_{nm.replace(' ', '_').replace('$', '').replace('+', '').lower()}.csv")
    pd.DataFrame(keep).to_parquet(D / "loo.parquet")
