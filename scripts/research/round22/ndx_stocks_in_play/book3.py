"""The claim. Opening Auction Pairs at $100m+ a day (all borrowable today): rolling yearly choice of names a side, liquidity floor and weights; also Nasdaq-listed names only. Writes returns_*.csv."""
import numpy as np, pandas as pd
from book2 import D, sr, dd, line, wm, SIDE
H = D.parent
n = pd.read_csv(D / "nasdaqlisted.txt", sep="|"); Q = set(n.Symbol.dropna())
a = pd.read_parquet(D / "pred3.parquet").merge(pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "xg", "sgap", "r20", "er"]), on=["sym", "d"]); a = a[(a.oc.abs() < .8) & (a.adv >= 5e7)].reset_index(drop=True); a["gap"] = a.xg + a.sgap; a["nq"] = a.sym.isin(Q)
def legs(u, m, k): s = u[~(u.plow <= -.10) & (u.gap > -.08)]; return s[s.groupby("d")[m].rank(method="first") <= k], u[u.groupby("d")[m].rank(method="first", ascending=False) <= k]
def book(u, m="pun", k=5, w="eq", side=SIDE): s, l = legs(u, m, k); return ((-wm(s, w) + wm(l, w)) / 2 - 2 * side).dropna()
def chain(u, floors, ks, nm, tag):
    T = pd.DataFrame({f"{k}|{mn:.0e}|{w}": book(u[u.adv >= mn], "pun", k, w) for k in ks for mn in floors for w in ("eq", "iv")}).fillna(0); pk = {y: T[T.index.year < y].apply(sr).idxmax() for y in range(2015, 2027)}; z = pd.concat([T.loc[T.index.year == y, b] for y, b in pk.items()]); z.name = "ret"
    print(f"\n== {nm}: {len(T.columns)} versions, picks {pk}"); line(z, "ROLLING CHAIN net 1x"); line(z - .001, "  2x costs"); by = z.groupby(z.index.year).sum().idxmax(); line(z[z.index.year != by], f"  without {by}"); line(T.mean(axis=1)[lambda s: s.index.year >= 2015], "  mean of all versions"); z.rename_axis("date").to_csv(H / f"returns_{tag}.csv"); return z
if __name__ == "__main__":
    z = chain(a, (1e8, 2e8, 3e8), (3, 5, 7, 10, 15), "all US, $100m+", "auction_pairs"); q = chain(a[a.nq], (1e8, 2e8), (3, 5, 7, 10), "Nasdaq-listed, $100m+", "auction_pairs_ndx"); x = chain(a, (5e7,), (3, 5, 7, 10, 15), "all US, $50m+", "auction_pairs_50m")
    print("\nfixed 5+5 at $100m+, checks"); u = a[a.adv >= 1e8]
    for nm, v in {"all": u, "no name up 50%+ in a month": u[u.r20 < .5], "ATR under 8%": u[u.atr < .08], "price $20+": u[u.raw >= 20], "no earnings night": u[~u.er], "$300m+": u[u.adv >= 3e8]}.items(): line(book(v), nm)
    s, l = legs(u, "pun", 5); print("one name's loss, worst: short", np.sort(s.oc.values)[-5:].round(2), "long", np.sort(l.oc.values)[:5].round(2)); print("same names both of last two days share", round(s.merge(s.assign(d=s.d.map(dict(zip(sorted(u.d.unique())[:-1], sorted(u.d.unique())[1:])))), on=["sym", "d"]).shape[0] / len(s), 2))
    m = u.drop_duplicates("d").set_index("d").sday; b = book(u); print("corr with SPY open-close", round(b.corr(m), 2), "in calm/wild halves (abs SPY move) bps", (b.groupby(m.abs() > m.abs().median()).mean() * 1e4).round(1).to_dict(), "dow", (b.groupby(b.index.day_of_week).mean() * 1e4).round(1).tolist())
    r = [(sr(z.sample(len(z), replace=True, random_state=i)), dd(pd.Series(np.concatenate([z.values[j:j + 20] for j in np.random.default_rng(i).integers(0, len(z) - 20, len(z) // 20)])))) for i in range(300)]; print("bootstrap Sharpe 5-95%", np.percentile([v[0] for v in r], [5, 95]).round(2), "drawdown worst 5%", np.percentile([v[1] for v in r], 5).round(2))
