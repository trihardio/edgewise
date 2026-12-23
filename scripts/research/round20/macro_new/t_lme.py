"""LME stocks (new) against the norm: do falling stocks and a tight nearby pay on the six metals? 3-month forwards, roll earned day by day."""
import numpy as np, pandas as pd, base as B, net
from phys import Panel, pnl, sleeve, scale, money, st
d = pd.read_parquet(net.D / "lme.parquet").swaplevel(axis=1); C, F, S = (d[k].ffill(limit=3) for k in ("cash", "m3", "stock")); ML = list(F); R = ((F + (C - F) / 63) / F.shift(1) - 1).clip(-.25, .25); V = R.ewm(span=60, min_periods=40).std().shift(1); P = Panel(R, V, R * 0 + .0006, pd.Series(4.0, ML)); ls = np.log(S.clip(lower=1)); bk = C / F - 1
nz = lambda f: (f / f.abs().rolling(500, min_periods=200).mean()).clip(-2, 2); xs = lambda f: f.sub(f.mean(axis=1), axis=0)
f = {f"stocks falling {n}d": -ls.diff(n) for n in (5, 10, 21, 63, 126, 252)}; f.update({f"stocks low against {n}y": -(ls - ls.rolling(252 * n, min_periods=200 * n).mean()) for n in (1, 3)}); f["nearby tight"] = bk; f["nearby tightening 21d"] = bk.rolling(5).mean().diff(21); f["nearby tightening 63d"] = bk.rolling(5).mean().diff(63)
f = {k: nz(v) for k, v in f.items()}; f["falling + tight"] = (f["stocks falling 63d"] + f["nearby tight"]) / 2; f["mean of all"] = sum(v.fillna(0) for v in f.values()) / len(f); f.update({k + ", metal against metal": xs(f[k]) for k in ("stocks falling 21d", "stocks falling 63d", "stocks falling 126d", "nearby tight", "mean of all")}); SV = {k: v / 6 for k, v in f.items()}
if __name__ == "__main__":
    rows = []
    for k, v in SV.items():
        H = v.shift(2); y = pnl(P, H.fillna(0), B.K).where(H.notna().any(axis=1)); g = pnl(P, H.fillna(0), 0).where(H.notna().any(axis=1)); B.log("lme_stocks", k, y); rows.append([k, B.sr(g), B.sr(y), B.sr(y[:"2014"]), B.sr(y["2015":"2020"]), B.sr(y["2021":]), *[round(B.sr((H * P.R / P.V)[m].where(H[m].notna())), 2) for m in ML]])
    print(pd.DataFrame(rows, columns=["signal", "gross", "net", "08-14", "15-20", "21-26", *ML]).round(2).to_string(index=False)); H, pk = sleeve(P, SV, 2012); w = scale(P, H, .10, 2012); y = money(P, w)["2012":]; y2 = money(P, w, 2)["2012":]; print("rolling best third", np.round(st(y), 2), "2x", round(B.sr(y2), 2), "15-20, 21-26", round(B.sr(y["2015":"2020"]), 2), round(B.sr(y["2021":]), 2), "gross", round(w["2012":].abs().sum(axis=1).mean(), 2)); B.log("lme_stocks", "rolling best third", y)
    print("long all six", round(B.sr((P.R / P.V).mean(axis=1)), 2))
