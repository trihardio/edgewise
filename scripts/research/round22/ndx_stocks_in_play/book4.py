"""Mixed ranks (additive + trees), noisy gap. Fixed counts against a cost gate (trade a name only when its predicted move beats the cost), rolling yearly choice, luck, by year. Writes returns files."""
import numpy as np, pandas as pd
from book2 import D, sr, dd, line, wm, SIDE
H = D.parent; Q = set(pd.read_csv(D / "nasdaqlisted.txt", sep="|").Symbol.dropna())
a = pd.read_parquet(D / "pred3.parquet").merge(pd.read_parquet(D / "pred4.parquet"), on=["sym", "d"]).merge(pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "xg", "sgap", "r20", "er"]), on=["sym", "d"]); a = a[(a.oc.abs() < .8) & (a.adv >= 5e7)].reset_index(drop=True); a["gap"] = a.xg + a.sgap; a["nq"] = a.sym.isin(Q)
a["mix"] = a.groupby("d").pun.rank(pct=True) + a.groupby("d").gun.rank(pct=True); a["eb"] = (a.gun + a.pun - a.groupby("d").pun.transform("mean")) / 2 * a.atr * 1e4  # expected move, bps, against the day's average name
def legs(u, m, k): s = u[~(u.plow <= -.10) & (u.gap > -.08)]; return s[s.groupby("d")[m].rank(method="first") <= k], u[u.groupby("d")[m].rank(method="first", ascending=False) <= k]
def book(u, m="mix", k=5, w="eq", side=SIDE): s, l = legs(u, m, k); return ((-wm(s, w) + wm(l, w)) / 2 - 2 * side).dropna()
def gate(u, g, cap, side=SIDE):
    """each name gets 1/(2 cap) of the money, up to cap names a side, only when the expected move is above g bps; hedge: the smaller side is filled with SPY"""
    s, l = legs(u, "eb", cap); s, l = s[s.eb < -g], l[l.eb > g]; days = pd.Index(np.sort(u.d.unique())); r = lambda v: v.oc.groupby(v.d).sum().reindex(days).fillna(0); c = lambda v: v.groupby("d").size().reindex(days).fillna(0)
    return (-r(s) + r(l) - 2 * side * (c(s) + c(l)) - .0002 * (c(s) - c(l)).abs()) / (2 * cap)
if __name__ == "__main__":
    all_ = {}
    for nm, tag, u0, floors in (("all US $100m+", "auction_pairs", a[a.adv >= 1e8], (1e8, 2e8, 3e8)), ("Nasdaq-listed $100m+", "auction_pairs_ndx", a[a.nq & (a.adv >= 1e8)], (1e8, 2e8)), ("all US $50m+", "auction_pairs_50m", a, (5e7,)), ("Nasdaq-listed $50m+", "auction_pairs_ndx50", a[a.nq], (5e7,))):
        C = {}
        for mn in floors:
            u = u0[u0.adv >= mn]
            for k in (3, 5, 7, 10, 15): 
                for w in ("eq", "iv"): C[f"k{k}|{mn:.0e}|{w}"] = book(u, "mix", k, w)
            for g in (10, 20, 30, 40):
                for cap in (5, 10): C[f"g{g}|{mn:.0e}|cap{cap}"] = gate(u, g, cap)
        T = pd.DataFrame(C).fillna(0); pk = {y: T[T.index.year < y].apply(sr).idxmax() for y in range(2015, 2027)}; z = pd.concat([T.loc[T.index.year == y, b] for y, b in pk.items()]); z.name = "ret"; all_[nm] = z
        print(f"\n== {nm}: {len(T.columns)} versions, picks {list(pk.values())}"); line(z, "ROLLING CHAIN net 1x"); by = z.groupby(z.index.year).sum().idxmax(); line(z[z.index.year != by], f"  without {by}"); line(T.mean(axis=1)[lambda s: s.index.year >= 2015], "  mean of all versions"); print("  whole-span Sharpe, best 6:", T.apply(sr).sort_values().tail(6).round(2).to_dict()); z.rename_axis("date").to_csv(H / f"returns_{tag}.csv")
        C2 = {}
        for b in set(pk.values()): t, mn, w = b.split("|"); u = u0[u0.adv >= float(mn)]; C2[b] = book(u, "mix", int(t[1:]), w, 2 * SIDE) if t[0] == "k" else gate(u, int(t[1:]), int(w[3:]), 2 * SIDE)
        T2 = pd.DataFrame(C2).fillna(0); line(pd.concat([T2.loc[T2.index.year == y, b] for y, b in pk.items()]), "  2x costs")
    s, l = legs(a[a.adv >= 1e8], "mix", 5)
    for nm, v, sd in (("short", s, -1), ("long", l, 1)): x = sd * v.oc - .001; print(nm, "n", len(v), "win", round((x > 0).mean(), 3), "avg win", round(x[x > 0].mean(), 4), "avg loss", round(x[x < 0].mean(), 4), "names", v.sym.nunique(), "worst", round(x.min(), 2), v.sym.value_counts().head(5).to_dict())
