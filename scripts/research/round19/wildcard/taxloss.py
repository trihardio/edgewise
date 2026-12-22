"""US tax-loss rebound: worst year-to-date (252-day) losers bought in late December, sold in January. Survivor-free panel of lab us_factory."""
import numpy as np, pandas as pd, pathlib
z = np.load(pathlib.Path(__file__).resolve().parents[1] / "us_factory/data/panel.npz", allow_pickle=True); d = pd.DatetimeIndex(z["days"]); R, P, DV, O = z["R"], z["P"], z["DV"], z["O"]
def run(m0, d0, hold, lo=1., dv=3e5, q=50, need=True, cost=.004):
    out = {}
    for y in range(2010, 2027):
        t = d.searchsorted(pd.Timestamp(y, m0, d0))
        if t < 252 or t + 2 >= len(d): continue
        yr = np.expm1(np.log1p(np.clip(np.nan_to_num(R[t - 251:t + 1]), -.99, 5)).sum(0)); v = np.nanmean(DV[t - 19:t + 1], 0) if need else np.full(R.shape[1], 1e9)
        ok = np.isfinite(P[t]) & (P[t] >= lo) & (np.isfinite(P[t - 251])) & (v >= dv) & (v < 5e8 if need else True); ix = np.where(ok)[0]
        s = ix[np.argsort(yr[ix])[:q]]; e = min(len(d), t + 2 + hold); pr = lambda c: np.expm1(np.log1p(np.clip(np.nan_to_num(R[t + 2:e][:, c]), -.99, 5)).sum(0))   # in at the close of the next day
        out[y] = (pr(s).mean() - cost, pr(ix).mean(), np.median(pr(s)) - cost)
    return pd.DataFrame(out, index=["los", "all", "med"]).T * 100
import warnings; warnings.filterwarnings("ignore")
for a in ((12, 18), (12, 22), (12, 27)):
    for h in (5, 10, 20):
        for q, dv, need in ((50, 3e5, True), (50, 5e6, True), (100, 0, False)):
            x = run(*a, h, dv=dv, q=q, need=need); e = x.los - x["all"]; print(a, h, q, dv, f"net {x.los.mean():.1f} excess {e.mean():.1f} t {e.mean() / e.std() * len(e) ** .5:.1f} pos {(x.los > 0).mean():.2f} worst {x.los.min():.0f} 2018on {x.los[x.index >= 2018].mean():.1f} exc {e[e.index >= 2018].mean():.1f}")
print(run(12, 22, 10, dv=5e6).round(1).T.to_string())
c = [run(m, 20, 10, dv=5e6) for m in range(1, 13)]; print("same trade every month, excess:", [round((x.los - x["all"]).mean(), 1) for x in c])
