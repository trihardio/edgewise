"""When do the leaders beat QQQ? Daily return of the 10 strongest (and of quality, size, wide model) minus QQQ, by market state known the evening before. a year in points, with t. Orientation."""
from sim import *
import grid
QX = np.cumsum(np.log1p(qqq)); s = pd.Series(QX); ma = lambda n: (s - s.rolling(n).mean()).values; vol = pd.Series(qqq).rolling(21).std().values; X = np.cumsum(np.log1p(R), 0); br = np.nanmean(np.where(M, F("ma200") > 0, np.nan), 1); br50 = np.nanmean(np.where(M, F("ma50") > 0, np.nan), 1); disp = np.nanstd(np.where(M, F("r63"), np.nan), 1); rq = lambda a, n=756: pd.Series(a).rolling(n, min_periods=252).rank(pct=True).values
nh = np.nanmean(np.where(M, F("hi252") > -.05, np.nan), 1); ew = np.nansum(np.where(M, R, 0), 1) / M.sum(1); rel = pd.Series(np.cumsum(np.log1p(ew)) - QX); mom_r = run(grid.MOM, 10, 5, keep=20, offs=range(5), start=2011); spread = pd.Series(mom_r.mean(1) - qqq)
ST = dict(q200=ma(200) > 0, q50=ma(50) > 0, mom12=np.r_[np.zeros(252), QX[252:] - QX[:-252]] > 0, calm=rq(vol) < .5, breadth200=br > .6, breadth50=br50 > .55, highs=nh > .25, disp_hi=rq(disp) > .5, small_lead=(rel - rel.rolling(63).mean()).values > 0, mom_works=(spread.rolling(126).sum() > 0).values, r21=np.r_[np.zeros(21), QX[21:] - QX[:-21]] > 0)
sl = {"strongest 10": mom_r.mean(1), "wide 10": run(grid.W, 10, 5, keep=20, offs=range(5), start=2013).mean(1), "size 10": run(comp(["lmc"]), 10, 5, keep=12, offs=range(5), start=2011).mean(1), "quality 10": run(grid.QUAL, 10, 5, keep=20, offs=range(5), start=2011).mean(1), "equal weight": ew, "QQQ-bills": None}
for a, b in ((2011, 2018), (2019, 2026)):
    u = np.zeros(T, bool); u[slice(*span(a, b))] = True; print(a, b)
    for k, v in ST.items():
        v = np.r_[False, v[:-1]]; o = []; vp = np.r_[False, v[:-1]]
        for n, r in sl.items():
            d = (qqq - bil) if r is None else r - qqq
            for g in (vp, ~vp): x = d[u & g]; o.append(f"{25200 * x.mean():5.0f}({x.mean() / x.std() * len(x) ** .5:4.1f})")
        print(f"  {k:11s} on {np.mean(vp[u]):.2f} | " + " | ".join(f"{n}: {o[2*i]} {o[2*i+1]}" for i, n in enumerate(sl)))
log("states", 11 * 6 * 2, "excess over QQQ of five sleeves by 11 market states, two eras", "see NOTES")
