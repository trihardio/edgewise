"""Fresh proof for the frozen export sales rule: (1) beef and pork, not used to find it; (2) July 2025 on, from the USDA open data service."""
import json, numpy as np, pandas as pd, base as B, net, t_esr as T
from t_esr import days as D0
raw = pd.read_parquet(net.D / "esr.parquet"); C = {"CORN": "401", "SOYBEAN": "801", "SOYMEAL": "901", "SOYOIL": "902", "WHEAT": "107", "REDWHEAT": "101", "COTTON2": "1404", "RICE": "1505"}; o = {}
for k, c in C.items():
    d = pd.DataFrame(json.load(open(net.RAW / "esrapi" / f"{c}_2026.json"))); d["week"] = pd.to_datetime(d.weekEndingDate); n = d.groupby("week")[["weeklyExports", "accumulatedExports", "currentMYNetSales", "outstandingSales", "nextMYNetSales", "nextMYOutstandingSales"]].sum(); n.columns = "exp acc net out nnet nout".split()
    h = raw.loc[c]; ov = n.index.intersection(h.index); x = (n.loc[ov, ["exp", "net", "out"]] / h.loc[ov, ["exp", "net", "out"]] - 1).abs().max() if len(ov) else pd.Series(dtype=float)
    z = pd.concat([h, n[n.index > h.index[-1]]]); full = pd.date_range(h.index[h.index.dayofweek == 3][0], z.index[-1], freq="7D"); z = z.reindex(full); hole = z.net.isna() & (z.index > "2025-06-26")      # weeks nobody gave us: the usual value of that week, so no signal from them
    for col in ("exp", "net", "nnet", "nout"):
        for w in z.index[hole]: z.loc[w, col] = np.nanmean([z[col].get(w - pd.Timedelta(days=364 * y), np.nan) for y in range(1, 6)])
    print(k, "overlap weeks", len(ov), "largest relative difference", x.round(3).to_dict(), "| missing weeks filled", int(hole.sum()), "| last", str(z.index[-1])[:10]); o[c] = z
T.E = pd.concat({**o, **{k: raw.loc[k] for k in ("1701", "1702")}}); T.E.to_parquet(net.D / "esr_all.parquet"); END = "2026-12-22"
def sig(names):
    FE = {k: T.feats(v) for k, v in names.items()}; Z = {}
    for s in FE[next(iter(FE))]: f = pd.DataFrame({k: T.known(FE[k][s]) for k in FE}); Z[s] = (f / f.abs().rolling(750, min_periods=200).mean()).clip(-2, 2)
    m = sum(Z[k].fillna(0) for k in Z if k != "sales 1w") / (len(Z) - 1); return m.where(Z["owed"].notna()), Z
m, Z = sig(C); y1 = B.single(T.b, m.reindex(columns=T.MK)).where(m.reindex(columns=T.MK).shift(2).notna()); a = y1.mean(axis=1); print("frozen rule to June 2025", round(B.sr(a["1994":"2025-07-15"]), 2)); f8 = y1["2025-07-16":].fillna(0).sum(axis=1) / 8; f8 = f8[:f8[f8 != 0].index[-1]]; print("each crop always an eighth of the book: Sharpe", round(f8.mean() / f8.std() * 15.87, 2), "days", len(f8)); f = a["2025-07-16":].dropna(); f = f[f != 0]
print("FRESH", str(f.index[0])[:10], str(f.index[-1])[:10], "days", len(f), "Sharpe", round(f.mean() / f.std() * 15.87, 2), "sum in daily vol units of the book", round(f.sum() / a["1994":"2025"].std(), 1), "| each", (y1["2025-07-16":].sum()).round(1).to_dict()); print("by month", (f / a["1994":"2025"].std()).groupby(f.index.to_period("M")).sum().round(1).to_dict())
b2 = B.book(["LIVECOW", "LEANHOG", "FEEDCOW"], "1998"); T.b, T.days = b2, b2.z.index; q, Zq = sig({"LIVECOW": "1701", "LEANHOG": "1702"}); q = q.assign(FEEDCOW=q.LIVECOW)[list(b2.z)]; w = B.single(b2, q).where(q.shift(2).notna())
print("beef and pork, same rule", {k: [round(B.sr(w[k]), 2), round(B.sr(w[k][:"2012"]), 2), round(B.sr(w[k]["2013":]), 2)] for k in w}, "live cattle and hogs together", round(B.sr(w[["LIVECOW", "LEANHOG"]].mean(axis=1)), 2)); print({s: [round(B.sr(B.single(b2[0] if 0 else b2, Zq[s].assign(FEEDCOW=np.nan)[list(b2.z)])[k].where(Zq[s][k].shift(2).notna())), 2) for k in ("LIVECOW", "LEANHOG")] for s in Zq})
B.log("export_sales", "beef and pork", w[["LIVECOW", "LEANHOG"]].mean(axis=1)); m.to_parquet(net.D / "esr_signal.parquet")
