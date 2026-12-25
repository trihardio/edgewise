"""Own scoring of the day2 models (round 22 review): five draws of a 0.19 ATR miss of the 09:27 price. Keeps, per day, exchange half and draw, the best 10 a side at $50m and at $200m. -> data/picks.parquet"""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; RV = H.parents[1] / "round22/review_ndx_stocks_in_play"; sys.path.insert(0, str(RV))
import fit as F
P = RV / "data"; OL = pd.read_csv(RV.parent / "ndx_stocks_in_play/data/otherlisted.txt", sep="|"); other = set(OL["ACT Symbol"].astype(str)) | set(OL["NASDAQ Symbol"].astype(str))
miss = pd.read_parquet(P / "miss.parquet"); out = []
for yr in range(2013, 2027):
    z = np.load(P / f"day2_{yr}.npz", allow_pickle=True); v = F.load("day2", yr, yr); v = v[v.adv >= 5e7].reset_index(drop=True)
    pl = F.pq.read_table(P / "p.parquet", columns=["sym", "d", "plow"], filters=[("d", ">=", pd.Timestamp(f"{yr}-01-01")), ("d", "<", pd.Timestamp(f"{yr+1}-01-01")), ("adv", ">=", 5e7)]).to_pandas()
    if "plow" not in v: v = v.merge(pl, on=["sym", "d"], how="left")
    E, Q, T = list(z["E"]), list(z["Q"]), (z["f"], z["b"], z["v"])
    def sc(g): X = F.day2_x(v, g); return F.gb_pred(F.codes(X, E), T), F.ridge_pred(F.codes(X, Q), z["w"])
    v["m"] = v.d.dt.to_period("M").dt.to_timestamp().astype(miss.m.dtype); q = v.merge(miss, on=["sym", "m"], how="left").f.fillna(1.).to_numpy(); v["px"] = v.raw.to_numpy() / q   # price of that date, missing reverse splits undone
    dm = lambda a: a - pd.Series(a).groupby(v.d.values).transform("mean").values
    a, b = sc(v.gap.values); v["x0"] = (dm(a) + dm(b)) / 2 * v.atr * 1e4; v["ret"] = v.oc; v["half"] = np.where(v.sym.isin(other) & ~v.nq, "ny", "nq"); v["gone"] = ~(v.nq | v.sym.isin(other))
    v["noshort"] = (v.plow <= -.10) | (v.gap <= -.08); v["up"] = v.h / v.o - 1; good = v.px >= 5
    for i in range(5):
        a, b = sc(v.gap.values + np.random.default_rng(100 * i + yr).normal(size=len(v)) * .19 * v.atr.values)
        v["rk"] = pd.Series(a).groupby(v.d.values).rank(pct=True).values + pd.Series(b).groupby(v.d.values).rank(pct=True).values
        for hf in ("nq", "ny", "all"):
            for big in (5e7, 2e8):
                u = v[good & ((v.half == hf) | (hf == "all")) & (v.adv >= big)]
                for side, w in ((1, u), (-1, u[~u.noshort])):
                    k = w.groupby("d").rk.rank(method="first", ascending=side < 0); w = w.assign(k=k)[k <= 10]
                    out.append(w[["sym", "d", "o", "c", "px", "adv", "atr", "ret", "sday", "x0", "up", "gone", "k", "rk"]].assign(half=hf, big=int(big / 1e6), side=side, draw=i))
    print(yr, len(v), "gone rows", int(v.gone.sum()), "model trained through", z.files, flush=True)
o = pd.concat(out, ignore_index=True); o["sym"] = o.sym.astype("category"); o["half"] = o.half.astype("category"); o.to_parquet(H / "data/picks.parquet", index=False); print(len(o))
