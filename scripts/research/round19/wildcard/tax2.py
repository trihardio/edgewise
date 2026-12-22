"""US tax-loss rebound, full build. Every cell = ranker x names x liquidity floor x price floor x entry x exit; each December picks the cell
from earlier Decembers only. Decide at close t, buy the NEXT close, sell a close in January. Costs by dollar volume, per side."""
import numpy as np, pandas as pd, pathlib, itertools, warnings, sys; warnings.filterwarnings("ignore")
z = np.load(pathlib.Path(__file__).resolve().parents[1] / "us_factory/data/panel.npz", allow_pickle=True); d = pd.DatetimeIndex(z["days"]); R, P, DV = z["R"], z["P"], z["DV"]
lr = lambda a, b: np.log1p(np.clip(np.nan_to_num(R[a:b]), -.99, 5)).sum(0)
side = lambda v: np.select([v > 2e7, v > 5e6, v > 1e6], [.0015, .0025, .0055], .0105)
def facts(t):
    y0 = d.searchsorted(pd.Timestamp(d[t].year, 1, 1)); L = np.log1p(np.clip(np.nan_to_num(R[t - 251:t + 1]), -.99, 5)); c = np.cumsum(L, 0); v = np.nanmean(DV[t - 19:t + 1], 0); v60 = np.nanmean(DV[max(0, t - 250):t - 20], 0)
    ytd, hi, m1, sd = L[-(t - y0 + 1):].sum(0), c[-1] - c.max(0), L[-21:].sum(0), L[-60:].std(0)
    return dict(ytd=ytd, high=hi, y11=ytd - m1, m1=m1, ytd_vol=ytd * 1. + hi, turn=np.where(ytd < -.35, -np.log(v / v60), 9)), v, sd
def cell_ret(y):
    ye = d.searchsorted(pd.Timestamp(y, 12, 31), side="right") - 1; out, picks = {}, {}      # last session of the year
    for ent in (7, 5, 4, 3, 2, 1):                                                                # buy at the close `ent` sessions before the last one
        b = ye - ent; t = b - 1; F, v, sd = facts(t); alive = np.isfinite(P[t]) & np.isfinite(P[t - 251]) & np.isfinite(P[b])
        for ex in (0, 1, 2, 3, 5, 8, 12):
            e = ye + 1 + ex
            if e >= len(d): continue
            g = np.expm1(lr(b + 1, e + 1)); 
            for dv, pl in itertools.product((1e6, 5e6, 2e7), (1., 3.)):
                ix = np.where(alive & (v >= dv) & (P[t] >= pl))[0]; out[("ALL", 0, dv, pl, ent, ex)] = g[ix].mean()
                for k, f in F.items():
                    o = ix[np.argsort(f[ix])]
                    for q in (20, 50, 100): s = o[:q]; out[(k, q, dv, pl, ent, ex)] = ((1 + g[s]) * (1 - side(v[s])) / (1 + side(v[s])) - 1).mean(); picks[(k, q, dv, pl, ent, ex)] = s
    return out
if __name__ == "__main__":
    T = pd.DataFrame({y: cell_ret(y) for y in range(2010, 2026)}); T.index.names = "rank n dv px ent ex".split(); T.to_pickle(pathlib.Path(__file__).parent / "data/tax_cells.pkl"); A = T.xs("ALL"); T = T.drop("ALL"); print("cells", len(T))
    m = T.mean(axis=1) * 100
    for k in ("rank", "n", "dv", "px", "ent", "ex"): print(k, m.groupby(level=k).mean().round(2).to_dict(), "| 2018on", (T.loc[:, 2018:].mean(axis=1) * 100).groupby(level=k).mean().round(2).to_dict())
    print("share of cells positive on average", (m > 0).mean().round(3), "median cell by year", (100 * T.median()).round(1).to_dict())
    print("market of same floors by year", (100 * A.groupby(level=["ent", "ex"]).mean().loc[(3, 3)]).round(1).to_dict())
