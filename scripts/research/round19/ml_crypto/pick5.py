"""The picker's claim (hedge matched to the money in the longs, yearly choice of 10 cells from the past) and one read of December 1-21, 2026."""
from pick2 import *
from build_wide import build
from dec import PX
s = slice("2022", None); CE = [(sl, k, N, H) for sl in ("small", "all") for k in ("up30", "up100", "mean", "updn") for N in (10, 30) for H in (7, 14, 28)]
hedge = lambda z, M: (z + M.mul(z.sum(axis=1), axis=0)) / 2  # noqa: E731
T = {c: hedge(base(f"{c[0]}_{c[1]}", c[2], c[3]), MK) for c in CE}; C = pd.DataFrame({c: pnl(P, t) for c, t in T.items()}); C.columns = ["_".join(map(str, c)) for c in CE]; key = dict(zip(C.columns, CE))
A = sum(T.values()) / 48; Y = pd.DataFrame(0., P.idx, P.cols)
for y in range(2022, 2027):
    past = C["2021-07-20":f"{y - 1}-12-30"]; pk = (past.mean() / past.std()).nlargest(10).index; print(y, list(pk[:5]))
    a, b = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01", tz="UTC")) - 1; q = slice(a, b if y < 2026 else None); Y.iloc[q] = (sum(T[key[k]] for k in pk) / 10).iloc[q].to_numpy()
mach = pd.read_csv(ME.parent / "flowbook/returns_flow_machine.csv", index_col=0, parse_dates=True).ret; mach.index = mach.index if mach.index.tz else mach.index.tz_localize("UTC")
for nm, t, f in (("average of 48", A, "average"), ("yearly best 10", Y, "chooser")):
    x = pnl(P, t)[s]; log("pick5", f"{nm}, gross 1", x); x.rename("ret").rename_axis("date").to_csv(ME / f"returns_ml_picker_{f}_gross1.csv")
    log("pick5", "   2x costs", pnl(P, t, 2)); log("pick5", "   1 day late", pnl(P, t, lag=2)); h = P.side; P.side = hi; log("pick5", "   0.5% a side on alts", pnl(P, t)); P.side = h; log("pick5", "   x2 leverage", x * 2)
    y = (1 + x).groupby(x.index.year).prod(); e = x[x.index.year != y.idxmax()]; print("   without best year", round(((1 + e).prod() ** (365 / len(e)) - 1) * 100, 1), "corr machine", round(x.corr(mach.reindex(x.index).fillna(0)), 2)); log("pick5", "   half with flow machine", (x + mach.reindex(x.index).fillna(0)) / 2)
# December: models as refit on 1 October 2026
Q = PX(); W2 = build(Q); n0 = len(W); g = max(float(np.nanmax(np.abs(W2[c].to_numpy()[:n0].astype(float) - W[c].to_numpy().astype(float)))) for c in rk + lv); print("largest gap between rebuilt and saved facts", g)
i = P.idx.searchsorted(pd.Timestamp("2026-10-01", tz="UTC")); out = W2[["d", "s"]].copy()
for nm, lo, hi_ in (("small", 100, 300), ("all", 0, 300)):
    L = W[(W["rank"] > lo) & (W["rank"] <= hi_)]; tr = ((L.d <= i - 18) & L.y14.notna() & L.up14.notna()).to_numpy(); X = L[rk + lv].to_numpy(np.float32)[tr]; te = ((W2["rank"] > lo) & (W2["rank"] <= hi_) & (W2.d >= i - 1)).to_numpy(); XT = W2.loc[te, rk + lv].to_numpy(np.float32)
    for k, yv in {"up30": L.y14 > .3, "up100": L.up14 > 1., "mean": L.y14.clip(-.6, 1.5), "dn30": L.y14 < -.3}.items():
        D = lgb.Dataset(X, yv.to_numpy()[tr].astype(float)); out.loc[te, f"{nm}_{k}"] = sum(lgb.train({**LGB, **SB, "objective": "regression" if k == "mean" else "binary", "seed": sd}, D, 200).predict(XT, num_threads=2) / 3 for sd in range(3))
    out[f"{nm}_updn"] = out[f"{nm}_up30"] - out[f"{nm}_dn30"]
def bq(k, N, H): r = wide(Q, out, out[k].to_numpy()).rank(axis=1, ascending=False); a = (r <= N).astype(float); return hold(a.div(a.sum(axis=1).clip(lower=1), axis=0), H)
U2 = Q.uni(100).astype(float); M2 = -U2.div(U2.sum(axis=1), axis=0); TD = {c: bq(f"{c[0]}_{c[1]}", c[2], c[3]) for c in CE}; ZD = sum(TD.values()) / 48; print("gap to saved picks 2026-11-20", float((ZD.loc["2026-11-20"] - pd.read_parquet(ME / "data/T_pick.parquet").loc["2026-11-20"]).abs().max()))
YD = sum(TD[key[k]] for k in pk) / 10; gone = ZD.loc["2026-12-01":].loc[:, Q.c.loc["2026-12-21"].isna()].abs().max(); print("held without December bars", gone[gone > 1e-3].round(4).to_dict())
for nm, z in (("average of 48", ZD), ("yearly best 10", YD)):
    for h_, w in (("hedged, gross 1", hedge(z, M2)), ("long leg alone", z)): x = pnl(Q, w)["2026-12-01":]; print(f"{nm} {h_}: Dec 1-21 {((1 + x).prod() - 1) * 100:+.2f}% worst day {x.min() * 100:.2f}% days up {(x > 0).sum()}/{len(x)}")
w = ZD.shift(1).fillna(0)["2026-12-01":]; c = w * Q.net["2026-12-01":]; print("by day", (c.sum(axis=1) * 100).round(1).to_dict().values()); q = c.sum().sort_values(); print("worst", (q.head(5) * 100).round(2).to_dict(), "best", (q.tail(3) * 100).round(2).to_dict()); d = c.stack().nsmallest(3); print({(str(k[0].date()), k[1]): (round(v, 3), round(float(Q.ret.at[k]), 2)) for k, v in d.items()})
for nm, z in (("average of 48", ZD), ("yearly best 10", YD)): x = pnl(Q, hedge(z, M2)); print(nm, "October to December 21", {str(k)[:7]: round(v * 100, 1) for k, v in ((1 + x["2026-10-01":]).resample("ME").prod() - 1).items()})
