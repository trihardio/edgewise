"""The night twin: the reviewer's own night trees ranked on a 15:49 price (five draws of the measured 0.091 ATR miss), first ten names a side, with the model's expected move in bps. Loss of the real opening auction taken off (0.0086 ATR longs, 0.0009 shorts), 1 bp borrow a night."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round22/review_ndx_stocks_in_play"))
import numpy as np, pandas as pd, night as N, fit as F
D = N.D; x = N.mine(); x = x[N.true_price(x) >= 5][["sym", "d", "e", "atr", "raw", "adv", "ns"]]; cal = np.sort(pd.read_parquet(D / "p.parquet", columns=["d"]).d.unique()); nx = dict(zip(cal[:-1], cal[1:])); O = []
for yr in range(2013, 2027):
    z = np.load(D / f"night_{yr}.npz", allow_pickle=True); v = F.load("night", yr, yr); v = v[v.adv >= 5e7].reset_index(drop=True); o = v[["sym"]].copy(); o["d"] = v.d.map(nx)
    for i in range(5):
        r = np.random.default_rng(100 * i + yr); c = v.c.values * (1 + r.normal(size=len(v)) * .091 * v.atr.values); t = v.copy(); hi, lo = np.maximum(v.h, c), np.minimum(v.l, c); A = v.atr * v.pc
        t["rng0"], t["clv0"], t["ret0"], t["day0"], t["low0"], t["rv0"] = (hi - lo) / A, (c - lo) / (hi - lo).replace(0, np.nan), (c / v.pc - 1) / v.atr, (c / v.o - 1) / v.atr, lo / v.pc - 1, v.rv0 * np.exp(r.normal(size=len(v)) * .1)
        for a, b in (("r5n", "r5"), ("r20n", "r20"), ("hhn", "hh")): t[a] = (1 + v[b]) * c / v.pc - 1
        o["s"] = F.gb_pred(F.codes(F.night_x(t), list(z["E"])), (z["f"], z["b"], z["v"])); m = x[(x.d.dt.year >= yr) & (x.d.dt.year <= yr + 1)].merge(o, on=["sym", "d"])
        m["s"] = m.s - m.groupby("d").s.transform("mean")
        for side in (-1, 1): q = m[~m.ns] if side < 0 else m; k = q.groupby("d").s.rank(method="first", ascending=side < 0); q = q[k <= 10].assign(rk=k[k <= 10].astype("int8"), side=side, src=f"own{i}"); q["x0"] = q.s * q.atr * 1e4; q["e"] = q.e - q.side * (np.where(side > 0, .0086, .0009) * q.atr + (.0001 if side < 0 else 0)); O.append(q.drop(columns=["ns", "s"]))
    print(yr, len(v), flush=True)
z = pd.concat(O); z.to_parquet(H / "data/night_picks.parquet"); print(len(z), "edge quantiles", z.assign(q=z.side * z.x0).groupby("side").q.quantile([.1, .5, .9]).round(0).to_dict())
