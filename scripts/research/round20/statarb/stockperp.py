"""The same net on Binance's stock, index, metal and oil perps (hourly bars from round 19, whole life). Orders re-priced every hour."""
from core import *
from grid import st, log
import json
S = HERE.parents[1]/"round19/frontier/data/tradfi"; fs = [f for f in sorted(S.glob("*.parquet")) if "fund" not in f.stem.lower()]; R = []; days_ = {}
for f in fs:
    x = pd.read_parquet(f)
    if not {"o", "h", "l", "c", "qv"} <= set(x): continue
    x = x[~x.index.duplicated()].asfreq("h"); o, h, l, c, q = (x[k].to_numpy(float) for k in ("o", "h", "l", "c", "qv")); r = np.append(np.nan, np.diff(np.log(c))); gap = np.append(np.abs(np.log(o[1:]/c[:-1])) > .15, False) | (np.abs(np.append(r[1:], 0)) > .35); r = np.clip(r, -.2, .2)
    v = pd.Series(r).rolling(480, min_periods=240).std().shift(1).to_numpy(); mq = pd.Series(q).rolling(336, min_periods=200).mean().shift(1).to_numpy()*24; bad = pd.Series(gap).rolling(50, min_periods=1, center=True).max().to_numpy() > 0
    for m in (4, 6, 9, 13):
        for sd in (1, -1):
            for H in (4, 12, 24):
                free = 0; p = o*(1-sd*m*v); hit = np.flatnonzero(((l < p*.999) if sd > 0 else (h > p*1.001)) & (mq > 5e5) & ~bad & (m*v > .01))
                for t in hit:
                    if t < free or t+1+H >= len(o) or not np.isfinite(o[t+1+H]): continue
                    R.append((m, sd, H, x.index[t], f.stem, sd*(o[t+1+H]/p[t]-1)-.0002-.0015, x.index[t].dayofweek)); free = t+1+H
R = pd.DataFrame(R, columns="m sd H t s r dow".split()); print(len(fs), "files; first bar", R.t.min(), "last", R.t.max())
for (sd, m, H), g in R.groupby(["sd", "m", "H"]):
    d = g.groupby(g.t.dt.floor("D")).r.mean(); w = g[g.dow >= 5]; log([("stock_perp_net", f"{sd} m{m} H{H}", "", round(g.r.mean()*1e4), "", "", len(g), "")]); print("buy " if sd > 0 else "sell", f"depth {m} hold {H}h n {len(g)}/{len(d)}d mean {g.r.mean()*1e4:.0f}bp day {d.mean()*1e4:.0f}bp t {d.mean()/d.std()*len(d)**.5:.1f} win {(g.r > 0).mean()*100:.0f}% | weekend n {len(w)} {w.r.mean()*1e4:.0f}bp")
