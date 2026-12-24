"""Crowd clock for tomorrow's open: read ProShares' daily file, return how much QQQ and SPY to hold. `live.py` prints it; `live.py check` compares it with the research positions.
Versions come from picks_2027.txt (the top 10% on 2008-2026 excess Sharpe). Publication: about 21:50 New York on the day itself."""
import sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; IDX = dict(SPX=dict(SSO=2, SH=-1, SDS=-2, UPRO=3, SPXU=-3), NDX=dict(QLD=2, PSQ=-1, QID=-2, TQQQ=3, SQQQ=-3), DJI=dict(DDM=2, DOG=-1, DXD=-2, UDOW=3, SDOW=-3), RUT=dict(UWM=2, RWM=-1, TWM=-2, URTY=3, SRTY=-3), MID=dict(MVV=2, MYY=-1, MZZ=-2, UMDD=3, SMDD=-3))
def flow(nav, aum, funds):  # new money x leverage, over last night's money x |leverage|
    L = pd.Series(funds, dtype=float); a, n = aum[list(funds)], nav[list(funds)]; f = (a - a.shift(1) * n / n.shift(1)).where(a.shift(1).notna()); return (f * L).sum(axis=1), (a * L.abs()).sum(axis=1)
def crowd(nav, aum, group):
    P = [flow(nav, aum, IDX[u]) for u in group]; return sum(p[0] for p in P) / sum(p[1] for p in P).shift(1)
def exposure(f, n, th, lv, hold):
    x = f.rolling(n, min_periods=max(2, n // 2)).sum(); z = (x - x.rolling(500, min_periods=120).mean()) / x.rolling(500, min_periods=120).std()
    return pd.Series(np.select([z < -th, z > th], [lv[0], lv[2]], lv[1]), z.index, dtype=float).where(z.notna()).rolling(hold, min_periods=1).mean()
def book(nav, aum, picks):
    F_ = {"index": crowd(nav, aum, list(IDX)), "ndx": crowd(nav, aum, ["NDX"]), "spx": crowd(nav, aum, ["SPX"])}; out = {"NDX": [], "SPX": []}; use = [k.split("|") for k in picks if k.split("|")[1] in F_]
    for t, g, n, th, lv, h in use: out[t].append(exposure(F_[g], int(n), float(th), eval(lv), int(h)))
    return pd.DataFrame({t: sum(v) / len(use) if v else 0.0 for t, v in out.items()}), len(use)
if __name__ == "__main__":
    d = pd.read_parquet(H / "data/nav.parquet"); d = d[d.d.dt.day_of_week < 5]; nav, aum = (d.pivot(index="d", columns="s", values=c) for c in ("nav", "aum")); picks = (H / "picks_2027.txt").read_text().split("\n"); w, k = book(nav, aum, picks)
    print(f"{k} of {len(picks)} versions (those on all stock funds need the sector and country funds too)"); print(w.tail(3).round(2).to_string())
    if "check" in sys.argv:
        W = pd.read_pickle(H / "data/clockW.pkl"); use = [p for p in picks if p.split("|")[1] != "stock"]; r = pd.DataFrame({t: W[[p for p in use if p[:3] == t]].sum(axis=1) / k for t in ("NDX", "SPX")}); e = (w.reindex(r.index) - r).abs()["2012":]; print("largest gap to the research positions", float(e.max().max()), "days over 0.02:", int((e.max(axis=1) > .02).sum())); assert e.mean().max() < .01
