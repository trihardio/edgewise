"""Night book checks: one-day-old signal, costs, rolling choice, names, together with the day book."""
import numpy as np, pandas as pd
import book4 as B
from book2 import D, sr, dd, line
H = D.parent; o = pd.read_parquet(D / "night.parquet"); Q = B.Q; o["nq"] = o.sym.isin(Q); o = o.sort_values(["sym", "d"]).reset_index(drop=True); days = np.sort(o.d.unique()); nx = dict(zip(days[:-1], days[1:]))
for lag in (1, 3): g = o[["sym", "d", "gn"]].copy(); 
prev = o[["sym", "d", "gn"]].copy(); prev["d"] = prev.d.map(nx); o = o.merge(prev.dropna().rename(columns={"gn": "gn1"}), on=["sym", "d"], how="left"); p3 = prev.dropna().copy(); p3["d"] = p3.d.map(nx); p3 = p3.dropna(); p3["d"] = p3.d.map(nx); o = o.merge(p3.dropna().rename(columns={"gn": "gn3"}), on=["sym", "d"], how="left")
def legs(u, m, k): u = u[u[m].notna()]; s = u[~(u.plow <= -.10)]; return s[s.groupby("d")[m].rank(method="first") <= k], u[u.groupby("d")[m].rank(method="first", ascending=False) <= k]
def book(u, m="gn", k=5, side=.0005, w="eq", parts=False):
    s, l = legs(u, m, k); f = lambda v: v.groupby("d").xg.mean() if w == "eq" else (v.xg / v.atr).groupby(v.d).sum() / (1 / v.atr).groupby(v.d).sum(); a, b = -f(s) - .0001, f(l); return (a - 2 * side, b - 2 * side) if parts else ((a + b) / 2 - 2 * side).dropna()
if __name__ == "__main__":
    U = {"ndx $50m": o[o.nq & (o.adv >= 5e7)], "ndx $100m": o[o.nq & (o.adv >= 1e8)], "all $50m": o[o.adv >= 5e7], "all $100m": o[o.adv >= 1e8], "all $300m": o[o.adv >= 3e8]}
    for nm, u in U.items(): print("\n==", nm); [line(book(u, m, k), f"{t} {k}+{k}") for m, t in (("gn", "signal at the close"), ("gn1", "one day old"), ("gn3", "three days old")) for k in (5, 10)]; a, b = book(u, k=5, parts=True); line(a, "short leg vs SPY"); line(b, "long leg vs SPY"); line(book(u, side=.001), "2x costs 5+5")
    for nm, tag, floors, base in (("Nasdaq-listed", "night_pairs_ndx", (5e7, 1e8, 3e8), o[o.nq]), ("all US", "night_pairs", (5e7, 1e8, 3e8), o)):
        C = {f"{k}|{mn:.0e}|{w}": book(base[base.adv >= mn], "gn", k, w=w) for k in (3, 5, 10, 15) for mn in floors for w in ("eq", "iv")}; T = pd.DataFrame(C).fillna(0); pk = {y: T[T.index.year < y].apply(sr).idxmax() for y in range(2015, 2027)}; z = pd.concat([T.loc[T.index.year == y, b] for y, b in pk.items()]); z.name = "ret"; print(f"\n== {nm}: {len(C)} versions {list(pk.values())}"); line(z, "ROLLING CHAIN net 1x"); line(z - .001, "  2x costs"); z.rename_axis("date").to_csv(H / f"returns_{tag}.csv")
        dayf = pd.read_csv(H / f"returns_auction_pairs{'_ndx50' if tag.endswith('ndx') else '_50m'}.csv", parse_dates=["date"]).set_index("date").ret; j = pd.concat([z, dayf], axis=1).fillna(0); j.columns = ["n", "d"]; print("corr night (into the open) and day of the same date", round(j.corr().iloc[0, 1], 2)); line((1 + j.n) * (1 + j.d) - 1, "DAY + NIGHT, same money")
    s, l = legs(U["all $100m"], "gn", 5); c = o[["sym", "d", "on60"]] if "on60" in o else None
    for nm, v in (("short", s), ("long", l)): print(nm, v.sym.value_counts().head(12).to_dict(), "atr", round(v.atr.median(), 3), "r20", round(v.r20.median(), 3), "win", round(((v.xg > 0) if nm == "long" else (v.xg < 0)).mean(), 3), "worst", round(v.xg.min() if nm == "long" else -v.xg.max(), 2), "names", v.sym.nunique())
