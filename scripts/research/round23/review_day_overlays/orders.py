"""How many separate currency orders Fix Clock sends on a trading day, and what a $2 smallest commission costs at $111,000 (3x of $37,000)."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd, warnings; from pathlib import Path; warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "review_wildcard")); import rebuild as b
b.SETS.clear(); b.SETS["all"] = [5, 10, 15, 20, 25, 0]; N = 3 * 37000.
def go(mult=1.):
    r, pk, V = b.book(mult); r["long"], pk["long"] = b.top(V["L"], 3, 2009, 2026); r["short"], pk["short"] = b.top(V["S"], 3, 2009, 2026); return r, pk, V
r, pk, V = go(); t = r.sum(axis=1); b.stats(t, "as coded, 1x"); old = pd.read_csv(H.parent / "review_wildcard/returns_fix_clock_as_coded.csv", index_col=0, parse_dates=True).iloc[:, 0]; print("largest gap to the review's file", float((t.reindex(old.index) - old).abs().max()))
MT = b.mtd(); orders = {}
for i, d in enumerate(b.days):
    y = d.year
    if y < 2009: continue
    J, own = {}, 0.
    def put(k, q): J[k] = J.get(k, 0) + q
    for n, K, sgn in (("long", "L", 1), ("short", "S", -1), ("hol", "H", -1)):
        for k in pk[n][y]:
            if pd.isna(V[K].iat[i, k]): continue
            v = V[K].columns[k]; w = sgn / len(pk[n][y]); put(("T", v[-2]), w); put(("T", v[-1]), -w); own += 2 * abs(w)
    m = MT.iat[i]
    for n, K, sg in (("mePre", "A", 1), ("mePost", "B", -1)):
        for k in pk[n][y]:
            if pd.isna(V[K].iat[i, k]) or pd.isna(m): continue
            sn, h = V[K].columns[k]; q = {"sign": np.sign(m), "prop": np.clip(m / .04, -1, 1), "big": np.sign(m) if abs(m) > .02 else 0}[sn] * sg / len(pk[n][y]); e, x = (h, "15:59") if K == "A" else ("15:59", h)
            for p, s in b.PAIRS.items(): put((p, e), q * s / 4); put((p, x), -q * s / 4); own += 2 * abs(q) / 4
    o = [abs(v) for v in J.values() if abs(v) > 1e-9]
    if o: orders[d] = (o, own)
def extra(N): return pd.Series({d: max(0., sum(max(2., .2e-4 * v * N) for v in o) / N - .2e-4 * own) for d, (o, own) in orders.items()}).reindex(b.days).fillna(0)
on = (t != 0) & (b.yr >= 2009); c = pd.Series({d: len(o) for d, (o, _) in orders.items()}); me = pd.Series({d: r.loc[d, ["mePre", "mePost"]].abs().sum() > 0 for d in orders})
print("orders a trading day, netted by the minute", round(c.mean(), 1), "month-end days", round(c[me].mean(), 1), "others", round(c[~me].mean(), 1), "month-end days a year", round(me.sum() / 18, 1))
X = extra(N); print("extra bp a trading day over what is charged:", round(1e4 * X[on].mean(), 2), "month end", round(1e4 * X.reindex(me[me].index).mean(), 2), "others", round(1e4 * X.reindex(me[~me].index).mean(), 2), "| the lab adds 0.5")
r2 = go(2.)[0].sum(axis=1); S = {"lab": 3 * (t - on * .5e-4), "lab_x2": 3 * (r2 - on * .5e-4), "real": 3 * (t - X), "real_x2": 3 * (r2 - 2 * X)}
nm = r.drop(columns=["mePre", "mePost"]).sum(axis=1); keep = pd.Series({d: not me[d] for d in orders}).reindex(b.days).fillna(False).astype(bool); S["tokyo"] = 3 * (nm - X.where(keep, 0) - (~keep & (nm != 0)) * X[keep & on].mean()); S["simple"] = 3 * (nm - 0)
r3 = r2.copy(); q3 = go(2.)[0].drop(columns=["mePre", "mePost"]).sum(axis=1); S["tokyo_x2"] = 3 * (q3 - 2 * (X.where(keep, 0) + (~keep & (nm != 0)) * X[keep & on].mean()))
for n, q in S.items():
    b.stats(q, n); print("   ", b.years(q[:"2026-12-11"]), "| since 2017", [round(v, 2) for v in b.stats(q, f="2017-01-01", pr=False)]); q["2009":"2026-12-11"].rename("ret").rename_axis("date").to_csv(H / f"data/fix3_{n}.csv")
for a in (18.5, 37, 74, 185): print(f"US money ${a:.0f},000, 3x: extra bp a trading day", round(1e4 * extra(3 * a * 1000)[on].mean(), 2))
