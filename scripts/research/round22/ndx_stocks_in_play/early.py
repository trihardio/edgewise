"""From the opening print to minute t: what the short (or long) has made by then, per name and as a daily basket. Gross, hedged with ES."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; z = np.load(D / "grid.npz"); e = pd.read_parquet(D / "grid_ev.parquet"); o, c, real, es, ec = z["o"], z["c"], z["real"], z["ESo"], z["ESc"]
N = len(e); f = e["first"].values; op = o[np.arange(N), f]; ok = (f <= 12) & (e["last"].values > 100); yo = e.o.values * e.sc.values
Tm = [10, 11, 13, 15, 20, 25, 40, 55, 70, 100, 160, 220, 340, 399]; S = e.tag.str.contains
def tab(q, side, nm):
    q = q & ok; R = {}
    for t in Tm:
        r = side * (c[:, t] / yo - ec[:, t] / es[:, 10])[q] * 1e4; s = pd.Series(np.clip(r, -3000, 3000)); g = s.groupby(e.d.values[q]).mean(); lab = f"{(561 + t) // 60}:{(561 + t) % 60:02d}"
        R[lab] = {"bps": s.mean(), "day bps": g.mean(), "t": g.mean() / g.std() * len(g) ** .5, "sd day": g.std(), "SR": g.mean() / g.std() * 252 ** .5, "SR-15": (g.mean() - 15) / g.std() * 252 ** .5, "win%": (s > 0).mean() * 100, "median": s.median()}
    print(f"\n{nm}: n={q.sum()} days={e.d[q].nunique()}"); print(pd.DataFrame(R).round(1).to_string())
if __name__ == "__main__":
    tab(S("U").values, -1, "U short (model2, $100m+)"); tab(S("S").values, -1, "S short (model1, $100m+)"); tab(S("L").values, 1, "L long (model1 top 1, $50m+)")
    if S("V").any(): tab(S("V").values, 1, "V long (model2)")
    tab((S("P") & (e.xg > 0)).values, -1, "P gap up, short"); tab((S("P") & (e.xg < 0)).values, 1, "P gap down, long"); tab((S("P") & (e.xg < 0) & ~e.er).values, 1, "P gap down no earnings, long")
    pm = z["c"][:, 7]; q = (z["real"][:, 3:8].any(1)) & ok  # last price by 09:27
    x = (yo / pm - 1) * 1e4; r = (c[:, 399] / yo - ec[:, 399] / es[:, 10]) * 1e4; r2 = (c[:, 40] / yo - ec[:, 40] / es[:, 10]) * 1e4
    for t in "USLP": k = q & S(t).values; print(t, "09:27 to open bps: mean", round(np.nanmean(np.clip(x[k], -500, 500)), 1), "sd", round(np.nanstd(np.clip(x[k], -500, 500)), 1), "has premarket", round(k.sum() / max(S(t).values.sum(), 1), 2), "corr with open-10:00", round(np.corrcoef(np.clip(x[k], -500, 500), np.clip(r2[k], -1500, 1500))[0, 1], 3), "open-close", round(np.corrcoef(np.clip(x[k], -500, 500), np.clip(r[k], -1500, 1500))[0, 1], 3))
